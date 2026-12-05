import asyncio
import os
from pathlib import Path
import socket
import subprocess


def chrome_executable():
    for key in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA'):
        root = os.environ.get(key)
        if root:
            executable = Path(root) / 'Google/Chrome/Application/chrome.exe'
            if executable.is_file():
                return executable
    raise ValueError('找不到 Google Chrome，請先安裝。')


def chrome_listening(ident):
    """True when the account's dedicated Chrome is running (its debugging port answers). Never launches it."""
    port = 19231 + 'ABC'.index(ident)
    with socket.socket() as probe:
        probe.settimeout(.5)
        return probe.connect_ex(('127.0.0.1', port)) == 0


async def connect_account_chrome(playwright, runtime, ident):
    if ident not in 'ABC' or len(ident) != 1:
        raise ValueError('帳號無效。')
    profile = (Path(runtime) / 'profiles-plain-chrome' / ident).resolve()
    profile.mkdir(parents=True, exist_ok=True)
    port = 19231 + 'ABC'.index(ident)
    with socket.socket() as probe:
        probe.settimeout(.5)
        listening = probe.connect_ex(('127.0.0.1', port)) == 0
    if not listening:
        subprocess.Popen([
            str(chrome_executable()), '--user-data-dir=' + str(profile),
            '--remote-debugging-address=127.0.0.1', '--remote-debugging-port=' + str(port),
            '--no-first-run', '--no-default-browser-check', 'https://on-line.1kuji.com/'
        ], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0)
    browser = None
    for attempt in range(30):
        try:
            browser = await playwright.chromium.connect_over_cdp('http://127.0.0.1:' + str(port), timeout=1500)
            break
        except Exception:
            if listening or attempt == 29:
                raise ValueError('專用 Chrome 尚無法連線，視窗已保留；請確認後重試。') from None
            await asyncio.sleep(.3)
    context = browser.contexts[0]
    probe_page = await context.new_page()
    try:
        await probe_page.goto('chrome://version/', wait_until='domcontentloaded', timeout=10000)
        actual = Path((await probe_page.locator('#profile_path').inner_text(timeout=5000)).strip()).resolve()
        if actual.parent != profile:
            raise ValueError('偵錯連接埠屬於其他 Chrome 設定檔，未接管。')
    finally:
        await probe_page.close()
    pages = [page for page in context.pages if page.url.startswith('https://on-line.1kuji.com/')]
    if len(pages) > 1:
        raise ValueError('專用 Chrome 有多個一番賞分頁，請保留要交給助手的一頁再連接。')
    if pages:
        page = pages[0]
    else:
        page = await context.new_page()
        await page.goto('https://on-line.1kuji.com/', wait_until='commit', timeout=30000)
    return browser, context, page
