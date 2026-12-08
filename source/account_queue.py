"""Account 的入場與排隊：入場限制頁、入場分頁、加入隊伍、查詢等待人數、觀察隊伍。"""
import asyncio
import json
import random
import re
import secrets
import time
from bs4 import BeautifulSoup
from email.utils import parsedate_to_datetime
from playwright.async_api import Error as PlaywrightError
from urllib.parse import parse_qs, urlencode, urlparse
import kuji_site
from kuji_site import CloudflarePaused, DETAIL_PATH, FETCH_QUEUE_JSON, LIST_PATH, ORIGIN, detail_url, entry_limited, list_url, now, validate_config


class QueueMixin:
    async def wait_temporary_page(self, entry_only=False, page=None):
        """Retry only a temporary error page, never an established queue."""
        page = page if page is not None else self.page
        recovered = False
        attempt = 0
        while True:
            if self.cancel.is_set():raise asyncio.CancelledError()
            text = await page.locator('body').inner_text()
            self.check_cloudflare(text)
            normal = await page.locator(
                'a[class*="BOX-"], a.waitingStart, [id$="_lbExitQueue"]').count()
            product = urlparse(page.url).path == '/Form/Product/ProductDetail.aspx'
            gate = entry_limited(text)
            if not gate and (normal or 'あなたの番です' in text or '一時的' not in text or (product and await page.locator('h1, h2').count())):
                current=urlparse(page.url)
                if entry_only and (current.netloc!='on-line.1kuji.com' or current.path not in {LIST_PATH,'/Form/Product/ProductDetail.aspx'}):
                    self.note='等待登入或選擇商品；到達商品頁／選箱頁後自動接續。'
                    await asyncio.sleep(1)
                    continue
                if recovered:
                    self.entry_passed_at = now()
                return recovered
            if gate and not self.config.get('entryRefresh', True):
                self.note = '網站暫時限制入場；已關閉自動入場刷新，請手動操作。'
                self.event(self.note)
                return False
            recovered = True
            attempt += 1
            self.note = f'網站暫時限制存取，等待隨機間隔後重試（第 {attempt} 次，可按停止）。'
            self.event(self.note)
            await self.navigate_entry_page(page)

    async def navigate_entry_page(self, page, url=None):
        # Tabs choose independent delays; only server-requested cooldown is shared.
        delay=random.uniform(self.config.get('minSeconds',2.2),self.config.get('maxSeconds',4.5))
        await asyncio.sleep(delay)
        while self.entry_cooldown_until>time.monotonic():
            until=self.entry_cooldown_until
            await asyncio.sleep(max(0,until-time.monotonic()))
            if self.entry_cooldown_until<=until:break
        if self.cancel.is_set():raise asyncio.CancelledError()
        response=await page.goto(url,wait_until='domcontentloaded',timeout=30000) if url else await page.reload(wait_until='domcontentloaded',timeout=30000)
        self.check_cloudflare(response=response)
        if response and response.status in {429,503}:
            retry=response.headers.get('retry-after','')
            try:
                seconds=float(retry) if retry.isdigit() else parsedate_to_datetime(retry).timestamp()-time.time()
            except (TypeError,ValueError,OverflowError):
                seconds=30
            self.entry_cooldown_until=max(self.entry_cooldown_until,time.monotonic()+max(0,seconds))
            self.event('網站要求冷卻，所有入場分頁一起等待')
        return response

    async def new_entry_page(self, parent_page=None, parent_context=None, expected_profile=None):
        parent_page = parent_page if parent_page is not None else self.page
        parent_context = parent_context if parent_context is not None else self.context
        expected_profile = expected_profile if expected_profile is not None else self.profile_context_id
        marker = 'about:blank#kuji-entry-'+secrets.token_hex(16)
        session = await parent_context.new_cdp_session(parent_page)
        try:
            parent = (await session.send('Target.getTargetInfo'))['targetInfo']
            if parent.get('browserContextId') != expected_profile:
                raise ValueError('目前分頁已不是原帳號的 Chrome 設定檔。')
            opened = await session.send('Runtime.evaluate', {
                'expression':'window.open('+json.dumps(marker)+', "_blank") !== null',
                'userGesture':True, 'returnByValue':True})
            if not opened.get('result', {}).get('value'):
                raise ValueError('Chrome 未能開啟入場分頁。')
            for _ in range(50):
                for context in (getattr(self, 'browser', None) or self.manager.attached_browser).contexts:
                    for page in context.pages:
                        if page.url != marker:
                            continue
                        child = await context.new_cdp_session(page)
                        try:
                            info = (await child.send('Target.getTargetInfo'))['targetInfo']
                        finally:
                            await child.detach()
                        if info.get('browserContextId') != expected_profile:
                            raise ValueError('新增分頁的登入設定檔不符，已停止。')
                        return page
                await asyncio.sleep(.1)
            raise ValueError('未能取得新增的入場分頁。')
        except BaseException:
            try:
                targets = (await session.send('Target.getTargets'))['targetInfos']
                for target in targets:
                    if target.get('url') == marker:
                        await session.send('Target.closeTarget', {'targetId':target['targetId']})
            except PlaywrightError:
                pass
            raise
        finally:
            await session.detach()

    async def wait_entry_tabs(self):
        original=self.page
        source=original.url
        expected_pid=parse_qs(urlparse(source).query).get('pid',[''])[0]
        extras=[];tasks=[];winner=None
        async def candidate(page, fresh=False):
            if fresh:await self.navigate_entry_page(page,source)
            await self.wait_temporary_page(entry_only=bool(expected_pid),page=page)
            current=urlparse(page.url)
            if current.netloc!='on-line.1kuji.com':
                raise ValueError('入場分頁未停留在 1kuji 網域。')
            if expected_pid:
                pid=parse_qs(current.query).get('pid',[''])[0]
                if (current.path not in {LIST_PATH,'/Form/Product/ProductDetail.aspx'}
                        or not re.fullmatch(r'[A-Za-z0-9_]{1,80}',pid) or pid!=expected_pid):
                    raise ValueError('入場分頁未進入同商品頁，未接續排隊。')
            return page
        try:
            for _ in range(4):
                if self.cancel.is_set():raise asyncio.CancelledError()
                extras.append(await self.new_entry_page())
            self.event('已建立同帳號5個入場分頁，各自隨機抖動刷新')
            tasks=[asyncio.create_task(candidate(original))]+[asyncio.create_task(candidate(p,True)) for p in extras]
            pending=set(tasks)
            while pending:
                done,pending=await asyncio.wait(pending,return_when=asyncio.FIRST_COMPLETED)
                for task in tasks:
                    if task not in done or task.cancelled():continue
                    try:winner=task.result()
                    except CloudflarePaused:
                        raise
                    except Exception as error:
                        self.event('入場分頁失敗：'+type(error).__name__)
                        continue
                    break
                if winner is not None:break
            if winner is None:raise ValueError('所有入場分頁均未成功，請查看網站狀態。')
            if self.cancel.is_set():raise asyncio.CancelledError()
            if winner is not original:
                original.remove_listener('close',self.on_closed)
                original.remove_listener('websocket',self.watch_socket)
                self.page=winner
                winner.on('close',self.on_closed)
                winner.on('websocket',self.watch_socket)
            self.event('其中一個分頁已入場，保留成功分頁並清理其餘助手分頁')
        finally:
            for task in tasks:
                if not task.done():task.cancel()
            if tasks:await asyncio.gather(*tasks,return_exceptions=True)
            losers=[p for p in extras if p is not winner]
            if winner is not None and winner is not original:losers.append(original)
            for page in losers:
                try:await page.close()
                except Exception:self.event('部分助手分頁未能關閉，請手動確認')

    def begin_entry(self):
        if self.task and not self.task.done() and self.task is not asyncio.current_task():
            raise ValueError('此帳號已有背景任務，請先停止目前操作。')
        self.entry_pending=True
        self.entry_passed_at=None
        self.phase,self.note='recovering','等待入場；可在主視窗查看進度或停止。'
        self.cancel.clear();self.persist();self.event(self.note)
        self.task=asyncio.create_task(self.recover_entry())

    async def recover_entry(self):
        async with self.lock:
            if not self.entry_pending or self.phase not in {'idle','recovering'} or not self.page or self.page.is_closed():return
            try:
                text=await self.page.locator('body').inner_text()
                self.check_cloudflare(text)
                current=urlparse(self.page.url)
                if current.netloc!='on-line.1kuji.com':return
                if not entry_limited(text) and current.path not in {LIST_PATH,'/Form/Product/ProductDetail.aspx'}:
                    self.phase,self.note='idle','請在獨立視窗選擇商品；選定後自動監看。'
                    self.persist();return
                if entry_limited(text) and not self.config.get('entryRefresh', True):
                    self.phase, self.note = 'idle', '網站暫時限制入場；已關閉自動入場刷新，請手動操作。'
                    self.entry_pending = False
                    self.persist(); return
                self.phase='recovering';self.cancel.clear()
                if entry_limited(text):
                    await self.wait_entry_tabs()
                else:
                    await self.wait_temporary_page(entry_only=True)
                if self.cancel.is_set():return
                config=validate_config({**self.config,'url':self.page.url})
                if not config['pid']:
                    self.entry_passed_at=now()
                    self.phase,self.note='idle','已通過入場，請在獨立視窗選擇商品；選定後自動監看。'
                    self.persist();return
                self.config=config
                self.entry_passed_at=now()
                await self.follow_product_to_list()
                self.phase='idle'
                await self.start(self.config)
            except asyncio.CancelledError:raise
            except CloudflarePaused:return
            except Exception as error:
                self.phase,self.note='uncertain',f'入場接續未完成：{type(error).__name__}: {str(error)[:160]}'
                self.entry_pending=False;self.persist();self.event(self.note)

    async def follow_product_to_list(self):
        current = urlparse(self.page.url)
        if current.path != '/Form/Product/ProductDetail.aspx':
            return False
        if current.netloc != 'on-line.1kuji.com' or parse_qs(current.query).get('pid', [''])[0] != self.config['pid']:
            raise ValueError('商品介紹頁與設定商品不符，已停止。')
        button = self.page.get_by_role('link', name=re.compile(r'^\s*購入\s*(?:する)?\s*$')).or_(
            self.page.get_by_role('button', name=re.compile(r'^\s*購入\s*(?:する)?\s*$')))
        visible = [button.nth(i) for i in range(await button.count()) if await button.nth(i).is_visible()]
        if len(visible) != 1:
            raise ValueError('未找到唯一的購入入口，請確認登入或販售狀態。')
        self.event('從商品介紹頁進入選箱列表')
        await visible[0].click(timeout=8000, no_wait_after=True)
        await self.page.wait_for_url(lambda url: urlparse(str(url)).path == LIST_PATH, timeout=30000)
        await self.wait_temporary_page()
        _, pid = list_url(self.page.url)
        if pid != self.config['pid']:
            raise ValueError('購入入口導向其他商品，已停止。')
        self.config.update(url=self.page.url,pid=pid)
        await self.sync_cookies()
        return True

    async def api_wait_count(self):
        if self.cloudflare_paused or not self.matches_target():
            return {}
        page, source = self.page, self.page.url
        try:
            response = await page.evaluate(FETCH_QUEUE_JSON, source)
            if self.page is not page or page.url != source or not self.matches_target():
                return {}
            self.check_cloudflare(headers=response['headers'])
            self.check_cloudflare(BeautifulSoup(response['text'], 'html.parser').get_text(' '))
            endpoint = ORIGIN + DETAIL_PATH + '/GetLotteryBoxWaitCount'
            if response['status'] != 200 or response['url'] != endpoint:
                raise ValueError('順位查詢回應不符')
            data = json.loads(response['text']).get('d')
            if isinstance(data, str):
                data = json.loads(data)
            value = data.get('your_waiting_no') if isinstance(data, dict) else None
            if isinstance(value, bool) or not re.fullmatch(r'\d+', str(value)):
                raise ValueError('順位查詢沒有有效個人順位')
            ahead = int(value)
            self.metrics['queueApiAt'] = now()
            if self.phase in {'submitting','waiting','uncertain'}:
                changed = self.queue_ahead != ahead or self.phase != 'waiting'
                self.queue_no = self.queue_ahead = ahead
                self.phase, self.note = 'waiting', '已確認個人順位；請保持視窗連線。'
                self.metrics.setdefault('confirmedAt', now())
                self.metrics['lastQueueAt'] = now()
                if changed:
                    self.event(f'前方還有 {ahead} 人')
                self.persist()
                limit = self.config.get('requeueAhead')
                if limit is not None and ahead > limit:
                    self.request_auto_requeue(f'前方 {ahead} 人，超過設定的 {limit} 人')
            return {'ahead':ahead}
        except CloudflarePaused:
            raise
        except (PlaywrightError, ValueError, TypeError, AttributeError):
            self.log_query_failure('順位')
            return {}

    def log_query_failure(self, kind):
        key = kind+'QueryErrorAt'
        if now() - self.metrics.get(key, 0) >= 60000:
            self.metrics[key] = now()
            self.event(kind+'查詢暫未取得有效資料，保留上次數值；請檢查登入、網站訊息或連線。')

    async def reconcile_queue_page(self, signal):
        current = signal.get('url')
        if not current:
            return False
        url = urlparse(current)
        if url.netloc != 'on-line.1kuji.com':
            self.phase, self.note = 'uncertain', '目前已離開商品頁，請重新查看或重啟此帳號。'
            self.queue_no = self.queue_ahead = None
            self.exit_available = False
            return False
        if url.path == LIST_PATH:
            if signal.get('exitVisible') or signal.get('ahead') is not None or (signal.get('number') or 0) > 0:
                return False
            if self.starting or (self.task and not self.task.done() and self.task is not asyncio.current_task()):
                # A stale observer: the current one (or a start already under way) owns this return.
                return True
            # A returned list must never keep a stale personal rank or box lock.
            try:
                boxes = kuji_site.parse_boxes(await self.page.content())
            except ValueError:
                return False
            same_product = parse_qs(url.query).get('pid',[''])[0] == self.config.get('pid')
            config = dict(self.config)
            self.clear_queue_state()
            self.phase, self.note = 'idle', '網站已返回選箱列表，舊隊伍狀態已清除。'
            self.persist()
            self.event(self.note)
            if same_product:
                self.event('已確認返回同商品選箱列表，自動重新監看新滿箱')
                await self.start(config)
            return True
        if url.path == DETAIL_PATH:
            query = parse_qs(url.query)
            ident, pid = query.get('lbdid',[''])[0], query.get('pid',[''])[0]
            if re.fullmatch(r'[0-9A-Fa-f]{16}', ident) and re.fullmatch(r'[A-Za-z0-9_]{1,80}',pid):
                if ident != (self.target or {}).get('id'):
                    self.target = {'id':ident.upper(),'seq':None}
                    self.inventory = {}
                    self.metrics.pop('queueApiAt', None)
                    self.queue_no = self.queue_ahead = None
                    self.metrics.pop('readyAt',None)
                    self.queue_alert = False
                    self.queue_reason = None
                    self.config.update(url=ORIGIN+LIST_PATH+'?'+urlencode({'pid':pid,'pno':1}),pid=pid)
                    if signal.get('ahead') is not None or signal.get('ready') or signal.get('exitVisible'):
                        self.phase = 'waiting' if signal.get('ahead') is not None else ('ready' if signal.get('ready') else 'waiting')
                        self.queue_no = self.queue_ahead = signal.get('ahead')
                        self.note = f'已同步視窗箱號，前方還有 {self.queue_ahead} 人。' if self.queue_ahead is not None else '已同步視窗箱號與隊伍狀態。'
                    else:
                        self.phase, self.note = 'uncertain', '已依目前視窗更新箱號，重新讀取隊伍狀態。'
                    self.persist()
                    self.event('目前視窗箱號已變更，舊箱號鎖定已解除')
                else:
                    if signal.get('ahead') is not None or signal.get('ready') or signal.get('exitVisible'):
                        if self.phase in {'uncertain', 'idle'} or not self.task or self.task.done():
                            if signal.get('ready'):
                                self.phase = 'ready'
                                self.signal_ready()
                            elif signal.get('ahead') is not None:
                                self.queue_no = self.queue_ahead = signal['ahead']
                                self.phase, self.note = 'waiting', f'已接續隊伍，前方還有 {self.queue_ahead} 人。'
                            else:
                                self.phase, self.note = 'waiting', '已同步隊伍狀態。'
                            self.cancel = asyncio.Event()
                            self.task = asyncio.create_task(self.observe_queue())
                            self.persist()
                            self.event('已接續目前箱號之排隊狀態')
        return False

    async def enter_queue(self):
        stage = time.monotonic()
        self.event('開始載入新箱頁面')
        await self.page.goto(detail_url(self.config['pid'], self.target), wait_until='domcontentloaded', timeout=30000)
        await self.wait_temporary_page()
        self.metrics['detailLoadedAt'] = now()
        self.event(f'箱頁載入完成，耗時 {round((time.monotonic()-stage)*1000)} ms')
        if self.cancel.is_set():
            return
        button = self.page.locator('a.waitingStart[id$="_lbAddQueue"], a[id$="_lbAddToCart"]:visible')
        await button.wait_for(state='visible', timeout=8000)
        if await button.count() != 1 or not await button.is_visible():
            raise ValueError('未找到排隊按鈕，請檢查網站訊息。')
        button_id = await button.get_attribute('id') or ''
        if button_id.endswith('_lbAddToCart'):
            current = urlparse(self.page.url)
            query = parse_qs(current.query)
            if (current.netloc != 'on-line.1kuji.com' or current.path != DETAIL_PATH
                    or query.get('pid', [''])[0] != self.config['pid']
                    or query.get('lbdid', [''])[0].upper() != self.target['id'].upper()
                    or re.sub(r'\s+', '', await button.inner_text()) != 'このくじ箱にする'):
                raise ValueError('選箱入口與鎖定箱子不符，已停止。')
        elif await button.get_attribute('data-product-id') != self.config['pid'] or await button.get_attribute('data-display-id') != self.target['id']:
            raise ValueError('排隊按鈕與鎖定箱子不符，已停止。')
        self.metrics['buttonReadyAt'] = now()
        self.event(f'排隊按鈕可用，商品與箱號核對成功，距進箱 {round((time.monotonic()-stage)*1000)} ms')
        self.phase, self.note = 'submitting', '已記錄一次提交，等待網站個人順位；不重送。'
        self.metrics['submittedAt'] = now()
        self.persist()  # Durable before the single click, including across process crashes.
        self.event('即將點擊排隊按鈕（單次提交）')
        await button.click(timeout=8000, no_wait_after=True)
        elapsed = now() - self.metrics.get('foundAt', self.metrics['submittedAt'])
        self.event(f'已觸發網站排隊按鈕一次；發現新箱至點擊完成 {elapsed} ms')
        # Sync cookies immediately after the click so the HTTP session has the
        # latest session state for API-only queue tracking.
        try:
            await asyncio.sleep(1)  # brief wait for page to settle after click
            await self.sync_cookies()
        except Exception:
            pass
        self.task = asyncio.create_task(self.observe_queue())
        self.event('排隊已單次提交，已交由背景監看並釋放提交流程')

    async def _api_poll_loop(self):
        """Read queue JSON every 10 s and inventory HTML every inventorySeconds (default 180) through the logged-in page."""
        POLL_INTERVAL = 10.0
        while not self.cancel.is_set():
            if self.phase in {'submitting', 'waiting', 'ready'}:
                # 1. Poll API wait count
                try:
                    await self.api_wait_count()
                except CloudflarePaused:
                    return
                if self.cancel.is_set():
                    return

                # 2. Refresh inventory via API every inventorySeconds (set in the window, default 180)
                # or immediately if not yet queried from API
                # Shared timestamp: a 30 s recheck restarts this observer, which must not query again at once.
                now_mono = time.monotonic()
                if self.inventory_api_at == 0 or now_mono - self.inventory_api_at >= self.inventory_interval():
                    self.inventory_api_at = now_mono
                    try:
                        await self.query_inventory_api()
                    except CloudflarePaused:
                        return
                    except Exception:
                        self.log_query_failure('庫存')

            try:
                await asyncio.wait_for(self.cancel.wait(), timeout=POLL_INTERVAL)
                return
            except TimeoutError:
                pass

    async def observe_queue(self):
        """Combine visible queue signals with same-profile requests; keep the browser page open."""
        pending_since = time.monotonic()
        navigation_errors = 0
        # Launch the API polling companion task.
        poll_task = asyncio.create_task(self._api_poll_loop())
        try:
            while not self.cancel.is_set():
                page_alive = self.page and not self.page.is_closed()
                api_alive = bool(self.http_session and not self.http_session.closed)
                if not page_alive and not api_alive:
                    break
                # DOM path: only while the browser page is open.
                if page_alive:
                    try:
                        signal = await self.read_detail()
                        navigation_errors = 0
                    except CloudflarePaused:
                        return
                    except Exception:
                        navigation_errors += 1
                        if not self.page or self.page.is_closed() or navigation_errors > 30:
                            # Browser gone; switch to API-only mode.
                            if api_alive:
                                self.note = '獨立視窗關閉，改由背景連線持續更新順位。'
                                self.persist()
                                break
                            raise
                        await asyncio.sleep(0.5)
                        continue
                    if await self.reconcile_queue_page(signal):
                        return
                    if signal.get('paymentTimeout'):
                        if not self.soldout_task or self.soldout_task.done():
                            self.queue_reason = 'PaymentTimeout'
                            self.phase, self.note = 'uncertain', '付款逾時已取消，正在確認後重新排隊。'
                            self.persist()
                            self.soldout_task = asyncio.create_task(self.resume_after_payment_timeout())
                        return
                    if signal.get('soldOut'):
                        self.queue_reason = 'SoldOut'
                        self.queue_alert = True
                        self.phase, self.note = 'uncertain', '箱子售完，正在等待網站返回選箱列表。'
                        self.persist()
                        if not self.soldout_acknowledged:
                            self.soldout_acknowledged = True
                            self.event('網站顯示售完，確認返回選箱列表')
                            try:
                                await self.page.locator('#customAlert .ok-button').click(timeout=5000, no_wait_after=True)
                            except Exception:
                                pass
                    if self.queue_alert:
                        await asyncio.sleep(1)
                        continue
                    if signal['ready']:
                        self.signal_ready()
                    elif (signal.get('ahead') is not None or (signal.get('number') is not None and signal['number'] > 0)) and self.phase != 'ready':
                        number = signal['ahead'] if signal.get('ahead') is not None else signal['number']
                        if self.queue_ahead is None or number < self.queue_ahead:
                            self.queue_no = number
                            self.queue_ahead = number
                            self.phase, self.note = 'waiting', '已確認個人順位；請保持獨立視窗開啟。'
                            self.metrics.setdefault('confirmedAt', now())
                            self.metrics['lastQueueAt'] = now()
                            self.persist()
                            self.event(f'前方還有 {self.queue_ahead} 人')
                    elif self.phase == 'submitting' and time.monotonic()-pending_since > 30:
                        self.phase, self.note = 'uncertain', '30 秒內未確認順位，請人工檢查；不會重送。'
                        self.persist()
                        self.event(self.note)
                try:
                    await asyncio.wait_for(self.cancel.wait(), timeout=1)
                except TimeoutError:
                    pass
            # API-only phase: keep alive until cancel or terminal signal arrives.
            if api_alive and not self.cancel.is_set():
                while not self.cancel.is_set():
                    if self.phase in {'ready', 'uncertain'}:
                        break
                    try:
                        await asyncio.wait_for(self.cancel.wait(), timeout=5)
                    except TimeoutError:
                        pass
        except Exception as e:
            if not self.cancel.is_set():
                self.phase, self.note = 'uncertain', f'無法讀取排隊頁面：{str(e)[:180]}'
                self.persist()
        finally:
            poll_task.cancel()
            try:
                await poll_task
            except asyncio.CancelledError:
                pass

    async def _auto_heal_uncertain(self):
        try:
            async with self.lock:
                if (self.phase != 'uncertain'
                        or (self.soldout_task and not self.soldout_task.done())
                        or (self.requeue_task and not self.requeue_task.done())):
                    return
                await self.inspect_current()
        except Exception:
            pass
        finally:
            self._healing = False
