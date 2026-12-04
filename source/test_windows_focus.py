import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from windows_focus import (find_account_window, activate_account_window, window_below,
    should_minimize, minimize_account_window)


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
    def zorder(self, order, owners, iconic=(), owned=(), exstyle=None, cloaked=()):
        api = Mock()
        api.GetWindow.side_effect = lambda hwnd, cmd: (owned and hwnd in owned and 7) if cmd == 4 else (
            order[order.index(hwnd)+1] if order.index(hwnd)+1 < len(order) else None)
        api.GetWindowThreadProcessId.side_effect = lambda hwnd, ptr:setattr(ptr._obj, 'value', owners[hwnd])
        api.IsWindowVisible.return_value = True
        api.IsIconic.side_effect = lambda hwnd: hwnd in iconic
        api.GetWindowTextLengthW.return_value = 5
        api.GetWindowLongW.side_effect = lambda hwnd, index: (exstyle or {}).get(hwnd, 0)
        return api, (lambda hwnd: hwnd in cloaked)

    def test_window_below_skips_own_owned_tool_and_cloaked_windows(self):
        order = [1, 2, 3, 4, 5, 6, 101]
        owners = {1:7, 2:7, 3:50, 4:51, 5:52, 6:53, 101:42}
        api, cloaked = self.zorder(order, owners, iconic=(5,), owned=(3,), exstyle={4:0x80}, cloaked=(6,))
        self.assertEqual(window_below(api, 1, cloaked), 101)
        api, cloaked = self.zorder([1, 2], {1:7, 2:7})
        self.assertIsNone(window_below(api, 1, cloaked))

    def test_toggle_minimizes_only_when_click_raised_helper_over_this_chrome(self):
        window = {'hwnd':101, 'pid':42}
        api = Mock(IsIconic=Mock(return_value=False))
        with patch('windows_focus.user32', return_value=api), patch('windows_focus.window_below', return_value=101):
            self.assertTrue(should_minimize(window, 1, True))
            self.assertFalse(should_minimize(window, 1, False))
            self.assertFalse(should_minimize(window, 0, True))
        with patch('windows_focus.user32', return_value=api), patch('windows_focus.window_below', return_value=202):
            self.assertFalse(should_minimize(window, 1, True))
        api.IsIconic.return_value = True
        with patch('windows_focus.user32', return_value=api), patch('windows_focus.window_below', return_value=101):
            self.assertFalse(should_minimize(window, 1, True))

    def test_minimize_checks_owner(self):
        api = WindowsFocusTests.api(None)
        with patch('windows_focus.user32', return_value=api):
            minimize_account_window({'hwnd':101, 'pid':42})
        api.ShowWindow.assert_called_once_with(101, 6)
        api = WindowsFocusTests.api(None, owner=99)
        with patch('windows_focus.user32', return_value=api), self.assertRaises(ValueError):
            minimize_account_window({'hwnd':101, 'pid':42})
        api.ShowWindow.assert_not_called()


if __name__ == '__main__':
    unittest.main()
