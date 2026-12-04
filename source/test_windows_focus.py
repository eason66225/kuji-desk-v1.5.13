import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from windows_focus import find_account_window, activate_account_window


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
