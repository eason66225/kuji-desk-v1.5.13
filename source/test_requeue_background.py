import asyncio
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch

from manager import Manager, now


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
