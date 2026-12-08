"""Monitoring only pauses when the person presses stop (T-025 follow-up, 1.5.55). Offline; no Chrome."""
import asyncio
import json
from pathlib import Path
from urllib.parse import urlparse
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch

import manager
from manager import CLOUDFLARE_PAUSE_NOTE, DETAIL_PATH, LIST_PATH, ORIGIN, CloudflarePaused, Manager, validate_config

URL = ORIGIN + LIST_PATH + '?pid=sap_0000008694&pno=1'
CONFIG = validate_config({'url':URL, 'count':70, 'minSeconds':2.2, 'maxSeconds':4.5})
CHALLENGE = '正在執行安全驗證 驗證您是人類 Cloudflare'
real_sleep = asyncio.sleep


class AutoResumeTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.runtime = Path(self.folder.name)

    async def asyncTearDown(self):
        self.folder.cleanup()

    def journal(self, ident, **value):
        (self.runtime / f'job-{ident}.json').write_text(json.dumps({'config':CONFIG, **value}), encoding='utf-8')

    def test_restart_remembers_what_each_account_was_doing(self):
        self.journal('A', phase='waiting', target={'id':'X', 'seq':1})
        self.journal('B', phase='watching')
        self.journal('C', phase='idle')
        m = Manager(self.runtime)
        self.assertEqual(m.accounts['A'].resume_mode, 'queue')
        self.assertEqual(m.accounts['B'].resume_mode, 'watch')
        self.assertIsNone(m.accounts['C'].resume_mode)
        self.journal('C', phase='uncertain', resume='watch')   # Saved after a CDP drop, then restarted.
        self.assertEqual(Manager(self.runtime).accounts['C'].resume_mode, 'watch')

    async def test_stop_is_the_only_pause_and_is_remembered(self):
        self.journal('B', phase='watching')
        a = Manager(self.runtime).accounts['B']
        a.phase = 'watching'
        await a.stop()
        self.assertIsNone(a.resume_mode)
        self.assertIsNone(json.loads(a.journal.read_text(encoding='utf-8'))['resume'])
        self.assertIsNone(Manager(self.runtime).accounts['B'].resume_mode)

    def fake_attach(self, a, landed):
        async def open_(data):
            a.page = Mock(is_closed=Mock(return_value=False), url=URL)
            a.resume_mode = None
        async def inspect():
            a.phase = landed
        a.open = AsyncMock(side_effect=open_)
        a.inspect_current = AsyncMock(side_effect=inspect)
        a.start = AsyncMock()
        a.manager.playwright = Mock()

    async def test_watching_account_reattaches_and_watches_again(self):
        self.journal('B', phase='watching')
        a = Manager(self.runtime).accounts['B']
        self.fake_attach(a, 'idle')
        await a.reattach()
        a.open.assert_awaited_once_with(CONFIG)
        a.inspect_current.assert_awaited_once()
        a.start.assert_awaited_once_with(CONFIG)
        self.assertIsNone(a.resume_mode)

    async def test_queued_account_only_reads_the_page(self):
        self.journal('A', phase='waiting', target={'id':'X', 'seq':1})
        a = Manager(self.runtime).accounts['A']
        self.fake_attach(a, 'waiting')
        await a.reattach()
        a.inspect_current.assert_awaited_once()
        a.start.assert_not_awaited()
        # A watching account whose page turns out to be a queue keeps that queue too.
        self.journal('B', phase='watching')
        b = Manager(self.runtime).accounts['B']
        self.fake_attach(b, 'waiting')
        await b.reattach()
        b.start.assert_not_awaited()

    async def test_failure_is_logged_once_and_retried(self):
        self.journal('A', phase='waiting', target={'id':'X', 'seq':1})
        a = Manager(self.runtime).accounts['A']
        a.manager.playwright = Mock()
        a.open = AsyncMock(side_effect=ValueError('專用 Chrome 有多個一番賞分頁'))
        await a.reattach()
        await a.reattach()
        self.assertEqual(sum('自動接回未完成' in e['message'] for e in a.events), 1)
        self.assertEqual(a.resume_mode, 'queue')   # Still wants to carry on.
        self.assertEqual(a.open.await_count, 2)

    async def test_loop_never_launches_a_closed_chrome(self):
        self.journal('A', phase='waiting', target={'id':'X', 'seq':1})
        m = Manager(self.runtime)
        a = m.accounts['A']
        a.reattach = AsyncMock()
        calls = []
        async def once(seconds):   # First sleep is the start-up delay; stop after one pass.
            calls.append(seconds)
            if len(calls) % 2 == 0:
                m.shutting_down = True
        with patch('manager.chrome_listening', return_value=False) as listening, \
                patch('manager.asyncio.sleep', new=once):
            await m.reattach_loop()
        a.reattach.assert_not_awaited()
        m.shutting_down = False
        with patch('manager.chrome_listening', return_value=True), patch('manager.asyncio.sleep', new=once):
            await m.reattach_loop()
        a.reattach.assert_awaited_once()

    async def test_login_only_and_manual_open_do_not_reattach(self):
        self.journal('A', phase='waiting', target={'id':'X', 'seq':1})
        m = Manager(self.runtime, login_only=True)
        a = m.accounts['A']
        a.open = AsyncMock()
        await a.reattach()
        a.open.assert_not_awaited()

    def test_cdp_drop_remembers_watch_or_queue(self):
        m = Manager(self.runtime)
        for ident, phase, expected in (('A', 'waiting', 'queue'), ('B', 'watching', 'watch'), ('C', 'idle', None)):
            a = m.accounts[ident]
            browser = Mock()
            a.browser, a.phase = browser, phase
            a.on_browser_disconnected(browser)
            self.assertEqual(a.resume_mode, expected, ident)


