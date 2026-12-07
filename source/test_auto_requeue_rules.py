"""T-029: the person's own auto-requeue rules (watched prizes gone, queue too long, stock interval)."""
import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock

import kuji_site
from kuji_site import ORIGIN, DETAIL_PATH, parse_prize_labels, prize_key, validate_config, validate_requeue_rules
from manager import Manager

BOX = '94C35B3D5257C400'
PID = 'sap_0000008694'
DETAIL = f'{ORIGIN}{DETAIL_PATH}?pid={PID}&lbdid={BOX}'
CONFIG = {'url':f'{ORIGIN}/Form/Product/SelectBox.aspx?pid={PID}', 'count':70, 'minSeconds':2.2, 'maxSeconds':4.5}


class RuleValidationTests(unittest.TestCase):
    def test_prize_names_are_normalised(self):
        self.assertEqual(parse_prize_labels('A, b、Ｃ賞 / ラストワン 1'), ['A賞', 'B賞', 'C賞', 'ラストワン賞', '1賞'])
        self.assertEqual(parse_prize_labels(['A賞', 'a']), ['A賞'])
        self.assertEqual(parse_prize_labels(''), [])
        self.assertEqual(parse_prize_labels(None), [])
        for bad in ('A-1', '賞', 'フィギュア', 'A賞賞'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                parse_prize_labels(bad)

    def test_site_labels_map_to_award_names(self):
        self.assertEqual(prize_key('A賞'), 'A賞')
        self.assertEqual(prize_key('Ａ賞 フィギュア'), 'A賞')
        self.assertEqual(prize_key('ラストワン賞'), 'ラストワン賞')
        self.assertIsNone(prize_key('ダブルチャンス'))
        self.assertIsNone(prize_key(None))

    def test_queue_limit_and_interval_bounds(self):
        self.assertEqual(validate_requeue_rules({}), {'requeuePrizes':[], 'requeueAhead':None, 'inventorySeconds':180})
        rules = validate_requeue_rules({'requeuePrizes':'A', 'requeueAhead':'30', 'inventorySeconds':'60'})
        self.assertEqual(rules, {'requeuePrizes':['A賞'], 'requeueAhead':30, 'inventorySeconds':60})
        self.assertIsNone(validate_requeue_rules({'requeueAhead':' '})['requeueAhead'])
        self.assertEqual(validate_requeue_rules({'requeueAhead':0})['requeueAhead'], 0)
        for bad in ({'requeueAhead':-1}, {'requeueAhead':'1.5'}, {'requeueAhead':True}, {'requeueAhead':100000},
                    {'inventorySeconds':29}, {'inventorySeconds':1801}, {'inventorySeconds':''}, {'inventorySeconds':'abc'}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                validate_requeue_rules(bad)

    def test_config_keeps_rules_and_old_configs_get_defaults(self):
        cfg = validate_config(CONFIG)
        self.assertEqual((cfg['requeuePrizes'], cfg['requeueAhead'], cfg['inventorySeconds']), ([], None, 180))
        again = validate_config({**CONFIG, 'requeuePrizes':['A賞'], 'requeueAhead':5, 'inventorySeconds':45})
        self.assertEqual(validate_config(again), again)   # leave_and_requeue re-validates the saved config.


class AutoRequeueTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        a = self.account = Manager(Path(self.folder.name)).accounts['A']
        a.config = validate_config({**CONFIG, 'requeuePrizes':'A,B', 'requeueAhead':20})
        a.target = {'id':BOX}
        a.phase = 'waiting'
        a.page = Mock(url=DETAIL, is_closed=Mock(return_value=False))
        a.leave_and_requeue = AsyncMock()

    async def asyncTearDown(self):
        task = self.account.soldout_task
        if task and not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)
        self.folder.cleanup()

    def stock(self, a=1, b=2):
        self.account.inventory = {'source':'api', 'remaining':10,
                                  'prizes':[{'label':'A賞', 'remaining':a, 'total':1},
                                            {'label':'B賞', 'remaining':b, 'total':2},
                                            {'label':'C賞', 'remaining':0, 'total':3}]}

    async def test_watched_prize_at_zero_leaves_once(self):
        a = self.account
        self.stock(a=1)
        self.assertEqual(a.watched_prizes_gone(), [])   # C賞 is 0 but not watched.
        self.stock(a=0, b=0)
        self.assertEqual(a.watched_prizes_gone(), ['A賞', 'B賞'])
        self.assertTrue(a.request_auto_requeue('A賞 已抽完'))
        self.assertFalse(a.request_auto_requeue('A賞 已抽完'))   # Same box: never twice.
        await a.soldout_task
        a.leave_and_requeue.assert_awaited_once_with()           # manual=False: never cancels a turn.

    async def test_unlisted_prize_never_counts(self):
        a = self.account
        a.inventory = {'prizes':[{'label':'C賞', 'remaining':0, 'total':3}]}
        self.assertEqual(a.watched_prizes_gone(), [])

    async def test_only_while_waiting_on_the_watched_box(self):
        a = self.account
        for phase in ('ready', 'submitting', 'leaving', 'watching', 'uncertain', 'idle'):
            with self.subTest(phase=phase):
                a.phase = phase
                self.assertFalse(a.request_auto_requeue('x'))
        a.phase = 'waiting'
        a.page.url = DETAIL.replace(BOX, '0123456789ABCDEF')
        self.assertFalse(a.request_auto_requeue('x'))
        a.page.url = DETAIL
        a.queue_reason = 'SoldOut'     # Sold-out resume already handles this box.
        self.assertFalse(a.request_auto_requeue('x'))
        a.leave_and_requeue.assert_not_awaited()

    async def test_turn_arriving_before_the_task_runs_cancels_it(self):
        a = self.account
        async with a.lock:
            self.assertTrue(a.request_auto_requeue('x'))
            a.phase = 'ready'
        await a.soldout_task
        a.leave_and_requeue.assert_not_awaited()

    async def test_new_box_may_trigger_again(self):
        a = self.account
        self.assertTrue(a.request_auto_requeue('x'))
        await a.soldout_task
        a.clear_queue_state()
        a.target = {'id':BOX}
        self.assertTrue(a.request_auto_requeue('x'))
        await a.soldout_task
        self.assertEqual(a.leave_and_requeue.await_count, 2)

    async def queue_reply(self, ahead):
        a = self.account
        text = json.dumps({'d':json.dumps({'your_waiting_no':ahead})})
        a.page.evaluate = AsyncMock(return_value={'status':200, 'headers':{}, 'text':text,
                                                  'url':ORIGIN+DETAIL_PATH+'/GetLotteryBoxWaitCount'})
        return await a.api_wait_count()

    async def test_queue_longer_than_limit_leaves(self):
        a = self.account
        self.assertEqual(await self.queue_reply(20), {'ahead':20})
        self.assertIsNone(a.soldout_task)                         # 20 is not more than 20.
        self.assertEqual(await self.queue_reply(21), {'ahead':21})
        await a.soldout_task
        a.leave_and_requeue.assert_awaited_once_with()

    async def test_no_queue_limit_means_no_leave(self):
        a = self.account
        a.config['requeueAhead'] = None
        await self.queue_reply(500)
        self.assertIsNone(a.soldout_task)

    async def test_inventory_interval_follows_setting(self):
        a = self.account
        self.assertEqual(a.inventory_interval(), 180)
        a.config['inventorySeconds'] = 45
        self.assertEqual(a.inventory_interval(), 45)
        a.config = {}
        self.assertEqual(a.inventory_interval(), kuji_site.INVENTORY_SECONDS)


if __name__ == '__main__':
    unittest.main()
