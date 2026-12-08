"""Account 的查箱與查配率：讀選箱列表、箱子明細、配率，以及售完或付款逾時後接續。"""
import asyncio
import time
from bs4 import BeautifulSoup
from details import READ_DETAIL, parse_detail_html, parse_detail_text
from playwright.async_api import Error as PlaywrightError, TimeoutError as PlaywrightTimeoutError
from urllib.parse import parse_qs, urlparse
import kuji_site
from kuji_site import DETAIL_PATH, FETCH_BOX_HTML, INVENTORY_SECONDS, LIST_PATH, list_url, now, prize_key


class InventoryMixin:
    async def fetch_boxes(self):
        started = time.monotonic()
        page = self.page
        if not page or page.is_closed():
            raise ValueError('Chrome 分頁已關閉，監看停止。')
        page_url = page.url
        _, pid = list_url(page_url)
        if pid != self.config['pid']:
            raise ValueError('目前分頁是其他商品，監看停止。')
        response = await page.evaluate(FETCH_BOX_HTML, page_url)
        if self.cancel.is_set():
            raise asyncio.CancelledError()
        if self.page is not page or page.url != page_url:
            raise ValueError('查詢期間分頁已切換，監看停止。')
        self.check_cloudflare(headers=response['headers'])
        if response['status'] != 200:
            raise ValueError('選箱查詢回傳 HTTP '+str(response['status'])+'，請查看網站。')
        _, pid = list_url(response['url'])
        if pid != self.config['pid']:
            raise ValueError('選箱查詢導向其他商品，監看停止。')
        body = response['html']
        self.check_cloudflare(BeautifulSoup(body, 'html.parser').get_text(' '))
        boxes = kuji_site.parse_boxes(body)
        self.metrics.update(lastCheckedAt=now(), requestMs=round((time.monotonic()-started)*1000))
        return boxes

    async def read_detail(self):
        signal = await self.page.evaluate(READ_DETAIL)
        if signal.get('loading'):
            # Same outcome as the old script error, so every caller keeps its error path.
            raise PlaywrightError('頁面仍在載入')
        self.check_cloudflare(signal.get('text', ''))
        info = parse_detail_text(signal.get('text', ''))
        self.exit_available = bool(signal.get('exitVisible'))
        self.refresh_available = bool(signal.get('refreshEnabled'))
        if (info['remaining'] is not None or info['prizes']):
            if not self.inventory or self.inventory.get('source') != 'api':
                self.inventory = {k:v for k,v in info.items() if k != 'ahead'}
                self.inventory['readAt'] = now()
        signal['ahead'] = (self.queue_ahead if self.matches_target() and urlparse(signal.get('url', self.page.url)).path == DETAIL_PATH and now()-self.metrics.get('queueApiAt', 0) < 30000
                           else info['ahead'])
        return signal

    async def query_inventory_api(self):
        if self.cloudflare_paused or self.phase in {'watching','opening','leaving'}:
            return {}
        if not self.page or self.page.is_closed():
            return {}
        current = urlparse(self.page.url)
        if current.netloc != 'on-line.1kuji.com' or current.path != DETAIL_PATH:
            return {}
        source, page = self.page.url, self.page
        self.inventory_api_at = time.monotonic()
        response = await page.evaluate(FETCH_BOX_HTML, source)
        if self.page is not page or page.url != source:
            return {}
        self.check_cloudflare(headers=response['headers'])
        self.check_cloudflare(BeautifulSoup(response['html'], 'html.parser').get_text(' '))
        returned = urlparse(response['url'])
        expected = parse_qs(current.query)
        actual = parse_qs(returned.query)
        if (response['status'] != 200 or returned.netloc != current.netloc or returned.path != DETAIL_PATH
                or any(actual.get(key) != expected.get(key) for key in ('pid','lbdid'))):
            self.log_query_failure('庫存')
            return {}
        info = parse_detail_html(response['html'])
        if info['remaining'] is None and not info['prizes']:
            self.log_query_failure('庫存')
            return {}
        self.inventory = {k:v for k,v in info.items() if k != 'ahead'}
        self.inventory.update(source='api', readAt=now())
        if self.phase in {'submitting','waiting','ready','uncertain'}:
            await self.api_wait_count()
        if self.page is not page or page.url != source:
            return {}
        self.persist()
        self.event(f'已查詢最新籤數：剩餘 {info["remaining"]} 枚')
        if info['remaining'] == 0 and self.target and self.matches_target():
            key = (self.config.get('pid'), self.target['id'])
            self.queue_reason, self.queue_alert = 'SoldOut', True
            if (self.soldout_attempt != key
                    and (not self.soldout_task or self.soldout_task.done())):
                self.soldout_attempt = key
                self.soldout_task = asyncio.create_task(self.resume_after_soldout(key))
        elif self.target and self.matches_target():
            gone = self.watched_prizes_gone()
            if gone:
                self.request_auto_requeue('、'.join(gone)+' 已抽完')
        return self.inventory

    def watched_prizes_gone(self):
        """Watched prizes this box's fresh stock shows at 0. A prize not listed never counts."""
        wanted = self.config.get('requeuePrizes') or []
        gone = []
        for prize in (self.inventory or {}).get('prizes') or []:
            key = prize_key(prize.get('label'))
            if key in wanted and prize.get('remaining') == 0 and key not in gone:
                gone.append(key)
        return gone

    def inventory_interval(self):
        return self.config.get('inventorySeconds') or INVENTORY_SECONDS

    async def resume_after_soldout(self,key):
        async with self.lock:
            if (self.manager.shutting_down or key!=(self.config.get('pid'),(self.target or {}).get('id'))
                    or self.queue_reason!='SoldOut'):
                return
            if not self.page or self.page.is_closed():
                self.event('籤筒已售完，請開啟獨立視窗後離箱重新監看。')
                return
            self.event('查詢確認0籤，自動離開本箱並返回列表監看')
            try:
                await self.leave_and_requeue()
            except Exception as error:
                self.event('售完後重新監看未完成：'+str(error)[:200])

    async def resume_after_payment_timeout(self):
        async with self.lock:
            try:
                if self.manager.shutting_down or self.queue_reason != 'PaymentTimeout':
                    return
                signal = await self.read_detail()
                if not signal.get('paymentTimeout'):
                    return
                target = dict(self.target or {})
                pid = self.config.get('pid')
                current = urlparse(self.page.url)
                if current.netloc != 'on-line.1kuji.com' or parse_qs(current.query).get('pid',[''])[0] != pid or not target.get('id'):
                    raise ValueError('商品或箱號不符，停止自動重排。')
                self.event('確認付款逾時取消，單次確認後重新排隊')
                await self.page.locator('#customAlert .ok-button').click(timeout=5000, no_wait_after=True)
                await self.page.wait_for_url(lambda value: urlparse(str(value)).path == LIST_PATH
                    and parse_qs(urlparse(str(value)).query).get('pid',[''])[0] == pid,
                    wait_until='commit', timeout=15000)
                await self.page.wait_for_load_state('domcontentloaded', timeout=15000)
                signal = await self.read_detail()
                if signal.get('exitVisible') or signal.get('ahead') is not None or signal.get('ready'):
                    raise ValueError('仍有有效隊伍，停止自動重排。')
                boxes = kuji_site.parse_boxes(await self.page.content())
                candidate = next((box for box in boxes if box['id'] == target['id'] and box['amount'] > 0), None)
                if candidate is None:
                    raise ValueError('原箱已無庫存或不存在，請重新選箱。')
                await self.cancel_observer()
                self.cancel = asyncio.Event()
                self.clear_queue_state()
                self.target = candidate
                self.phase, self.note = 'opening', '逾時取消已確認，重新排入原箱。'
                self.persist()
                await self.enter_queue()
            except Exception as error:
                self.phase, self.note = 'uncertain', '逾時重排未完成：'+str(error)[:200]
                self.persist()
                self.event(self.note)

    async def refresh_inventory(self):
        if self.phase in {'opening','submitting','leaving'} or not self.page or self.page.is_closed():
            raise ValueError('請先進入箱子，並等目前操作完成。')
        current = urlparse(self.page.url)
        if current.netloc != 'on-line.1kuji.com' or current.path != DETAIL_PATH:
            raise ValueError('目前不是箱子詳情頁，可先按「重新查看／修復」。')
        # Normal browser reload is the F5 operation. Never click the site's
        # inventory refresh button, and do not impose its button cooldown.
        await self.page.reload(wait_until='domcontentloaded', timeout=15000)
        signal = await self.read_detail()
        if signal.get('ahead') is not None or signal.get('ready') or signal.get('exitVisible'):
            if self.phase in {'uncertain', 'idle'} or not self.task or self.task.done():
                self.cancel = asyncio.Event()
                self.task = asyncio.create_task(self.observe_queue())
                self.note = '已接續目前視窗的隊伍資訊。'
                self.persist()
        self.event('已執行整頁重新整理（F5），未點網站庫存更新按鈕')

    def same_box_detail(self, first, second):
        """True when both URLs are the same product's same box detail page."""
        a, b = urlparse(first), urlparse(second)
        qa, qb = parse_qs(a.query), parse_qs(b.query)
        return (a.path == b.path == DETAIL_PATH and b.scheme == 'https' and b.netloc == 'on-line.1kuji.com'
                and qa.get('pid') == qb.get('pid') and qa.get('lbdid') == qb.get('lbdid'))

    @staticmethod
    def describe_url_change(first, second):
        # Diagnostic only: path and parameter names, never full query values.
        a, b = urlparse(first), urlparse(second)
        qa, qb = parse_qs(a.query), parse_qs(b.query)
        same = lambda key: '同' if qa.get(key) == qb.get(key) else '不同'
        return (f'前 {a.path}?{",".join(sorted(qa))}；後 {b.netloc}{b.path}?{",".join(sorted(qb))}；'
                f'pid {same("pid")}、lbdid {same("lbdid")}')

    async def read_loaded_detail(self, attempts=5):
        """Read the page only once it has content; a reload in progress is retried."""
        for attempt in range(attempts):
            try:
                await self.page.wait_for_load_state('domcontentloaded', timeout=5000)
                return await self.read_detail()
            except (PlaywrightError, PlaywrightTimeoutError):
                await asyncio.sleep(1)
        raise ValueError('網頁一直在載入，未點任何按鈕；請等畫面出現後再按一次。')
