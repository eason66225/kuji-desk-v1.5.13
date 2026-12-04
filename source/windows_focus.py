"""Activate only the unique window owned by a verified account Chrome process."""
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import subprocess


def user32():
    api = ctypes.WinDLL('user32', use_last_error=True)
    api.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    api.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    api.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    api.IsWindowVisible.argtypes = api.IsIconic.argtypes = [wintypes.HWND]
    api.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    api.SetForegroundWindow.argtypes = [wintypes.HWND]
    api.GetForegroundWindow.restype = wintypes.HWND
    api.GetWindow.argtypes = [wintypes.HWND, wintypes.UINT]
    api.GetWindow.restype = wintypes.HWND
    api.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
    return api


def is_cloaked(hwnd):
    # Windows on another virtual desktop are "visible" but not on screen; skip them.
    try:
        value = wintypes.DWORD()
        dwm = ctypes.WinDLL('dwmapi')
        return dwm.DwmGetWindowAttribute(wintypes.HWND(hwnd), 14, ctypes.byref(value), ctypes.sizeof(value)) == 0 and bool(value.value)
    except (OSError, AttributeError):
        return False


def window_below(api, gui_hwnd, cloaked=is_cloaked):
    """First normal on-screen window directly under the helper window in Z-order."""
    own, hwnd = wintypes.DWORD(), gui_hwnd
    api.GetWindowThreadProcessId(gui_hwnd, ctypes.byref(own))
    for _ in range(500):  # shortcut: bounded walk instead of tracking every window.
        hwnd = api.GetWindow(hwnd, 2)  # GW_HWNDNEXT
        if not hwnd:
            return None
        owner = wintypes.DWORD()
        api.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        style = api.GetWindowLongW(hwnd, -20) & 0xFFFFFFFF  # GWL_EXSTYLE
        if (owner.value == own.value or not api.IsWindowVisible(hwnd) or api.IsIconic(hwnd)
                or api.GetWindow(hwnd, 4) or not api.GetWindowTextLengthW(hwnd)  # GW_OWNER
                or style & (0x8 | 0x80 | 0x8000000) or cloaked(hwnd)):  # TOPMOST|TOOLWINDOW|NOACTIVATE
            continue
        return hwnd
    return None


def should_minimize(window, gui_hwnd, gui_just_activated):
    """Taskbar-like toggle: the click itself pulled the helper over this Chrome."""
    if not gui_just_activated or not gui_hwnd:
        return False
    api = user32()
    if api.IsIconic(window['hwnd']):
        return False
    return window_below(api, gui_hwnd) == window['hwnd']


def minimize_account_window(window):
    api = user32()
    owner = wintypes.DWORD()
    api.GetWindowThreadProcessId(window['hwnd'], ctypes.byref(owner))
    if owner.value != window['pid'] or not api.IsWindowVisible(window['hwnd']):
        raise ValueError('Chrome 視窗已變更，請重新按切回視窗。')
    api.ShowWindow(window['hwnd'], 6)  # SW_MINIMIZE


def find_account_window(runtime, ident):
    if ident not in ('A', 'B', 'C'):
        raise ValueError('帳號無效。')
    port = 19231 + 'ABC'.index(ident)
    # Read process identity only; never execute a command from a page or account label.
    script = ('$OutputEncoding=[Console]::OutputEncoding=[System.Text.UTF8Encoding]::new(); '
              f'$owners=@(Get-NetTCPConnection -LocalPort {port} -State Listen -ErrorAction Stop | '
              'Select-Object -ExpandProperty OwningProcess -Unique); '
              'if($owners.Count -ne 1){throw "Ambiguous Chrome process"}; '
              'Get-CimInstance Win32_Process -Filter ("ProcessId="+$owners[0]) | '
              'Select-Object ProcessId,Name,CommandLine | ConvertTo-Json -Compress')
    result = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', script],
        capture_output=True, check=True, timeout=8, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    process = json.loads(result.stdout.decode('utf-8-sig', errors='replace'))
    profile = str((Path(runtime)/'profiles-plain-chrome'/ident).resolve()).lower()
    command = str(process.get('CommandLine', '')).lower()
    if (process.get('Name', '').lower() != 'chrome.exe'
            or not any(argument in command for argument in (
                '--user-data-dir="'+profile+'"', '"--user-data-dir='+profile+'"',
                '--user-data-dir='+profile+' '))
            or f'--remote-debugging-port={port}' not in command):
        raise ValueError('Chrome 程序與此帳號設定檔不符，未切換視窗。')
    pid = int(process['ProcessId'])
    api, windows = user32(), []
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    def collect(hwnd, _):
        owner = wintypes.DWORD()
        api.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid and api.IsWindowVisible(hwnd) and api.GetWindowTextLengthW(hwnd):
            name = ctypes.create_unicode_buffer(256)
            api.GetClassNameW(hwnd, name, len(name))
            if name.value == 'Chrome_WidgetWin_1':
                windows.append(hwnd)
        return True
    callback = callback_type(collect)
    api.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
    if not api.EnumWindows(callback, 0) or len(windows) != 1:
        raise ValueError('未找到此帳號唯一的 Chrome 主視窗，請確認是否開了多個視窗。')
    return {'hwnd':windows[0], 'pid':pid}


def activate_account_window(window):
    api = user32()
    hwnd, pid = window['hwnd'], window['pid']
    owner = wintypes.DWORD()
    api.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
    if owner.value != pid or not api.IsWindowVisible(hwnd):
        raise ValueError('Chrome 視窗已變更，請重新按切回視窗。')
    if api.IsIconic(hwnd):
        api.ShowWindow(hwnd, 9)  # SW_RESTORE only for a minimized window.
    api.SetForegroundWindow(hwnd)
    if api.GetForegroundWindow() != hwnd:
        raise ValueError('Windows 未允許 Chrome 置前，請保持助手在前方再按一次。')
