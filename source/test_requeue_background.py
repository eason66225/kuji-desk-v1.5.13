import asyncio
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock

from manager import Manager, now


class BackgroundRequeueTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.account = Manager(Path(self.folder.name)).accounts['A']
        self.account.phase = 'waiting'
        self.account.page = Mock(is_closed=Mock(return_value=False))

    async def asyncTearDown(self):
        await self.account.cancel_requeue()
        self.folder.cleanup()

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