class RestartDuringCloudflareTests(unittest.IsolatedAsyncioTestCase):
    """1.5.71: a restart (version swap) while Cloudflare has paused an account must not drop it."""
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.runtime = Path(self.folder.name)
        self.sleep = patch('manager.asyncio.sleep', new=AsyncMock())
        self.sleep.start()

    async def asyncTearDown(self):
        self.sleep.stop()
        self.folder.cleanup()

    def saved(self, a):
        return json.loads(a.journal.read_text(encoding='utf-8'))

    async def pause(self, a, phase, target=None):
        a.config, a.phase, a.target = dict(CONFIG), phase, target
        a.page = Mock(url=URL, is_closed=Mock(return_value=False), reload=AsyncMock(),
                      inner_text=AsyncMock(return_value=CHALLENGE))
        with self.assertRaises(CloudflarePaused):
            a.check_cloudflare(CHALLENGE)
        if a.cloudflare_task:
            a.cloudflare_task.cancel()

    async def test_pause_while_watching_or_queued_is_remembered_across_restart(self):
        m = Manager(self.runtime)
        await self.pause(m.accounts['B'], 'watching')
        await self.pause(m.accounts['A'], 'waiting', {'id':'X', 'seq':1})
        self.assertEqual(self.saved(m.accounts['B'])['phase'], 'idle')
        self.assertEqual(self.saved(m.accounts['B'])['resume'], 'watch')
        self.assertEqual(self.saved(m.accounts['A'])['resume'], 'queue')
        again = Manager(self.runtime)
        self.assertEqual(again.accounts['B'].resume_mode, 'watch')
        self.assertEqual(again.accounts['A'].resume_mode, 'queue')

    async def test_pause_from_idle_and_after_the_person_acts_is_not_remembered(self):
        m = Manager(self.runtime)
        c = m.accounts['C']
        await self.pause(c, 'idle')
        self.assertIsNone(self.saved(c)['resume'])
        b = m.accounts['B']
        await self.pause(b, 'watching')
        b.cloudflare_paused = False   # The person pressed inspect / start.
        b.persist()
        self.assertIsNone(self.saved(b)['resume'])

    async def test_reattached_watch_that_meets_cloudflare_keeps_waiting_to_resume(self):
        (self.runtime / 'job-B.json').write_text(
            json.dumps({'config':CONFIG, 'phase':'idle', 'resume':'watch'}), encoding='utf-8')
        a = Manager(self.runtime).accounts['B']
        self.assertEqual(a.resume_mode, 'watch')
        a.manager.playwright = Mock()
        async def open_(data):
            a.page = Mock(url=URL, is_closed=Mock(return_value=False), reload=AsyncMock(),
                          inner_text=AsyncMock(return_value=CHALLENGE))
            a.phase, a.resume_mode = 'idle', None
        a.open = AsyncMock(side_effect=open_)
        a.inspect_current = AsyncMock(side_effect=lambda: a.check_cloudflare(CHALLENGE))
        a.start = AsyncMock()
        await a.reattach()
        self.assertTrue(a.cloudflare_paused)
        self.assertIsNotNone(a.cloudflare_task)
        a.cloudflare_task.cancel()
        self.assertIsNone(a.reattach_mode)
        a.start.assert_not_awaited()
        self.assertEqual(self.saved(a)['resume'], 'watch')

    async def test_reattached_queue_that_meets_cloudflare_gets_no_new_reload(self):
        (self.runtime / 'job-A.json').write_text(
            json.dumps({'config':CONFIG, 'phase':'ready', 'target':{'id':'X', 'seq':1}}), encoding='utf-8')
        a = Manager(self.runtime).accounts['A']
        self.assertEqual(a.resume_mode, 'queue')
        a.manager.playwright = Mock()
        async def open_(data):
            a.page = Mock(url=URL, is_closed=Mock(return_value=False), reload=AsyncMock())
            a.resume_mode = None
        a.open = AsyncMock(side_effect=open_)
        a.inspect_current = AsyncMock(side_effect=lambda: a.check_cloudflare(CHALLENGE))
        await a.reattach()
        self.assertTrue(a.cloudflare_paused)
        self.assertIsNone(a.cloudflare_task)   # Uncertain queue: notice only, never an automatic reload.
        a.page.reload.assert_not_awaited()

