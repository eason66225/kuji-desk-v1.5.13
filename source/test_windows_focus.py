import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from windows_focus import find_account_window, activate_account_window, should_minimize, minimize_account_window


class WindowsFocusTests(unittest.TestCase):
    def api(self, windows=(101,), owner=42, minimized=False, foreground=101):
        api = Mock()
        api.GetWindowThreadProcessId.side_effect = lambda hwnd, ptr:setattr(ptr._obj, 'value', owner)
        api.IsWindowVisible.return_value = True
        api.IsIconic.return_value = minimized
        api.GetWindowTextLengthW.return_value = 10
        api.GetClassNameW.side_effect = lambda hwnd, buffer, size:setattr(buffer, 'value', 'Chrome_WidgetWin_1')
        def enum(callback, _):
            for hwnd in windows:
                callback(hwnd, 0)
            return True
        api.EnumWindows.side_effect = enum
        api.GetForegroundWindow.return_value = foreground
        api.GetWindow.return_value = None      # not owned by another window
        api.GetWindowLongW.return_value = 0    # not a tool window
        return api

    def process(self, profile=None):
        profile = profile or str((Path('test-runtime')/'profiles-plain-chrome'/'A').resolve())
        return Mock(stdout=json.dumps({'ProcessId':42, 'Name':'chrome.exe',
            'CommandLine':'chrome.exe --user-data-dir="'+profile+'" --remote-debugging-port=19231'}).encode('utf-8'))

    def test_unique_account_process_window_is_selected_without_activation(self):
        api = self.api()
        with patch('windows_focus.user32', return_value=api), patch('windows_focus.subprocess.run', return_value=self.process()) as run:
            result = find_account_window(Path('test-runtime'), 'A')
        self.assertEqual(result, {'hwnd':101, 'pid':42})
        api.SetForegroundWindow.assert_not_called()
        self.assertIn('19231', run.call_args.args[0][-1])

    def test_wrong_profile_or_multiple_windows_are_rejected(self):
        with patch('windows_focus.subprocess.run', return_value=self.process('different-profile')):
            with self.assertRaises(ValueError):
                find_account_window(Path('test-runtime'), 'A')
        api = self.api(windows=(101, 202))
        with patch('windows_focus.user32', return_value=api), patch('windows_focus.subprocess.run', return_value=self.process()):
            with self.assertRaises(ValueError):
                find_account_window(Path('test-runtime'), 'A')
        api.SetForegroundWindow.assert_not_called()

    def test_chrome_popups_are_not_counted_as_windows(self):
        # 1.5.70: 101 is the main window; 202 is a popup owned by it, 303 a tool-window bubble.
        api = self.api(windows=(101, 202, 303))
        api.GetWindow.side_effect = lambda hwnd, kind: 101 if hwnd == 202 else None
        api.GetWindowLongW.side_effect = lambda hwnd, index: 0x80 if hwnd == 303 else 0
        with patch('windows_focus.user32', return_value=api), patch('windows_focus.subprocess.run', return_value=self.process()):
            self.assertEqual(find_account_window(Path('test-runtime'), 'A'), {'hwnd':101, 'pid':42})

    def test_no_window_and_two_windows_have_different_messages(self):
        for windows, text in (((), '找不到'), ((101, 202), '2 個視窗')):
            api = self.api(windows=windows)
            with patch('windows_focus.user32', return_value=api), patch('windows_focus.subprocess.run', return_value=self.process()):
                with self.assertRaises(ValueError) as caught:
                    find_account_window(Path('test-runtime'), 'A')
            self.assertIn(text, str(caught.exception))

    def test_activation_restores_only_minimized_and_checks_foreground(self):
        for minimized in (True, False):
            with self.subTest(minimized=minimized):
                api = self.api(minimized=minimized)
                with patch('windows_focus.user32', return_value=api):
                    activate_account_window({'hwnd':101, 'pid':42})
                self.assertEqual(api.ShowWindow.call_count, int(minimized))
                if minimized:
                    api.ShowWindow.assert_called_once_with(101, 9)
                api.SetForegroundWindow.assert_called_once_with(101)
                api.GetForegroundWindow.assert_called_once()

    def test_changed_owner_or_denied_foreground_is_reported(self):
        api = self.api(owner=99)
        with patch('windows_focus.user32', return_value=api), self.assertRaises(ValueError):
            activate_account_window({'hwnd':101, 'pid':42})
        api.SetForegroundWindow.assert_not_called()
        api = self.api(foreground=999)
        with patch('windows_focus.user32', return_value=api), self.assertRaises(ValueError):
            activate_account_window({'hwnd':101, 'pid':42})


