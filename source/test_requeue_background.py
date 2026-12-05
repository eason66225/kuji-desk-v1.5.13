import asyncio
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch

from playwright.async_api import Error as PlaywrightError, TimeoutError as PlaywrightTimeoutError

from manager import Manager, now, ORIGIN, LIST_PATH, DETAIL_PATH, ORDER_PATH, validate_config


class BackgroundRequeueTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.account = Manager(Path(self.folder.name)).accounts['A']
        self.account.phase = 'waiting'
        self.account.page = Mock(is_closed=Mock(return_value=False))

    async def asyncTearDown(self):
        await self.account.cancel_requeue()
        await self.account.cancel_observer()
        self.folder.cleanup()

    async def test_queue_observer_does_not_keep_submission_lock(self):
        account = self.account
        account.config = {'pid':'sample'}
        account.target = {'id':'0123456789ABCDEF'}
        button = Mock(wait_for=AsyncMock(), count=AsyncMock(return_value=1),
                      is_visible=AsyncMock(return_value=True), click=AsyncMock(),
                      get_attribute=AsyncMock(side_effect=lambda name:{'id':'test_lbAddQueue',
                          'data-product-id':'sample','data-display-id':account.target['id']}[name]))
        account.page.goto = AsyncMock()
        account.page.locator = Mock(return_value=button)
        account.wait_temporary_page = AsyncMock()
        account.sync_cookies = AsyncMock()
        observer_started = asyncio.Event()
        async def observe():
            account.phase = 'waiting'
            observer_started.set()
            await asyncio.Event().wait()
        account.observe_queue = observe
        with patch('manager.asyncio.sleep', new_callable=AsyncMock):
            async with account.lock:
                await asyncio.wait_for(account.enter_queue(), timeout=1)
        await asyncio.wait_for(observer_started.wait(), timeout=1)
        self.assertFalse(account.lock.locked())
        self.assertFalse(account.task.done())
        button.click.assert_awaited_once()
        account.leave_and_requeue = AsyncMock()
        account.begin_requeue()
        await asyncio.wait_for(account.requeue_task, timeout=1)
        account.leave_and_requeue.assert_awaited_once()

    async def test_status_poll_does_not_heal_during_automatic_recovery(self):
        account = self.account
        account.phase = 'uncertain'
        account.page.url = 'https://on-line.1kuji.com/Form/Product/SelectBox.aspx?pid=sample'
        account.soldout_task = asyncio.create_task(asyncio.Event().wait())
        account._auto_heal_uncertain = AsyncMock()
        try:
            account.state()
            await asyncio.sleep(0)
            account._auto_heal_uncertain.assert_not_awaited()
        finally:
            account.soldout_task.cancel()
            await asyncio.gather(account.soldout_task, return_exceptions=True)

    async def test_duplicate_request_while_waiting_for_lock_is_not_queued_twice(self):
        account = self.account
        account.leave_and_requeue = AsyncMock()
        async with account.lock:
            account.begin_requeue()
            original = account.requeue_task
            account.begin_requeue()
            self.assertIs(account.requeue_task, original)
            await asyncio.sleep(0)
            account.leave_and_requeue.assert_not_awaited()
        await original
        account.leave_and_requeue.assert_awaited_once()

    async def test_stop_cancels_pending_request_without_exit_submission(self):
        account = self.account
        account.leave_and_requeue = AsyncMock()
        async with account.lock:
            account.begin_requeue()
            await asyncio.sleep(0)
            await account.cancel_requeue()
        account.leave_and_requeue.assert_not_awaited()
        self.assertEqual(account.phase, 'uncertain')

    async def test_returned_list_does_not_inherit_cached_personal_rank(self):
        account = self.account
        account.page.url = 'https://on-line.1kuji.com/Form/Product/SelectBox.aspx?pid=sample'
        account.page.evaluate = AsyncMock(return_value={'url':account.page.url, 'text':'くじ箱選択'})
        account.target = {'id':'0123456789ABCDEF'}
        account.config = {'pid':'sample'}
        account.queue_ahead = 9
        account.metrics['queueApiAt'] = now()
        signal = await account.read_detail()
        self.assertIsNone(signal['ahead'])

    def prepare_purchase_cancel(self, stage='order'):
        account = self.account
        account.config = validate_config({'url':ORIGIN+LIST_PATH+'?pid=sample',
            'count':70, 'minSeconds':2.2, 'maxSeconds':4.5})
        detail = ORIGIN+DETAIL_PATH+'?pid=sample&lbdid=0123456789ABCDEF'
        account.phase = 'ready'
        page = account.page
        page.url = ORIGIN+ORDER_PATH if stage == 'order' else detail
        exit_button = Mock(count=AsyncMock(return_value=0), is_visible=AsyncMock(return_value=False))
        products = Mock(evaluate_all=AsyncMock(return_value=['sample']))
        acknowledge = Mock(click=AsyncMock())
        alert = Mock(is_visible=AsyncMock(return_value=stage == 'alert'),
            inner_text=AsyncMock(return_value='あなたの番です 順番が来ましたのでくじ箱画面に進みます。'),
            locator=Mock(return_value=acknowledge), wait_for=AsyncMock())
        async def enter(**kwargs):
            page.url = ORIGIN+ORDER_PATH
        purchase = Mock(count=AsyncMock(return_value=1), is_visible=AsyncMock(return_value=True),
            click=AsyncMock(side_effect=enter), wait_for=AsyncMock())
        async def cancel(**kwargs):
            page.url = ORIGIN+LIST_PATH+'?pid=sample'
        yes = Mock(click=AsyncMock(side_effect=cancel))
        yes.filter = Mock(return_value=yes)
        dialog = Mock(is_visible=AsyncMock(return_value=False), wait_for=AsyncMock(),
            inner_text=AsyncMock(return_value='購入キャンセルしてよろしいですか？ くじ箱選択画面に戻ります'),
            locator=Mock(return_value=yes))
        opener = Mock(click=AsyncMock())
        body = Mock(inner_text=AsyncMock(return_value='くじ箱選択'))
        selectors = {'[id$="_lbExitQueue"]':exit_button, '#customAlert':alert,
            '[id$="_lbMoveToCartFlow"]':purchase, 'input[id$="_hfProductId"]':products,
            '#cancelDialog':dialog, 'body':body}
        page.locator = Mock(side_effect=lambda selector:selectors[selector])
        page.get_by_text = Mock(return_value=opener)
        async def wait_url(predicate, **kwargs):
            if not predicate(page.url):
                raise TimeoutError('Not returned to expected page')
        page.wait_for_url = AsyncMock(side_effect=wait_url)
        page.wait_for_load_state = AsyncMock()
        page.content = AsyncMock(return_value='box list fixture')
        page.goto = AsyncMock()
        async def read():
            return {'url':page.url, 'ready':stage != 'order', 'ahead':None}
        account.read_detail = AsyncMock(side_effect=read)
        account.wait_temporary_page = AsyncMock()
        account.follow_product_to_list = AsyncMock()
        account.start = AsyncMock()
        return products, dialog, yes, purchase, acknowledge

    async def test_turn_exit_from_all_three_screens_returns_to_monitoring(self):
        for stage in ('alert', 'detail', 'order'):
            with self.subTest(stage=stage):
                products, dialog, yes, purchase, acknowledge = self.prepare_purchase_cancel(stage)
                with patch('kuji_site.parse_boxes', return_value=[{'id':'box'}]):
                    await self.account.leave_and_requeue(manual=True)
                yes.click.assert_awaited_once()
                self.account.start.assert_awaited_once()
                self.account.page.goto.assert_not_awaited()
                self.assertEqual(purchase.click.await_count, int(stage != 'order'))
                self.assertEqual(acknowledge.click.await_count, int(stage == 'alert'))
                self.account.page.get_by_text.assert_called_once_with('購入キャンセル', exact=True)
                dialog.locator.assert_called_once_with('[id$="_lbCancel"]')

    async def test_purchase_cancel_rejects_other_or_multiple_products(self):
        for products_on_page in (['other'], ['sample', 'other'], []):
            with self.subTest(products=products_on_page):
                products, dialog, yes, *_ = self.prepare_purchase_cancel()
                products.evaluate_all.return_value = products_on_page
                with self.assertRaises(ValueError):
                    await self.account.leave_and_requeue(manual=True)
                yes.click.assert_not_awaited()
                self.account.page.get_by_text.assert_not_called()
                self.account.start.assert_not_awaited()

    async def test_purchase_cancel_rejects_unknown_confirmation(self):
        _, dialog, yes, *_ = self.prepare_purchase_cancel()
        dialog.inner_text.return_value = 'Unknown confirmation'
        with self.assertRaises(ValueError):
            await self.account.leave_and_requeue(manual=True)
        yes.click.assert_not_awaited()
        self.account.start.assert_not_awaited()

    async def test_purchase_cancel_does_not_repeat_or_monitor_after_timeout(self):
        _, _, yes, *_ = self.prepare_purchase_cancel()
        yes.click.side_effect = TimeoutError('Outcome unknown')
        with self.assertRaises(ValueError):
            await self.account.leave_and_requeue(manual=True)
        yes.click.assert_awaited_once()
        self.account.start.assert_not_awaited()
        self.account.page.goto.assert_not_awaited()

    async def test_purchase_cancel_rejects_later_checkout_page(self):
        self.prepare_purchase_cancel()
        self.account.page.url = ORIGIN+'/Form/Order/Payment.aspx'
        with self.assertRaises(ValueError):
            await self.account.leave_and_requeue(manual=True)
        self.account.page.get_by_text.assert_not_called()
        self.account.start.assert_not_awaited()

    async def test_purchase_cancel_rechecks_product_before_submission(self):
        products, _, yes, *_ = self.prepare_purchase_cancel()
        products.evaluate_all.side_effect = [['sample'], ['other']]
        with self.assertRaises(ValueError):
            await self.account.leave_and_requeue(manual=True)
        yes.click.assert_not_awaited()
        self.account.start.assert_not_awaited()

    async def test_turn_modal_takes_priority_over_obscured_queue_exit(self):
        _, _, yes, purchase, acknowledge = self.prepare_purchase_cancel('alert')
        exit_button = self.account.page.locator('[id$="_lbExitQueue"]')
        exit_button.count.side_effect = [1, 0]  # The returned list no longer has an exit.
        exit_button.is_visible.return_value = True
        exit_button.click = AsyncMock(side_effect=AssertionError('Obscured exit must not be clicked'))
        with patch('kuji_site.parse_boxes', return_value=[{'id':'box'}]):
            await self.account.leave_and_requeue(manual=True)
        exit_button.click.assert_not_awaited()
        acknowledge.click.assert_awaited_once()
        purchase.wait_for.assert_awaited_once_with(state='visible', timeout=8000)
        yes.click.assert_awaited_once()
        self.account.start.assert_awaited_once()

    def prepare_known_turn_with_exit(self, ready_after):
        """Live case (B, 1.5.50): the turn was recorded, but when the person pressed leave
        neither the notice nor the purchase entry was shown while the old exit was."""
        _, _, yes, purchase, acknowledge = self.prepare_purchase_cancel('detail')
        self.account.target = {'id':'0123456789ABCDEF'}
        exit_button = self.account.page.locator('[id$="_lbExitQueue"]')
        exit_button.count.side_effect = [1, 0]  # The returned list no longer has an exit.
        exit_button.is_visible.return_value = True
        exit_button.click = AsyncMock(side_effect=AssertionError('Exit must not be clicked on a turn'))
        page = self.account.page
        reads = []
        async def read():
            reads.append(1)
            ready = ready_after is not None and len(reads) > ready_after
            return {'url':page.url, 'ready':ready, 'ahead':None}
        self.account.read_detail.side_effect = read
        return exit_button, yes, purchase, acknowledge

    async def test_known_turn_waits_for_turn_screen_instead_of_exit(self):
        exit_button, yes, purchase, acknowledge = self.prepare_known_turn_with_exit(ready_after=3)
        with patch('manager.asyncio.sleep', new=AsyncMock()), patch('kuji_site.parse_boxes', return_value=[{'id':'box'}]):
            await self.account.leave_and_requeue(manual=True)
        exit_button.click.assert_not_awaited()
        purchase.click.assert_awaited_once()
        yes.click.assert_awaited_once()
        self.account.start.assert_awaited_once()

    async def test_known_turn_never_falls_back_to_exit_when_turn_screen_missing(self):
        exit_button, yes, purchase, acknowledge = self.prepare_known_turn_with_exit(ready_after=None)
        with patch('manager.asyncio.sleep', new=AsyncMock()), self.assertRaisesRegex(ValueError, '輪到提示'):
            await self.account.leave_and_requeue(manual=True)
        for button in (exit_button, yes, purchase, acknowledge):
            button.click.assert_not_awaited()
        self.assertNotEqual(self.account.phase, 'leaving')

    async def test_automatic_recovery_never_enters_purchase_flow(self):
        for stage in ('alert', 'detail', 'order'):
            with self.subTest(stage=stage):
                products, dialog, yes, purchase, acknowledge = self.prepare_purchase_cancel(stage)
                with self.assertRaises(ValueError):
                    await self.account.leave_and_requeue()
                for button in (yes, purchase, acknowledge):
                    button.click.assert_not_awaited()
                self.account.page.get_by_text.assert_not_called()
                self.account.start.assert_not_awaited()

    async def test_turn_notice_may_adjust_url_of_same_box_only(self):
        detail = ORIGIN+DETAIL_PATH+'?pid=sample&lbdid=0123456789ABCDEF'
        for changed, allowed in ((detail+'&shop=0', True), (detail.replace('0123', '9999'), False)):
            with self.subTest(allowed=allowed):
                _, _, yes, purchase, acknowledge = self.prepare_purchase_cancel('alert')
                async def ok(**kwargs):
                    self.account.page.url = changed
                acknowledge.click.side_effect = ok
                with patch('kuji_site.parse_boxes', return_value=[{'id':'box'}]):
                    if allowed:
                        await self.account.leave_and_requeue(manual=True)
                    else:
                        with self.assertRaises(ValueError):
                            await self.account.leave_and_requeue(manual=True)
                self.assertEqual(purchase.click.await_count, int(allowed))
                self.assertEqual(yes.click.await_count, int(allowed))
                self.assertEqual(self.account.start.await_count, int(allowed))

    async def test_slow_return_waits_for_url_only_and_never_cancels_twice(self):
        for landing, returns in ((LIST_PATH+'?pid=sample', True),
                                 (DETAIL_PATH+'?pid=sample&lbdid=0123456789ABCDEF', False)):
            with self.subTest(landing=landing):
                _, _, yes, *_ = self.prepare_purchase_cancel()
                yes.click.side_effect = None
                page = self.account.page
                async def slow(predicate, **kwargs):
                    if kwargs.get('timeout') == 45000:
                        self.assertEqual(kwargs.get('wait_until'), 'commit')
                        page.url = ORIGIN+landing
                        raise PlaywrightTimeoutError('slow site')
                page.wait_for_url.side_effect = slow
                with patch('kuji_site.parse_boxes', return_value=[{'id':'box'}]):
                    if returns:
                        await self.account.leave_and_requeue(manual=True)
                    else:
                        with self.assertRaisesRegex(ValueError, '回到原箱頁'):
                            await self.account.leave_and_requeue(manual=True)
                yes.click.assert_awaited_once()
                self.assertEqual(self.account.start.await_count, int(returns))

    async def test_leave_waits_while_page_reloads_then_decides_once(self):
        products, dialog, yes, purchase, acknowledge = self.prepare_purchase_cancel('alert')
        real = self.account.read_detail.side_effect
        calls = []
        async def read():
            calls.append(1)
            if len(calls) < 3:
                raise PlaywrightError('頁面仍在載入')
            return await real()
        self.account.read_detail.side_effect = read
        with patch('manager.asyncio.sleep', new=AsyncMock()), patch('kuji_site.parse_boxes', return_value=[{'id':'box'}]):
            await self.account.leave_and_requeue(manual=True)
        self.assertGreaterEqual(len(calls), 3)
        yes.click.assert_awaited_once()
        self.account.start.assert_awaited_once()

    async def test_leave_never_clicks_while_page_keeps_loading(self):
        products, dialog, yes, purchase, acknowledge = self.prepare_purchase_cancel('alert')
        self.account.read_detail.side_effect = PlaywrightError('頁面仍在載入')
        with patch('manager.asyncio.sleep', new=AsyncMock()), self.assertRaisesRegex(ValueError, '載入'):
            await self.account.leave_and_requeue(manual=True)
        for button in (yes, purchase, acknowledge):
            button.click.assert_not_awaited()
        self.assertNotEqual(self.account.phase, 'leaving')

    def test_url_change_description_has_no_query_values(self):
        text = self.account.describe_url_change(ORIGIN+DETAIL_PATH+'?pid=secretpid&lbdid=AAA',
                                                ORIGIN+DETAIL_PATH+'?pid=secretpid&lbdid=BBB&shop=0')
        self.assertNotIn('secretpid', text)
        self.assertIn('lbdid 不同', text)
        self.assertIn('pid 同', text)

    async def test_focus_restores_only_minimized_window_and_detaches(self):
        account = self.account
        for state in ('minimized', 'maximized', 'normal'):
            with self.subTest(state=state):
                session = Mock(send=AsyncMock(return_value={'windowId':42, 'bounds':{'windowState':state}}),
                    detach=AsyncMock())
                account.context = Mock(new_cdp_session=AsyncMock(return_value=session))
                account.page.bring_to_front = AsyncMock()
                await account.focus_window()
                self.assertEqual(session.send.await_count, 2 if state == 'minimized' else 1)
                if state == 'minimized':
                    session.send.assert_any_await('Browser.setWindowBounds',
                        {'windowId':42, 'bounds':{'windowState':'normal'}})
                session.detach.assert_awaited_once()
                account.page.bring_to_front.assert_awaited_once()

    async def test_focus_api_does_not_wait_for_account_lock(self):
        from aiohttp.test_utils import TestClient, TestServer
        from manager import create_app
        account = self.account
        account.focus_window = AsyncMock()
        account.state = Mock(return_value={})
        async with TestClient(TestServer(create_app(account.manager))) as client:
            async with account.lock:
                response = await asyncio.wait_for(client.post('/api/action',
                    json={'id':'A','action':'focus'},
                    headers={'Host':'127.0.0.1:18766','Authorization':'Bearer '+account.manager.token}), timeout=1)
                self.assertEqual(response.status, 200)
                account.focus_window.assert_awaited_once()
