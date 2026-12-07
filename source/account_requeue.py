"""Account 的離箱與重排：輪到後取消購買頁、退出入口、回到列表再排隊。不自動付款。"""
import asyncio
import re
from details import parse_detail_text
from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from urllib.parse import parse_qs, urlencode, urlparse
import kuji_site
from kuji_site import CloudflarePaused, DETAIL_PATH, LIST_PATH, ORDER_PATH, ORIGIN, now, validate_config


class RequeueMixin:
    async def leave_unqueued_box(self):
        """From a box page this account is not queued on, go back to the list before watching.

        Returns the box id when it belongs to the same product, so the hunt may still pick it.
        """
        signal = await self.read_detail()
        if signal.get('exitVisible') or signal.get('ahead') is not None or signal.get('ready'):
            raise ValueError('目前仍在此箱隊伍中，不會離開；要換箱請用「離箱」。')
        query = parse_qs(urlparse(self.page.url).query)
        same = query.get('pid', [''])[0] == self.config.get('pid')
        await self.page.goto(self.config['url'], wait_until='domcontentloaded', timeout=30000)
        self.clear_queue_state()
        self.event('目前箱頁未在隊伍中，已返回選箱列表再開始監看')
        return query.get('lbdid', [''])[0].upper() if same else None

    async def wait_turn_screen(self, attempts=10):
        """The turn is known but the notice / purchase entry is not shown yet (the site
        switches screens right after the turn). Wait for it; never fall back to the exit."""
        for _ in range(attempts):
            await asyncio.sleep(1)
            signal = await self.read_loaded_detail()
            if signal.get('ready'):
                return signal
        raise ValueError('已輪到你，但輪到提示與購入入口都沒有出現；未點任何按鈕，請確認畫面後再按一次離箱。')

    async def wait_returned_list(self, config):
        # After the single confirmation click the site sometimes needs well over 15 s to
        # return (observed 13–18 s). Wait longer; on timeout never click again: the caller
        # re-reads the actual page and restarts only on the same product's list.
        try:
            await self.page.wait_for_url(lambda url: urlparse(str(url)).netloc == 'on-line.1kuji.com'
                and urlparse(str(url)).path == LIST_PATH
                and parse_qs(urlparse(str(url)).query).get('pid',[''])[0] == config['pid'],
                wait_until='commit', timeout=45000)
            await self.page.wait_for_load_state('domcontentloaded', timeout=15000)
        except PlaywrightTimeoutError:
            if urlparse(self.page.url).path == DETAIL_PATH:
                # Seen live: after one cancel the site went back to the box page with the
                # turn still held. Never cancel twice on our own; the person decides.
                raise ValueError('網站取消後回到原箱頁，可能仍是你的回合；未再點擊，請確認畫面後再按一次離箱。')
            self.event('網站返回選箱列表超過 45 秒，改依目前頁面判斷，不重送')

    def matches_target(self):
        if not self.page or not self.target:
            return False
        url = urlparse(self.page.url)
        query = parse_qs(url.query)
        return (url.scheme == 'https' and url.netloc == 'on-line.1kuji.com'
                and url.path == DETAIL_PATH and query.get('pid',[''])[0] == self.config.get('pid')
                and query.get('lbdid',[''])[0] == self.target.get('id'))

    async def cancel_turn_purchase(self, config):
        # Only the explicit requeue request may enter step 1 to reach cancellation.
        current = urlparse(self.page.url)
        if current.scheme != 'https' or current.netloc != 'on-line.1kuji.com':
            raise ValueError('已離開原網站，停止離箱。')
        if current.path == DETAIL_PATH:
            if parse_qs(current.query).get('pid',[''])[0] != config['pid']:
                raise ValueError('目前箱頁商品已變更，停止離箱。')
            before = self.page.url
            alert = self.page.locator('#customAlert')
            if await alert.is_visible():
                text = await alert.inner_text()
                if 'あなたの番です' not in text or 'くじ箱画面に進みます' not in text:
                    raise ValueError('輪到提示內容不符，未自動確認。')
                await alert.locator('.ok-button').click(timeout=8000, no_wait_after=True)
                await alert.wait_for(state='hidden', timeout=8000)
                await self.page.wait_for_load_state('domcontentloaded', timeout=15000)
            # The site may reload or adjust the URL after the turn notice; accept it only
            # while it is still the same product's same box.
            if not self.same_box_detail(before, self.page.url):
                raise ValueError('輪到確認後已不是同一箱，請重新查看。（'+self.describe_url_change(before, self.page.url)+'）')
            before = self.page.url
            purchase = self.page.locator('[id$="_lbMoveToCartFlow"]')
            await purchase.wait_for(state='visible', timeout=8000)
            if await purchase.count() != 1 or not await purchase.is_visible():
                raise ValueError('未找到唯一的輪到後購入入口，未繼續。')
            if self.page.url != before:
                raise ValueError('購入入口確認期間頁面已變更，未繼續。')
            self.event('依手動離箱要求進入訂單確認頁，僅為使用網站取消入口')
            await purchase.click(timeout=8000, no_wait_after=True)
            await self.page.wait_for_url(lambda url: urlparse(str(url)).netloc == 'on-line.1kuji.com'
                and urlparse(str(url)).path == ORDER_PATH, wait_until='commit', timeout=15000)
        await self.page.wait_for_load_state('domcontentloaded', timeout=15000)
        await self.read_detail()  # Preserve the existing verification pause.
        current = urlparse(self.page.url)
        if current.scheme != 'https' or current.netloc != 'on-line.1kuji.com' or current.path != ORDER_PATH:
            raise ValueError('目前不是訂單內容確認頁，未取消或繼續購買。')
        products = await self.page.locator('input[id$="_hfProductId"]').evaluate_all('(els) => els.map(e => e.value)')
        if products != [config['pid']]:
            raise ValueError('訂單商品與原商品不符或不唯一，未送出取消。')
        dialog = self.page.locator('#cancelDialog')
        if not await dialog.is_visible():
            await self.page.get_by_text('購入キャンセル', exact=True).click(timeout=8000, no_wait_after=True)
        await dialog.wait_for(state='visible', timeout=8000)
        text = await dialog.inner_text()
        if '購入キャンセルしてよろしいですか' not in text or 'くじ箱選択画面に戻ります' not in text:
            raise ValueError('購入取消確認內容不符，未自動同意。')
        # Recheck identity after opening the dialog; never click Next or select tickets.
        if self.page.url != ORIGIN+ORDER_PATH or await self.page.locator('input[id$="_hfProductId"]').evaluate_all('(els) => els.map(e => e.value)') != [config['pid']]:
            raise ValueError('取消確認期間頁面或商品已變更，未送出取消。')
        self.event('確認網站購入取消（僅一次），等待返回同商品選箱列表')
        await dialog.locator('[id$="_lbCancel"]').filter(has_text=re.compile(r'^\s*はい\s*$')).click(timeout=8000, no_wait_after=True)
        await self.wait_returned_list(config)

    def begin_requeue(self):
        if self.requeue_task and not self.requeue_task.done():
            return
        if self.phase not in {'idle','waiting','ready','uncertain'} or not self.page or self.page.is_closed():
            raise ValueError('請先停止監看，或等候正在送出的操作完成。')
        self.note = '已受理離箱並重排，背景處理中；請勿重複操作，可按停止取消。'
        self.event(self.note)
        self.requeue_task = asyncio.create_task(self.run_requeue())

    async def run_requeue(self):
        try:
            async with self.lock:
                self.event('開始背景離箱流程')
                await self.cancel_observer()
                await self.leave_and_requeue(manual=True)
        except asyncio.CancelledError:
            self.phase, self.note = 'uncertain', '已停止離箱流程，網站結果仍須本人確認，不會自動重送。'
            self.persist()
            self.event(self.note)
            raise
        except CloudflarePaused:
            return
        except Exception as error:
            self.phase, self.note = 'uncertain', '背景離箱未完成：'+str(error)[:220]
            self.persist()
            self.event(self.note)

    async def cancel_requeue(self):
        task = self.requeue_task
        if task and not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

    def request_auto_requeue(self, reason):
        """Leave the queued box on the person's own rule (T-029): only while waiting, once per box.

        Shares the follow-up slot with sold-out resume, so stop, shutdown and self-heal treat it alike.
        Never acts on a turn or the order page: leave_and_requeue(manual=False) refuses those.
        """
        if (self.phase != 'waiting' or not self.target or not self.matches_target()
                or self.manager.shutting_down or self.queue_reason == 'SoldOut'):
            return False
        key = (self.config.get('pid'), self.target.get('id'))
        if self.auto_requeue_attempt == key or (self.soldout_task and not self.soldout_task.done()):
            return False
        self.auto_requeue_attempt = key
        self.event(f'自動重排條件成立：{reason}')
        self.soldout_task = asyncio.create_task(self.run_auto_requeue(key, reason))
        return True

    async def run_auto_requeue(self, key, reason):
        async with self.lock:
            if (self.manager.shutting_down or self.phase != 'waiting'
                    or key != (self.config.get('pid'), (self.target or {}).get('id'))):
                self.event('自動重排取消：狀態已改變（可能已輪到或已離箱），未點任何按鈕。')
                return
            if not self.page or self.page.is_closed():
                self.event('自動重排取消：Chrome 分頁已關閉。')
                return
            self.event(f'{reason}，自動離開本箱並返回列表監看')
            try:
                await self.leave_and_requeue()
            except CloudflarePaused:
                return
            except Exception as error:
                self.event('自動重排未完成：'+str(error)[:200])

    async def leave_and_requeue(self, manual=False):
        if self.phase in {'watching','opening','submitting','leaving'} or not self.page or self.page.is_closed():
            raise ValueError('請先停止監看，或等候正在送出的操作完成。')
        current = urlparse(self.page.url)
        if current.scheme != 'https' or current.netloc != 'on-line.1kuji.com' or current.path not in {LIST_PATH,DETAIL_PATH,ORDER_PATH}:
            raise ValueError('請在目前視窗開啟選箱或箱子詳情頁；也可重啟此帳號視窗。')
        pid = self.config.get('pid','') if current.path == ORDER_PATH else parse_qs(current.query).get('pid',[''])[0]
        data = dict(self.config)
        data['url'] = ORIGIN+LIST_PATH+'?'+urlencode({'pid':pid,'pno':1})
        config = validate_config(data)
        # Explicit recovery follows the actual page, not a stale recorded box ID.
        self.event('正在確認目前箱頁與網站退出入口')
        # Decide only from a fully loaded page: right after the turn notice the site reloads.
        signal = await asyncio.wait_for(self.read_loaded_detail(), timeout=30)
        current = urlparse(self.page.url)
        if current.scheme != 'https' or current.netloc != 'on-line.1kuji.com' or current.path not in {LIST_PATH,DETAIL_PATH,ORDER_PATH}:
            raise ValueError('請在目前視窗開啟選箱或箱子詳情頁；也可重啟此帳號視窗。')
        # The old queue exit can remain visible behind the turn modal. Seen live (B, 1.5.50):
        # pressed 12 s after the turn while neither the notice nor the purchase entry was
        # shown yet, so the exit was clicked and the site kept the turn. A known turn on
        # the same box therefore never uses the exit; wait for the turn screen instead.
        known_turn = self.phase == 'ready' and self.matches_target()
        if current.path == DETAIL_PATH and known_turn and not signal.get('ready'):
            signal = await self.wait_turn_screen()
        exit_button = self.page.locator('[id$="_lbExitQueue"]')
        has_exit = await exit_button.count() == 1 and await exit_button.is_visible()
        cancel_purchase = current.path == ORDER_PATH or (current.path == DETAIL_PATH and signal.get('ready'))
        if cancel_purchase and not manual:
            # Entering the order page to cancel is only for the person's explicit request.
            # Automatic recovery (e.g. sold-out resume) must never click the turn notice,
            # the purchase entry or cancel, nor fall back to the exit hidden behind the modal.
            raise ValueError('目前輪到你或在訂單確認頁，自動接續未點任何按鈕；請本人處理。')
        if not has_exit and not cancel_purchase and signal.get('ahead') is not None:
            raise ValueError('網站仍顯示隊伍但退出入口尚未出現，請重新查看或重啟此帳號。')
        await self.cancel_observer()
        self.cancel = asyncio.Event()
        self.phase, self.note = 'leaving', '依目前視窗退出／返回列表，確認成功後重新監看。'
        self.exit_available = self.refresh_available = False
        self.persist()
        try:
            if cancel_purchase:
                await self.cancel_turn_purchase(config)
            elif has_exit:
                self.event('點擊網站退出入口（僅一次）')
                await exit_button.click(timeout=8000, no_wait_after=True)
                dialog = self.page.locator('#customConfirm')
                await dialog.wait_for(state='visible', timeout=8000)
                text = await dialog.inner_text()
                if 'くじ箱選択へ戻りますか' not in text or '順番待ち' not in text:
                    raise ValueError('網站確認視窗內容不符，未自動同意。')
                await dialog.get_by_role('button', name='はい', exact=True).click(timeout=8000, no_wait_after=True)
                await self.wait_returned_list(config)
            elif current.path == DETAIL_PATH:
                await self.page.goto(config['url'],wait_until='domcontentloaded',timeout=15000)
            await self.page.wait_for_load_state('domcontentloaded', timeout=15000)
            await self.wait_temporary_page()
            await self.follow_product_to_list()
            returned = urlparse(self.page.url)
            if returned.netloc != 'on-line.1kuji.com' or returned.path != LIST_PATH or parse_qs(returned.query).get('pid',[''])[0] != config['pid']:
                raise ValueError('網站尚未返回同商品選箱列表，未啟動監看。')
            kuji_site.parse_boxes(await self.page.content())
            text = await self.page.locator('body').inner_text()
            if parse_detail_text(text)['ahead'] is not None:
                raise ValueError('頁面仍顯示個人隊伍，未重新啟動。')
            exit_button = self.page.locator('[id$="_lbExitQueue"]')
            if await exit_button.count() and await exit_button.is_visible():
                raise ValueError('頁面仍有退出排隊按鈕，未重新啟動。')
            self.event('已確認離開本箱並返回選箱列表')
            self.clear_queue_state()
            self.phase, self.note = 'idle', '已確認回到列表，重新建立監看基準。'
            self.persist()
            self.event('已確認離開目前箱／舊隊伍，重新監看')
            await self.start(config)
            self.metrics['requeuedAt'] = now()
            self.persist()
        except Exception as e:
            self.phase, self.note = 'uncertain', f'退出／重排未完成：{str(e)[:220]}；可重新查看或重啟此帳號。'
            self.persist()
            self.event(self.note)
            raise ValueError(self.note) from e
