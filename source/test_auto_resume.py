"""Monitoring only pauses when the person presses stop (T-025 follow-up, 1.5.55). Offline; no Chrome."""
import asyncio
import json
from pathlib import Path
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


if __name__ == '__main__':
    unittest.main()