class CloudflareWaitTests(unittest.IsolatedAsyncioTestCase):
    async def test_waits_past_five_minutes_until_person_finishes_verification(self):
        with tempfile.TemporaryDirectory() as folder:
            a = Manager(Path(folder)).accounts['A']
            a.page = Mock(url=URL, is_closed=Mock(return_value=False), reload=AsyncMock())
            a.config = dict(CONFIG)
            a.start = AsyncMock(side_effect=lambda *_: setattr(a, 'cloudflare_paused', False))
            reads = []
            limit = manager.CLOUDFLARE_RELOAD_CHECKS + 200   # 200 x 5 s is well over the old 5 minutes.
            async def body(_):
                reads.append(1)
                return CHALLENGE if len(reads) <= limit else 'くじ箱選択'
            a.page.inner_text = AsyncMock(side_effect=body)
            async def fast(_):
                await real_sleep(0)
            with patch('manager.asyncio.sleep', new=fast):
                a.phase = 'watching'
                with self.assertRaises(CloudflarePaused):
                    a.check_cloudflare(CHALLENGE)
                await a.cloudflare_task
            self.assertGreater(len(reads), limit)
            a.start.assert_awaited_once()
            self.assertIn('Cloudflare 驗證已通過，已接續原本工作', [e['message'] for e in a.events])


LIST = """<ul class="selectbox__box-list">
<li class="selectbox__box-list-item"><span class="selectbox__text--product-amount">残0枚</span><a class="BOX-01343 191B9185107FAACC"></a></li>
<li class="selectbox__box-list-item"><span class="selectbox__text--product-amount">残70枚</span><a class="BOX-01344 28DF992676A83025"></a></li>
<li class="selectbox__box-list-item"><span class="selectbox__text--product-amount">残30枚</span><a class="BOX-01345 1234567890ABCDEF"></a></li></ul>"""
BOX_PAGE = ORIGIN + DETAIL_PATH + '?shop=0&pid=sap_0000008694&lbdid=28DF992676A83025&pno=1'


class Page:
    def __init__(self, url, queued=False):
        self.url, self.queued, self.visited = url, queued, []
    def is_closed(self):
        return False
    async def content(self):
        return LIST if urlparse(self.url).path == LIST_PATH else '<p>box page</p>'
    async def goto(self, url, **_):
        self.visited.append(url)
        self.url = url
    async def evaluate(self, _):
        return {'text':'', 'ready':False, 'number':None, 'exitVisible':self.queued, 'url':self.url}


class SingleStartTests(unittest.IsolatedAsyncioTestCase):
    """2026-12-05: six observers saw one returned list, six hunts raced on BOX-01344 and none queued."""
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.a = Manager(Path(self.folder.name)).accounts['A']
        self.a.config = dict(CONFIG)

    async def asyncTearDown(self):
        self.folder.cleanup()

    async def test_stale_observer_does_not_start_a_second_hunt(self):
        a = self.a
        a.phase, a.page, a.start = 'waiting', Page(URL), AsyncMock()
        a.task = asyncio.create_task(real_sleep(10))   # Someone else's live observer.
        self.assertTrue(await a.reconcile_queue_page({'url':URL}))
        a.start.assert_not_awaited()
        self.assertEqual(a.phase, 'waiting')
        a.task.cancel()
        a.task = None                                   # The owning path (inspect) still restarts once.
        self.assertTrue(await a.reconcile_queue_page({'url':URL}))
        a.start.assert_awaited_once()

    async def test_second_start_while_first_is_running_is_refused(self):
        a, gate = self.a, asyncio.Event()
        async def slow(_):
            await gate.wait()
        a._start = AsyncMock(side_effect=slow)
        first = asyncio.create_task(a.start(CONFIG))
        await real_sleep(0)
        with self.assertRaises(ValueError):
            await a.start(CONFIG)
        gate.set()
        await first
        a._start.assert_awaited_once()
        self.assertFalse(a.starting)

    async def test_start_on_unqueued_box_page_returns_to_list_and_keeps_that_box(self):
        a = self.a
        a.phase, a.page, a.hunt = 'idle', Page(BOX_PAGE), AsyncMock()
        await a.start(CONFIG)
        self.assertEqual(a.page.visited, [CONFIG['url']])
        self.assertEqual(a.phase, 'watching')
        self.assertEqual(a.baseline, 1343)              # BOX-01344 is still full, so it can be queued.
        self.assertIn('目前箱頁未在隊伍中，已返回選箱列表再開始監看', [e['message'] for e in a.events])

    async def test_start_on_box_page_never_leaves_a_queue(self):
        a = self.a
        a.phase, a.page, a.hunt = 'idle', Page(BOX_PAGE, queued=True), AsyncMock()
        with self.assertRaises(ValueError):
            await a.start(CONFIG)
        self.assertEqual(a.page.visited, [])
        self.assertEqual(a.phase, 'idle')
        self.assertFalse(a.starting)


if __name__ == '__main__':
    unittest.main()
