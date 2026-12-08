"""1.5.73: while waiting in a queue, every 30 s query the stock and then 重新查看 once. Offline; no Chrome."""
import asyncio
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import AsyncMock, Mock, patch

import manager
from manager import DETAIL_PATH, LIST_PATH, ORIGIN, CloudflarePaused, Manager

DETAIL = ORIGIN + DETAIL_PATH + '?pid=sample&lbdid=X'


class PeriodicRecheckTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.m = Manager(Path(self.folder.name))
        self.a = self.m.accounts['A']
        self.a.page = Mock(url=DETAIL, is_closed=Mock(return_value=False))
        self.a.phase = 'waiting'
        self.calls = []
        self.a.query_inventory_api = AsyncMock(side_effect=lambda: self.calls.append('stock'))
        self.a.inspect_current = AsyncMock(side_effect=lambda: self.calls.append('inspect'))

    async def asyncTearDown(self):
        self.folder.cleanup()

    async def test_waiting_on_the_box_page_queries_stock_then_inspects(self):
        await self.a.periodic_recheck()
        self.assertEqual(self.calls, ['stock', 'inspect'])

    async def test_turn_list_page_cloudflare_and_follow_ups_are_left_alone(self):
        cases = {
            'turn': lambda a: setattr(a, 'phase', 'ready'),
            'watching': lambda a: setattr(a, 'phase', 'watching'),
            'list page': lambda a: setattr(a.page, 'url', ORIGIN + LIST_PATH + '?pid=sample'),
            'order page': lambda a: setattr(a.page, 'url', ORIGIN + '/Form/Order/OrderPayment.aspx'),
            'cloudflare': lambda a: setattr(a, 'cloudflare_paused', True),
            'sold-out follow-up': lambda a: setattr(a, 'soldout_task', Mock(done=Mock(return_value=False))),
            'requeue': lambda a: setattr(a, 'requeue_task', Mock(done=Mock(return_value=False))),
        }
        for name, change in cases.items():
            self.folder.cleanup()
            await self.asyncSetUp()   # A fresh account for each case.
            change(self.a)
            await self.a.periodic_recheck()
            self.assertEqual(self.calls, [], name)

    async def test_stock_query_that_reaches_the_turn_or_starts_sold_out_skips_inspect(self):
        def turn():
            self.calls.append('stock')
            self.a.phase = 'ready'
        self.a.query_inventory_api = AsyncMock(side_effect=turn)
        await self.a.periodic_recheck()
        self.assertEqual(self.calls, ['stock'])

    async def test_cloudflare_during_stock_query_stops_quietly(self):
        self.a.query_inventory_api = AsyncMock(side_effect=CloudflarePaused('x'))
        await self.a.periodic_recheck()
        self.a.inspect_current.assert_not_awaited()

    async def test_failed_inspect_never_leaves_the_queue_unwatched(self):
        self.a.inspect_current = AsyncMock(side_effect=ValueError('頁面仍在載入'))
        self.a.observe_queue = AsyncMock()
        self.a.task = None
        await self.a.periodic_recheck()
        await self.a.periodic_recheck()
        self.assertIsNotNone(self.a.task)
        await self.a.task
        self.a.observe_queue.assert_awaited()
        self.assertEqual(sum('定時重新查看未完成' in e['message'] for e in self.a.events), 1)

    async def test_loop_runs_every_30_seconds_for_each_account(self):
        waits = []
        async def once(seconds):
            waits.append(seconds)
            if len(waits) > 1:
                self.m.shutting_down = True
        for a in self.m.accounts.values():
            a.periodic_recheck = AsyncMock()
        with patch('manager.asyncio.sleep', new=once):
            await self.m.recheck_loop()
        self.assertEqual(waits[0], manager.RECHECK_SECONDS)
        self.assertEqual(manager.RECHECK_SECONDS, 30)
        for a in self.m.accounts.values():
            a.periodic_recheck.assert_awaited_once()


class SharedStockTimerTests(unittest.IsolatedAsyncioTestCase):
    async def test_restarted_observer_does_not_query_stock_again_at_once(self):
        with tempfile.TemporaryDirectory() as folder:
            a = Manager(Path(folder)).accounts['A']
            a.phase = 'waiting'
            a.config = {'inventorySeconds': 60}
            a.api_wait_count = AsyncMock()
            a.query_inventory_api = AsyncMock()
            a.inventory_api_at = time.monotonic()   # The 30 s recheck just queried.
            task = asyncio.create_task(a._api_poll_loop())
            await asyncio.sleep(0.05)
            a.cancel.set()
            await task
            a.api_wait_count.assert_awaited()
            a.query_inventory_api.assert_not_awaited()
            a.cancel.clear()
            a.inventory_api_at = 0.0                 # Never queried: query at once, as before.
            task = asyncio.create_task(a._api_poll_loop())
            await asyncio.sleep(0.05)
            a.cancel.set()
            await task
            a.query_inventory_api.assert_awaited_once()


if __name__ == '__main__':
    unittest.main()