class ToggleTests(unittest.TestCase):
    def test_should_minimize_like_the_taskbar(self):
        window = {'hwnd':101, 'pid':42}
        api = Mock(IsIconic=Mock(return_value=False))
        self.assertTrue(should_minimize(window, True, api))     # It was the active window: minimize.
        self.assertFalse(should_minimize(window, False, api))   # Behind or beside the helper: bring forward.
        api.IsIconic.return_value = True
        self.assertFalse(should_minimize(window, True, api))    # Already minimized: bring forward.

    def test_minimize_checks_owner(self):
        api = WindowsFocusTests.api(None)
        with patch('windows_focus.user32', return_value=api):
            minimize_account_window({'hwnd':101, 'pid':42})
        api.ShowWindow.assert_called_once_with(101, 6)
        api = WindowsFocusTests.api(None, owner=99)
        with patch('windows_focus.user32', return_value=api), self.assertRaises(ValueError):
            minimize_account_window({'hwnd':101, 'pid':42})
        api.ShowWindow.assert_not_called()


class FocusButtonTests(unittest.TestCase):
    """1.5.58: one click always does the visible thing (show a hidden Chrome, minimize a seen one)."""
    def ui(self, previous, seen_ago, activated_ago=10.0):
        import queue, time
        from types import SimpleNamespace
        now = time.monotonic()
        return SimpleNamespace(runtime=Path('test-runtime'), client=Mock(), busy=set(), closed=False,
                               accounts={'A':{'opened':True}},
                               notice=Mock(), results=queue.Queue(), root=Mock(), drain=Mock(),
                               last_foreground=(previous, now-seen_ago), activated_at=now-activated_ago)

    def click(self, ui):
        from concurrent.futures import Future
        import native_ui
        seen = {}
        def submit(key, function):
            future = Future()
            future.set_result(function())
            ui.results.put((key, future))
        def decide(window, was_in_front):
            seen['front'] = was_in_front
            return was_in_front
        ui.submit = submit
        with patch('native_ui.os.name', 'nt'), patch('native_ui.find_account_window', return_value={'hwnd':101, 'pid':42}), \
                patch('native_ui.should_minimize', side_effect=decide), \
                patch('native_ui.activate_account_window') as show, patch('native_ui.minimize_account_window') as hide:
            native_ui.NativeUI.act(ui, 'A', 'open')   # The card button: 「切回視窗」 once opened.
            native_ui.NativeUI.drain(ui)
        return seen['front'], ('show' if show.called else 'hide' if hide.called else None)

    def test_person_was_in_chrome_just_before_the_click(self):
        self.assertEqual(self.click(self.ui(101, 0.3)), (True, 'hide'))
        self.assertEqual(self.click(self.ui(101, 5.0, activated_ago=0.2)), (True, 'hide'))   # Click raised helper.

    def test_opened_card_button_never_asks_the_service_to_open(self):
        ui = self.ui(101, 0.3)
        self.click(ui)
        for call in ui.client.call.call_args_list:
            self.assertNotEqual((call.args[1] if len(call.args) > 1 else {}).get('action'), 'open')

    def test_other_window_or_long_ago_is_not_in_front(self):
        self.assertEqual(self.click(self.ui(202, 0.3)), (False, 'show'))
        self.assertEqual(self.click(self.ui(101, 5.0)), (False, 'show'))   # Person has been in the helper since.


if __name__ == '__main__':
    unittest.main()
