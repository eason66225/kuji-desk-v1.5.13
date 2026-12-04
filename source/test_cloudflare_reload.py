import asyncio
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch

import manager
from manager import Manager, CloudflarePaused, CLOUDFLARE_RELOAD_NOTE, ORIGIN, LIST_PATH, DETAIL_PATH
from notifications import CLOUDFLARE_NOTICE
try:
    import tkinter  # noqa: F401
except ModuleNotFoundError:  # shortcut: headless Linux CI has no Tk; UI tests only call plain methods.
    import sys
    stub = Mock()
    sys.modules.update({'tkinter':stub, 'tkinter.messagebox':stub.messagebox,
                        'tkinter.simpledialog':stub.simpledialog, 'tkinter.ttk':stub.ttk})
import native_ui

CHALLENGE = '正在執行安全驗證 驗證您是人類 Cloudflare'
real_sleep = asyncio.sleep


class CloudflareReloadTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.a = Manager(Path(self.folder.name)).accounts['A']
        self.a.page = Mock(url=ORIGIN+LIST_PATH+'?pid=sample', is_closed=Mock(return_value=False),
                           reload=AsyncMock(), inner_text=AsyncMock(return_value='くじ箱選択'))
        self.a.config = {'url':ORIGIN+LIST_PATH+'?pid=sample', 'pid':'sample'}
        self.a.start = AsyncMock(side_effect=self.resumed)
        self.a.inspect_current = AsyncMock(side_effect=self.resumed)
        async def fast(_):
            await real_sleep(0)
        self.sleep = patch('manager.asyncio.sleep', new=fast)
        self.sleep.start()

    async def resumed(self, *args):
        self.a.cloudflare_paused = False
        self.a.note = 'resumed'

    async def asyncTearDown(self):
        self.sleep.stop()
        self.folder.cleanup()

    async def detect(self, phase):
        self.a.phase = phase
        with self.assertRaises(CloudflarePaused):
            self.a.check_cloudflare(CHALLENGE)
        task = self.a.cloudflare_task
        if task:
            await task
        return [e['message'] for e in self.a.events]

    async def test_list_watching_reloads_once_and_resumes_without_discord_notice(self):
        messages = await self.detect('watching')
        self.a.page.reload.assert_awaited_once()
        self.a.start.assert_awaited_once()
        self.assertIn(CLOUDFLARE_RELOAD_NOTE, messages)
        self.assertNotIn(CLOUDFLARE_NOTICE, messages)
        self.assertFalse(self.a.cloudflare_paused)

    async def test_queue_resumes_through_inspect(self):
        self.a.page.url = ORIGIN+DETAIL_PATH+'?pid=sample&lbdid=X'
        self.a.target = {'id':'X'}
        await self.detect('waiting')
        self.a.inspect_current.assert_awaited_once()
        self.a.start.assert_not_awaited()

    async def test_still_challenged_falls_back_to_notice_once(self):
        self.a.page.inner_text.return_value = CHALLENGE
        messages = await self.detect('watching')
        self.a.page.reload.assert_awaited_once()
        self.a.start.assert_not_awaited()
        self.assertEqual(self.a.note, CLOUDFLARE_NOTICE)
        self.assertEqual(messages.count(CLOUDFLARE_NOTICE), 1)
        self.assertTrue(self.a.cloudflare_paused)

    async def test_turn_never_reloads(self):
        self.a.target = {'id':'X'}
        messages = await self.detect('ready')
        self.a.page.reload.assert_not_awaited()
        self.assertIsNone(self.a.cloudflare_task)
        self.assertEqual(messages, [CLOUDFLARE_NOTICE])

    async def test_second_challenge_within_five_minutes_waits_for_person(self):
        await self.detect('watching')
        self.a.page.reload.reset_mock()
        self.a.phase = 'watching'
        messages = await self.detect('watching')
        self.a.page.reload.assert_not_awaited()
        self.assertEqual(messages[-1], CLOUDFLARE_NOTICE)


class UiLifecycleTests(unittest.TestCase):
    def fake(self, phases, version=native_ui.VERSION):
        ui = Mock(connect=True, closed=False)
        ui.client.alive.return_value = {'version':version, 'loginOnly':False,
            'accounts':[{'id':k, 'phase':v} for k, v in phases.items()]}
        return ui

    def test_close_stops_service_and_asks_only_when_queue_is_live(self):
        ui = self.fake({'A':'idle'})
        with patch('native_ui.messagebox.askyesno') as ask:
            native_ui.NativeUI.close(ui)
        ask.assert_not_called()
        ui.client.call.assert_called_once_with('control', {'action':'shutdown','confirmed':True}, timeout=5)
        ui.root.destroy.assert_called_once()
        ui = self.fake({'A':'waiting'})
        with patch('native_ui.messagebox.askyesno', return_value=False):
            native_ui.NativeUI.close(ui)
        ui.client.call.assert_not_called()
        ui.root.destroy.assert_not_called()

    def test_self_test_window_never_touches_real_service(self):
        ui = self.fake({})
        ui.connect = False
        native_ui.NativeUI.close(ui)
        ui.client.alive.assert_not_called()
        ui.root.destroy.assert_called_once()

    def test_start_swaps_old_service_only_without_live_queue(self):
        ui = self.fake({'A':'idle'}, version='old')
        native_ui.NativeUI.start_with_ui(ui)
        ui.client.restart_server.assert_called_once()
        ui = self.fake({'A':'ready'}, version='old')
        native_ui.NativeUI.start_with_ui(ui)
        ui.client.restart_server.assert_not_called()
        ui.client.ensure_server.assert_not_called()


if __name__ == '__main__':
    unittest.main()
