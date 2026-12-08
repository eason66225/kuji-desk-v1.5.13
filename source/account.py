"""單一帳號（A／B／C）的狀態與流程。各功能分在 account_*.py，最後合成 Account。"""
import aiohttp
import asyncio
import json
import os
import random
import time
from bs4 import BeautifulSoup
from plain_chrome import connect_account_chrome
from playwright.async_api import Error as PlaywrightError, async_playwright
from urllib.parse import urlparse
import kuji_site
from account_cloudflare import CloudflareMixin
from account_queue import QueueMixin
from account_inventory import InventoryMixin
from account_requeue import RequeueMixin
from kuji_site import ACTIVE, CloudflarePaused, DETAIL_PATH, LABELS, LIST_PATH, entry_limited, list_url, now, select_box, validate_config


class Account(CloudflareMixin, QueueMixin, InventoryMixin, RequeueMixin):
    def __init__(self, manager, ident):
        self.manager, self.id = manager, ident
        self.label = f'帳號 {ident}'
        self.chrome_profile_directory = None
        self.profile_context_id = None
        self.browser = None
        self.requeue_task = None
        self.starting = False
        self.context = self.page = self.task = None
        self.http_session: 'aiohttp.ClientSession | None' = None
        self.user_id: 'str | None' = None
        self.lock = asyncio.Lock()
        self.phase, self.note = 'closed', '開啟獨立視窗後，手動登入此帳號。'
        self.config, self.target, self.metrics = {}, None, {}
        self.queue_no = None
        self.soldout_task = None
        self.soldout_attempt = None
        self.auto_requeue_attempt = None   # (pid, box id) already left on the person's rule.
        self.queue_alert = False
        self.queue_reason = None
        self.soldout_acknowledged = False
        self.queue_ahead = None
        self.inventory = {}
        self.exit_available = self.refresh_available = False
        self.events = []
        self.next_check = None
        self.entry_pending = False
        self.cloudflare_paused = False
        self.cloudflare_reload_at = 0
        self.cloudflare_task = None
        self.recheck_error = None
        self.inventory_api_at = 0.0     # time.monotonic() of the last stock query (shared by every caller).
        self.cloudflare_resume = None   # 'watch' / 'queue' to carry on after the current Cloudflare pause.
        self.reattach_mode = None       # Set while reattach() runs, so a challenge met there keeps the plan.
        self.resume_mode = None      # 'watch' / 'queue': carry on by itself once Chrome is reachable.
        self.reattach_error = None
        self.entry_cooldown_until = 0.0
        self.entry_passed_at = None
        self.cancel = asyncio.Event()
        self.journal = manager.runtime / f'job-{ident}.json'
        if self.journal.exists():
            try:
                saved = json.loads(self.journal.read_text(encoding='utf-8'))
                self.config = saved.get('config', {})
                self.label = saved.get('label', self.label)
                self.chrome_profile_directory = saved.get('chromeProfile')
                self.resume_mode = saved.get('resume') or (
                    'watch' if saved.get('phase') == 'watching' else 'queue' if saved.get('phase') in ACTIVE else None)
                if saved.get('phase') in ACTIVE:
                    self.phase = 'uncertain'
                    self.target, self.metrics = saved.get('target'), saved.get('metrics', {})
                    self.note = '上次任務未結束：不會自動重送。請先確認網站排隊狀態。'
            except (ValueError, OSError):
                self.phase, self.note = 'uncertain', '上次紀錄無法讀取，請確認網站狀態後結束本次任務。'

    def saved_resume(self):
        # A Cloudflare pause saves the phase as idle/uncertain; remember what to carry on with, so a
        # restart during the pause (e.g. a version swap) still reattaches. Cleared once the person acts.
        return self.resume_mode or (self.cloudflare_resume if self.cloudflare_paused else None)

    def persist(self):
        value = {'phase':self.phase, 'label':self.label, 'config':self.config, 'target':self.target, 'metrics':self.metrics, 'chromeProfile':self.chrome_profile_directory,
                 'resume':self.saved_resume()}
        temp = self.journal.with_suffix('.tmp')
        with temp.open('w', encoding='utf-8') as f:
            json.dump(value, f, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        temp.replace(self.journal)

    def event(self, message):
        record = {'at':now(), 'message':message, 'pid':self.config.get('pid'),
                  'boxId':(self.target or {}).get('id'), 'boxSeq':(self.target or {}).get('seq')}
        self.events.append(record)
        self.events = self.events[-500:]
        try:
            with (self.manager.runtime / f'events-{self.id}.jsonl').open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(record, ensure_ascii=False) + '\n')
        except OSError:
            pass

    def state(self):
        opened = self.page is not None and not self.page.is_closed()
        has_session = bool(self.http_session and not self.http_session.closed)
        page_url = urlparse(self.page.url) if opened else None
        if self.manager.login_only:
            phase = 'idle' if opened else 'closed'
            return {'id':self.id, 'label':self.label, 'phase':phase,
                    'phaseLabel':'僅供登入' if opened else LABELS[phase], 'opened':opened,
                    'note':self.note if opened and self.phase == 'idle' else '背景服務已關閉，可手動登入獨立視窗。',
                    'events':self.events[-500:]}
        if opened and not self.cloudflare_paused and not (self.requeue_task and not self.requeue_task.done()) and not (self.soldout_task and not self.soldout_task.done()) and self.phase == 'uncertain' and (not self.task or self.task.done()) and not getattr(self, '_healing', False):
            self._healing = True
            asyncio.create_task(self._auto_heal_uncertain())
        if (opened and self.phase=='idle' and self.entry_pending and not self.lock.locked()
                and (not self.task or self.task.done()) and not self.manager.shutting_down):
            self.task=asyncio.create_task(self.recover_entry())
        return {'id':self.id, 'label':self.label, 'phase':self.phase, 'phaseLabel':LABELS[self.phase],
                'note':self.note, 'opened':opened, 'hasSession':has_session,
                'target':self.target, 'queueNo':self.queue_no,
                'metrics':self.metrics, 'inventory':self.inventory, 'queueAhead':self.queue_ahead, 'soldOut':self.queue_reason == 'SoldOut' or (self.inventory.get('remaining') == 0 if self.inventory else False),
                'requeuePending':bool(self.requeue_task and not self.requeue_task.done()),
                'canRequeue':opened and not (self.requeue_task and not self.requeue_task.done()) and self.phase in {'idle','waiting','ready','uncertain'},
                'canRestart':True,
                'canInspect':opened and self.phase not in {'opening','submitting','leaving'},
                'canRefresh':opened and not self.cloudflare_paused and self.phase not in {'watching','opening','submitting','leaving'}
                    and page_url and page_url.netloc == 'on-line.1kuji.com' and page_url.path == DETAIL_PATH,
                'canReload':self.reload_allowed(),
                'events':self.events[-500:], 'config':self.config,
                'nextCheckAt':self.next_check, 'url':self.page.url if opened else None,
                'canStart':(has_session or opened) and self.phase in {'idle','closed'},
                'canStop':self.phase in {'watching','recovering'} or self.entry_pending or bool(self.requeue_task and not self.requeue_task.done()), 'canReset':self.phase in {'uncertain','ready','waiting'}, 'entryPassedAt':self.entry_passed_at}

    async def sync_cookies(self):
        # The attached browser owns authentication and all website requests.
        return

    async def open(self, data):
        browser = getattr(self, 'browser', None)
        if browser is not None and not browser.is_connected():
            self.on_browser_disconnected(browser)
        if self.page and not self.page.is_closed() and not data.get('chooseProfile'):
            try:
                await asyncio.wait_for(self.focus_window(), timeout=8)
                return
            except (PlaywrightError, TimeoutError):
                await self.cancel_observer()
                if self.page:
                    self.page.remove_listener('close', self.on_closed)
                    self.page.remove_listener('websocket', self.watch_socket)
                    self.page = None
        config = None if self.manager.login_only else validate_config(data)
        browser, context, page = await connect_account_chrome(self.manager.playwright, self.manager.runtime, self.id)
        self.browser = browser
        browser.on('disconnected', lambda *_: self.on_browser_disconnected(browser))
        session = await context.new_cdp_session(page)
        try:
            profile_id = (await session.send('Target.getTargetInfo'))['targetInfo'].get('browserContextId')
        finally:
            await session.detach()
        self.chrome_profile_directory = self.id
        if self.context and hasattr(self, 'context_close_callback'):
            self.context.remove_listener('close', self.context_close_callback)
        if self.page:
            self.page.remove_listener('close', self.on_closed)
            self.page.remove_listener('websocket', self.watch_socket)
        self.profile_context_id = profile_id
        self.context, self.page = context, page
        self.cancel.clear()
        self.entry_pending = False
        self.context_close_callback = lambda *_: self.on_context_closed(context)
        context.on('close', self.context_close_callback)
        page.on('close', self.on_closed)
        page.on('websocket', self.watch_socket)
        if config is not None:
            self.config = config
        if self.phase == 'closed':
            self.phase = 'idle'
        self.resume_mode = None
        self.note = '已開啟帳號 '+self.id+' 的專用 Chrome，請在視窗內手動登入與完成驗證。'
        self.persist()
        self.event(self.note)
        await page.bring_to_front()

    def on_browser_disconnected(self, browser):
        if getattr(self, 'browser', None) is not browser:
            return
        self.browser = None
        if self.phase == 'watching' or self.entry_pending:
            self.resume_mode = 'watch'
        elif self.phase in ACTIVE:
            self.resume_mode = 'queue'
        self.cancel.set()
        for task in (self.task, self.soldout_task):
            if task and not task.done():
                task.cancel()
        self.entry_pending = False
        self.context = self.page = None
        self.phase = 'uncertain' if self.target else 'closed'
        self.note = '專用 Chrome 連線中斷，請重新開啟／登入並確認網站隊伍。'
        self.persist()
        self.event(self.note)

    async def focus_window(self):
        if not self.page or self.page.is_closed():
            raise ValueError('請先開啟獨立視窗。')
        session = await self.context.new_cdp_session(self.page)
        try:
            window = await session.send('Browser.getWindowForTarget')
            if window['bounds']['windowState'] == 'minimized':
                await session.send('Browser.setWindowBounds', {
                    'windowId':window['windowId'], 'bounds':{'windowState':'normal'}})
        finally:
            await session.detach()
        await self.page.bring_to_front()

    def on_context_closed(self, context):
        if self.context is not context:
            return
        self.context = self.page = None
        self.entry_pending = False
        self.on_closed()

    def on_closed(self, *_):
        self.cancel.set()
        if self.phase in {'opening', 'submitting', 'leaving'}:
            self.phase, self.note = 'uncertain', '獨立視窗已關閉，排隊可能中斷；請人工確認，不會自動重送。'
        elif self.phase in {'waiting', 'ready'}:
            # API polling loop will keep running; don't downgrade to uncertain yet.
            self.note = '獨立視窗已關閉，順位更新已停止。請重新開啟並確認網站狀態。'
        elif self.phase not in {'uncertain'}:
            self.phase, self.note = 'closed', '獨立視窗已關閉。'
        self.persist()
        self.event(self.note)

    def watch_socket(self, socket):
        if socket.url == 'wss://on-line.1kuji.com/_webapi/LotteryBoxQueue':
            socket.on('framereceived', self.socket_message)

    def socket_message(self, payload):
        # Passive observation only: never send WebSocket messages ourselves.
        try:
            data = json.loads(payload)
        except (ValueError, TypeError):
            return
        if self.manager.login_only or self.phase not in {'submitting','waiting','ready','uncertain'}:
            return
        if not isinstance(data, dict):
            return
        action = data.get('Action')
        if action == 'YourTurn':
            self.signal_ready()
        elif action in {'Close','SoldOut','TimeUp','EndViewing'}:
            self.queue_reason = action
            self.queue_alert = True
            self.phase, self.note = 'uncertain', f'網站通知 {action}，請切回視窗確認。'
            self.persist()
            self.event(self.note)

    def signal_ready(self):
        if self.phase == 'ready':
            return
        self.phase, self.note = 'ready', '輪到你了，請切回獨立視窗手動繼續。'
        self.metrics['readyAt'] = now()
        self.persist()
        self.event('輪到你了')

    async def start(self, data):
        # One start at a time: observers that all see the same returned list must not each begin a hunt (1.5.56).
        if self.starting:
            raise ValueError('此帳號正在開始監看，請稍候；不會重複啟動。')
        self.starting = True
        try:
            await self._start(data)
        finally:
            self.starting = False

    async def _start(self, data):
        if self.phase not in {'idle','closed'}:
            raise ValueError('此帳號已有任務。先檢查網站狀態，再結束本次任務；不會覆蓋或重送。')
        # Require either a live HTTP session (cookie synced) or an open browser.
        # If the browser is open and on the same list page, also sync cookies first.
        has_session = bool(self.http_session and not self.http_session.closed)
        browser_open = bool(self.page and not self.page.is_closed())
        if self.cloudflare_paused:
            if not browser_open:
                raise CloudflarePaused(self.note)
            _, pid = list_url(self.page.url)
            body = await self.page.content()
            self.check_cloudflare(BeautifulSoup(body, 'html.parser').get_text(' '))
            kuji_site.parse_boxes(body)
            if pid != validate_config(data)['pid']:
                raise ValueError('請先回到設定商品的選箱列表。')
            self.cloudflare_paused = False
        if not has_session and not browser_open:
            raise ValueError('請先開啟獨立視窗並登入，以建立 HTTP session。')
        self.config = validate_config(data)
        if browser_open:
            gate = False
            if callable(getattr(self.page, 'content', None)):
                try:
                    res = self.page.content()
                    content = await res if asyncio.iscoroutine(res) else (res if isinstance(res, str) else '')
                    gate = entry_limited(BeautifulSoup(content, 'html.parser').get_text()) if content else False
                except Exception:
                    pass
            if (not self.config['pid'] or urlparse(self.config['url']).path != LIST_PATH
                    or urlparse(self.page.url).path == '/Form/Product/ProductDetail.aspx'
                    or gate):
                if gate and not self.config.get('entryRefresh', True):
                    raise ValueError('網站目前限制入場；已關閉自動入場刷新，請在獨立視窗手動操作。')
                self.begin_entry()
                return
        if not self.config['pid']:
            raise ValueError('請先開啟獨立視窗並選擇商品。')
        self.entry_pending=False
        # Sync cookies from browser when it is open so the HTTP session is fresh.
        if browser_open:
            if urlparse(self.page.url).path == '/Form/Product/ProductDetail.aspx':
                await self.wait_temporary_page()
                await self.follow_product_to_list()
            await self.sync_cookies()
            has_session = bool(self.http_session and not self.http_session.closed)
        if not has_session and not browser_open:
            raise ValueError('尚未登入或 Cookie 無效，請在獨立視窗重新登入。')
        held = None
        if browser_open and urlparse(self.page.url).path == DETAIL_PATH:
            held = await self.leave_unqueued_box()
        # Establish baseline: use visible DOM if browser is open, otherwise HTTP fetch.
        if browser_open:
            boxes = kuji_site.parse_boxes(await self.page.content())
        else:
            boxes = await self.fetch_boxes()
        self.baseline = max((b['seq'] for b in boxes), default=0)
        held = next((b for b in boxes if held and b['id'] == held and b['amount'] == self.config['count']), None)
        if held:   # The box the person was looking at is still full: let the hunt queue it.
            self.baseline = min(self.baseline, held['seq'] - 1)
        self.phase, self.note = 'watching', f'基準 BOX-{self.baseline:05d}，等待新開滿箱。'
        self.target, self.queue_no = None, None
        self.queue_ahead, self.inventory = None, {}
        self.exit_available = self.refresh_available = False
        self.queue_alert = False
        self.queue_reason = None
        self.soldout_acknowledged = False
        self.metrics = {k:v for k,v in self.metrics.items() if k in {'lastCheckedAt','requestMs'}}
        self.metrics['startedAt'] = now()
        self.cancel = asyncio.Event()
        self.persist()
        self.event(f'開始監看新 {self.config["count"]} 枚箱；基準 {self.baseline:05d}')
        self.task = asyncio.create_task(self.hunt())

    async def navigate_list(self, data):
        if self.phase in {'watching','opening','submitting','leaving'} or not self.page or self.page.is_closed():
            raise ValueError('請先停止目前監看，或等候正在送出的操作完成。')
        url = urlparse(self.page.url)
        if url.path.startswith('/Form/Order/'):
            raise ValueError('目前在購買頁，請先在網站完成或取消。')
        signal = await self.read_detail()
        if signal.get('exitVisible') or signal.get('ahead') is not None:
            raise ValueError('目前仍在隊伍中，請使用「離開目前箱並監看」正式退出。')
        await self.cancel_observer()
        config = validate_config(data)
        await self.page.goto(config['url'], wait_until='domcontentloaded', timeout=30000)
        self.clear_queue_state()
        self.config = config
        self.phase, self.note = 'idle', '已開啟選箱列表，可以開始監看。'
        self.persist()

    async def cancel_observer(self):
        self.cancel.set()
        if self.task and self.task is not asyncio.current_task():
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        self.task = None

    def clear_queue_state(self):
        self.target, self.queue_no, self.queue_ahead = None, None, None
        self.inventory, self.next_check = {}, None
        self.exit_available = self.refresh_available = False
        self.queue_alert, self.queue_reason = False, None
        self.soldout_attempt = None
        self.auto_requeue_attempt = None
        self.metrics.pop('queueApiAt', None)

    async def inspect_current(self):
        if not self.page or self.page.is_closed():
            raise ValueError('請先開啟獨立視窗。')
        if self.phase in {'opening','submitting','leaving'}:
            raise ValueError('目前操作正在送出，請稍後重新查看。')
        if self.phase == 'watching':
            return
        await self.cancel_observer()
        signal = await self.read_detail()
        self.cloudflare_paused = False
        if await self.reconcile_queue_page(signal):
            return
        if signal.get('exitVisible') or signal.get('ahead') is not None or signal.get('ready'):
            self.cancel = asyncio.Event()
            self.task = asyncio.create_task(self.observe_queue())
            if signal.get('ready'):
                self.phase = 'ready'
                self.signal_ready()
            elif signal.get('ahead') is not None:
                self.queue_ahead = self.queue_no = signal['ahead']
                self.phase, self.note = 'waiting', f'已接續隊伍，前方還有 {self.queue_ahead} 人。'
            else:
                self.phase, self.note = 'waiting', '已重新接續目前視窗的隊伍資訊。'
        else:
            inventory = self.inventory
            self.clear_queue_state()
            self.inventory = inventory
            self.phase, self.note = 'idle', '目前頁面未顯示個人隊伍，可返回選箱列表。'
        self.persist()

    def recheck_allowed(self, locked=False):
        # Waiting on the box page only. At the turn (ready) the person may be on the order page: leave it alone.
        return (self.phase == 'waiting' and not self.cloudflare_paused
                and self.page is not None and not self.page.is_closed() and (locked or not self.lock.locked())
                and urlparse(self.page.url).path == DETAIL_PATH
                and not (self.soldout_task and not self.soldout_task.done())
                and not (self.requeue_task and not self.requeue_task.done()))

    async def periodic_recheck(self):
        """While waiting in a queue: query the stock, then 重新查看 once, like pressing 配率 then 重新查看.
        Both only read: the stock is fetched through the logged-in page and the page itself is read, never
        reloaded or clicked. Skipped at the turn and while sold-out or requeue follow-ups run."""
        if not self.recheck_allowed():
            return
        async with self.lock:
            if not self.recheck_allowed(locked=True):
                return
            try:
                await self.query_inventory_api()
            except CloudflarePaused:
                return
            except Exception:
                self.log_query_failure('庫存')
            if ((self.soldout_task and not self.soldout_task.done()) or (self.requeue_task and not self.requeue_task.done())
                    or not self.recheck_allowed(locked=True)):
                return
            try:
                await self.inspect_current()
                self.recheck_error = None
            except CloudflarePaused:
                return   # check_cloudflare already paused and will resume the queue after the check.
            except Exception as error:
                # inspect_current stops the observer first; never leave a live queue unwatched.
                if self.phase in {'waiting', 'ready', 'submitting'} and (not self.task or self.task.done()):
                    self.cancel = asyncio.Event()
                    self.task = asyncio.create_task(self.observe_queue())
                message = str(error)[:160]
                if message != self.recheck_error:   # Log each distinct failure once, not every 30 s.
                    self.recheck_error = message
                    self.event('定時重新查看未完成，已接續原本的隊伍監看：' + message)

    async def restart_account(self, data):
        await self.cancel_observer()
        await self.open({**data, 'chooseProfile':True})
        self.event('已連接此帳號的專用 Chrome，請確認帳號與商品。')

    async def hunt(self):
        try:
            empty_since = None
            first_check = True
            network_failures = 0
            while not self.cancel.is_set():
                delay = 0 if first_check else random.uniform(self.config['minSeconds'], self.config['maxSeconds'])
                first_check = False
                self.next_check = now() + round(delay*1000)
                if delay:
                    try:
                        await asyncio.wait_for(self.cancel.wait(), timeout=delay)
                        return
                    except TimeoutError:
                        pass
                if self.cancel.is_set():
                    return
                if urlparse(self.page.url).path != LIST_PATH:
                    raise ValueError('獨立視窗已離開選箱列表，已停止監看。')
                try:
                    boxes = await self.fetch_boxes()
                except (TimeoutError, aiohttp.ClientConnectionError) as error:
                    network_failures += 1
                    reason = type(error).__name__ + (': ' + str(error)[:160] if str(error) else '')
                    if network_failures >= 3:
                        raise ValueError(f'連續3次查詢連線失敗，監看停止：{reason}') from error
                    self.note = f'查詢暫時失敗（{network_failures}/3）：{reason}；等待後重試。'
                    self.event(self.note)
                    self.persist()
                    try:
                        await asyncio.wait_for(self.cancel.wait(), timeout=5 * network_failures)
                        return
                    except TimeoutError:
                        pass
                    continue
                if network_failures:
                    self.event('查詢連線恢復，繼續監看新箱')
                    self.note = '查詢連線已恢復，繼續等待新開滿箱。'
                    network_failures = 0
                if self.cancel.is_set():
                    return
                if not boxes:
                    if empty_since is None:
                        empty_since = time.monotonic()
                        self.note = '列表目前沒有籤筒，等待新箱；連續1小時無箱將停止監看。'
                        self.event(self.note)
                    if time.monotonic() - empty_since >= 3600:
                        self.phase, self.note = 'idle', '列表連續1小時無籤筒，已停止監看。'
                        self.persist();self.event(self.note)
                        return
                    continue
                if empty_since is not None:
                    self.event('列表出現籤筒，無箱等待計時已歸零')
                    empty_since = None
                candidate = select_box(boxes, self.baseline, self.config['count'])
                if candidate:
                    self.target = candidate
                    self.metrics['foundAt'] = now()
                    self.phase, self.note = 'opening', f'發現新箱 BOX-{candidate["seq"]:05d}，準備排隊。'
                    self.next_check = None
                    self.persist()
                    self.event(self.note)
                    await self.enter_queue()
                    return
        except asyncio.CancelledError:
            raise
        except CloudflarePaused:
            return
        except Exception as e:
            self.phase, self.note = 'uncertain', (type(e).__name__ + ': ' + (str(e) or '未提供詳細訊息'))[:300]
            self.persist()
            self.event(self.note)
        finally:
            self.next_check = None

    async def reattach(self):
        """Take over the account's still-running Chrome again and carry on (after a restart or a CDP drop).

        Never launches Chrome, never navigates: open() adopts the existing tab, inspect_current()
        only reads it. A queue therefore just continues; a list page goes back to watching.
        """
        mode = self.resume_mode
        try:
            async with self.lock:
                self.reattach_mode = mode
                if (not mode or self.manager.shutting_down or self.manager.login_only
                        or (self.page and not self.page.is_closed())):
                    return
                async with self.manager.browser_lock:
                    if self.manager.playwright is None:
                        self.manager.playwright = await async_playwright().start()
                await self.open(dict(self.config))
                await self.inspect_current()
                if mode == 'watch' and self.phase in {'idle', 'closed'} and not self.cloudflare_paused:
                    await self.start(dict(self.config))
                self.event('已自動接回專用 Chrome 並接續' + ('監看' if self.phase == 'watching' else '原本的工作'))
            self.reattach_error = None
        except asyncio.CancelledError:
            raise
        except Exception as error:
            message = str(error)[:160]
            if message != self.reattach_error:  # Log each distinct failure once, not every 30 s.
                self.reattach_error = message
                self.event('自動接回未完成，稍後再試：' + message)
        finally:
            self.reattach_mode = None

    async def stop(self):
        if self.phase not in {'watching','recovering'} and not self.entry_pending:
            raise ValueError('只有監看中的任務可停止；不會代你退出既有隊伍。')
        if self.cloudflare_task:
            self.cloudflare_task.cancel()
        self.entry_pending=False
        self.cancel.set()
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
            self.task = None
        self.phase, self.note, self.next_check = 'idle', '已停止監看。', None
        self.resume_mode = None
        self.persist()
        self.event(self.note)

    async def reset(self):
        if self.phase not in {'uncertain','waiting','ready'}:
            raise ValueError('目前不能結束任務，請先停止監看或等候排隊結果。')
        self.cancel.set()
        if self.task:
            await self.task
        self.phase, self.note = ('idle' if self.page and not self.page.is_closed() else 'closed'), '已結束助手任務；網站隊伍不會因此取消。'
        self.resume_mode = None
        self.target, self.queue_no, self.next_check = None, None, None
        self.queue_ahead, self.inventory = None, {}
        self.exit_available = self.refresh_available = False
        self.persist()
        self.event(self.note)
