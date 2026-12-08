"""Local three-profile Kuji manager. No extension, credential export or automatic purchases."""
import argparse
import asyncio
import json
import os
import secrets
import shutil
import sys
import webbrowser
from aiohttp import web
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
CHECKOUT_RUNTIME = HERE.parents[1] / 'Runtime' / 'kuji-manager'
DEFAULT_RUNTIME = Path(os.environ.get('KUJI_RUNTIME', str(
    CHECKOUT_RUNTIME if (HERE.parents[1] / 'AGENTS.md').exists()
    else Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'KujiDesk')))

def ensure_playwright_node():
    if os.environ.get('PLAYWRIGHT_NODEJS_PATH'): return
    candidates = []
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        candidates.append(Path(sys._MEIPASS) / 'playwright' / 'driver' / 'node.exe')
    candidates.append(CHECKOUT_RUNTIME / 'venv' / 'Lib' / 'site-packages' / 'playwright' / 'driver' / 'node.exe')
    sys_node = shutil.which('node')
    if sys_node: candidates.append(Path(sys_node))
    candidates.append(Path(r'C:\Program Files\nodejs\node.exe'))
    for c in candidates:
        if c and Path(c).is_file(): os.environ['PLAYWRIGHT_NODEJS_PATH'] = str(Path(c).resolve()); return
ensure_playwright_node()


from notifications import spawn_notifier
from plain_chrome import chrome_listening
from playwright.async_api import async_playwright
from service_runtime import bind_listener, remember_runtime
# 舊程式、工具與測試仍從 manager 匯入這些名稱；實作在 kuji_site.py。
from kuji_site import CLOUDFLARE_PAUSE_NOTE, CLOUDFLARE_RELOAD_CHECKS, CLOUDFLARE_RELOAD_NOTE, CLOUDFLARE_WATCH_SECONDS, CloudflarePaused, DETAIL_PATH, LIST_PATH, ORDER_PATH, ORIGIN, detail_url, entry_url, list_url, now, parse_boxes, select_box, validate_config
from account import Account

# 版本的唯一來源。build_exe.py 用它組出分享資料夾名稱，狀態 API 也回報這個值。
# 升版只改這裡、ui_client.py 的 VERSION 與 native_ui.py 的 UI_VERSION。
VERSION = '1.5.73'
DISCORD_ACTIONS = {'inspect':'重新查看', 'start':'開始監看', 'stop':'停止', 'requeue':'離箱', 'api_inventory':'查詢配率', 'reload':'重整頁面'}
# T-037 phone console: the Tailscale panel also opens Chrome, renames, applies the monitor settings and clears a task.
# Restarting an account, the service or anything about Discord stays on the PC.
REMOTE_ACTIONS = {**DISCORD_ACTIONS, 'open':'開啟視窗', 'label':'改名', 'config':'套用監看設定', 'reset':'清除任務'}
SOURCE_ACTIONS = {'discord':DISCORD_ACTIONS, 'remote':REMOTE_ACTIONS}
REMOTE_SOURCES = {'discord':' Discord 遙控', 'remote':'手機面板遙控'}   # event text: 收到{name}：…
NOTIFIER_KEEPALIVE_SECONDS = 30
REATTACH_SECONDS = 30          # Retry taking over a still-running account Chrome after a restart or drop.
RECHECK_SECONDS = 30           # While queued: query the stock, then one 重新查看 (1.5.73, the person's request).


class Manager:
    def __init__(self, runtime, login_only=False):
        self.login_only = login_only
        self.runtime = Path(runtime)
        self.runtime.mkdir(parents=True, exist_ok=True)
        self.token = secrets.token_urlsafe(32)
        self.playwright = None
        self.attached_browser = None
        self.profile_directories = {}
        self.browser_lock = asyncio.Lock()
        self.picker_lock = asyncio.Lock()
        self.exit_requested = asyncio.Event()
        self.shutting_down = False
        self.accounts = {i:Account(self, i) for i in 'ABC'}

    async def reattach_loop(self):
        """Accounts that were working before a restart or CDP drop carry on by themselves."""
        await asyncio.sleep(2)
        while not self.shutting_down:
            for account in self.accounts.values():
                if (account.resume_mode and not self.login_only and not account.lock.locked()
                        and (not account.page or account.page.is_closed()) and chrome_listening(account.id)):
                    await account.reattach()
            await asyncio.sleep(REATTACH_SECONDS)

    async def recheck_loop(self):
        """Every RECHECK_SECONDS, each queued account re-reads its stock and its page once (no clicks, no reload)."""
        while not self.shutting_down:
            await asyncio.sleep(RECHECK_SECONDS)
            if self.login_only:
                continue
            for account in self.accounts.values():
                if self.shutting_down:
                    return
                try:
                    await account.periodic_recheck()
                except Exception:
                    pass   # The account's own state/notes already say what went wrong; try again next round.

    async def shutdown(self):
        # Finish queues before shutdown: stopping the browser driver can close
        # managed windows or interrupt the website's queue connection.
        for a in self.accounts.values():
            a.cancel.set()
        pending = [a.soldout_task for a in self.accounts.values() if a.soldout_task and not a.soldout_task.done()]
        pending += [a.requeue_task for a in self.accounts.values() if a.requeue_task and not a.requeue_task.done()]
        for task in pending:task.cancel()
        if pending:await asyncio.gather(*pending,return_exceptions=True)
        tasks = [a.task for a in self.accounts.values() if a.task]
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        # Close all aiohttp sessions cleanly.
        for a in self.accounts.values():
            if a.http_session and not a.http_session.closed:
                await a.http_session.close()
        if self.playwright:
            await self.playwright.stop()


def create_app(manager):
    @web.middleware
    async def security(request, handler):
        if request.host not in {'127.0.0.1:18766', 'localhost:18766'}:
            raise web.HTTPForbidden(text='Invalid host')
        origin = request.headers.get('Origin')
        if origin and origin not in {'http://127.0.0.1:18766','http://localhost:18766'}:
            raise web.HTTPForbidden(text='Invalid origin')
        if request.path.startswith('/api/') and not secrets.compare_digest(request.headers.get('Authorization',''), 'Bearer '+manager.token):
            raise web.HTTPUnauthorized(text='Invalid session')
        try:
            response = await handler(request)
        except web.HTTPException:
            raise
        except (ValueError, KeyError, TypeError) as e:
            response = web.json_response({'error':str(e)}, status=400)
        except Exception as e:
            response = web.json_response({'error':str(e)[:300]}, status=500)
        response.headers.update({'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff',
            'Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; img-src 'self' data:; frame-ancestors 'none'", 'Referrer-Policy':'no-referrer'})
        return response
    app = web.Application(middlewares=[security], client_max_size=8192)

    async def state(request):
        try:
            discord = json.loads((manager.runtime/'discord-status.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            discord = {'enabled':False}
        return web.json_response({'version':VERSION, 'loginOnly':manager.login_only, 'accounts':[a.state() for a in manager.accounts.values()], 'notifications':discord})

    async def action(request):
        if manager.shutting_down:
            raise ValueError('服務正在重新啟動，請稍候。')
        data = await request.json()
        ident, command = data.get('id'), data.get('action')
        if manager.login_only and command not in {'open','focus','label','config','restart'}:
            raise ValueError('背景服務已關閉，目前僅能手動登入。')
        if ident not in manager.accounts:
            raise ValueError('帳號無效。')
        a = manager.accounts[ident]
        source = REMOTE_SOURCES.get(data.get('source'))
        if source:
            # T-025/T-032: the Discord bot and the Tailscale phone panel may only press these main-window buttons.
            allowed = SOURCE_ACTIONS[data.get('source')]
            if command not in allowed:
                raise ValueError(f'{source.strip()}不支援此操作。')
            a.event(f'收到{source}：{allowed[command]}')
        # Focusing must not wait behind queue submission or recovery locks.
        if command == 'focus':
            await asyncio.wait_for(a.focus_window(), timeout=8)
            return web.json_response({'ok':True,'account':a.state()})
        if command == 'requeue':
            if data.get('confirmed') is not True:
                raise ValueError('請確認放棄目前隊伍並重新監看。')
            a.begin_requeue()
            return web.json_response({'ok':True,'pending':True,'account':a.state()})
        if command == 'stop' and a.requeue_task and not a.requeue_task.done():
            await a.cancel_requeue()
            return web.json_response({'ok':True,'account':a.state()})
        if a.requeue_task and not a.requeue_task.done() and command not in {'focus','label'}:
            raise ValueError('離箱流程仍在處理，請等候完成或按停止；不會重送。')
        # Entry recovery holds the account lock while waiting on the website.
        if command == 'open' and a.page and not a.page.is_closed() and a.phase == 'recovering':
            try:
                await asyncio.wait_for(a.focus_window(), timeout=8)
            except TimeoutError:
                raise ValueError('Chrome 切回視窗未回應；入場任務仍在執行，請查看該帳號視窗。') from None
            return web.json_response({'ok':True,'account':a.state()})
        if command=='stop' and a.phase=='recovering':
            await a.stop()
            return web.json_response({'ok':True,'account':a.state()})
        if command=='restart' and data.get('confirmed') is True and (a.phase=='recovering' or a.entry_pending):
            await a.stop()
        async with a.lock:
            if command == 'open':
                async with manager.browser_lock:
                    if manager.playwright is None:
                        manager.playwright = await async_playwright().start()
                await a.open(data)
            elif command == 'start':
                await a.start(data)
            elif command == 'navigate':
                await a.navigate_list(data)
            elif command == 'stop':
                await a.stop()
            elif command == 'inspect':
                await a.inspect_current()
            elif command == 'restart':
                if data.get('confirmed') is not True:
                    raise ValueError('請確認重啟此帳號視窗可能中斷目前隊伍。')
                async with manager.browser_lock:
                    if manager.playwright is None:
                        manager.playwright = await async_playwright().start()
                await a.restart_account(data)
            elif command == 'api_inventory':
                await a.query_inventory_api()
            elif command == 'reload':
                if not a.reload_allowed():
                    raise ValueError('目前不能重整：只在箱頁排隊、待命或 Cloudflare 驗證時可用，輪到或操作中時網站禁止重新整理。')
                try:
                    await a.refresh_inventory()
                except CloudflarePaused:
                    a.event('已重整頁面，Cloudflare 驗證仍在；通過後會自動接續')
            elif command == 'inventory':
                try:
                    await a.query_inventory_api()
                except Exception:
                    await a.refresh_inventory()
            elif command == 'reset':
                if data.get('confirmed') is not True:
                    raise ValueError('請確認已檢查網站狀態。')
                await a.reset()
            elif command == 'label':
                a.label = str(data.get('label','')).strip()[:24] or f'帳號 {ident}'
                a.persist()
            elif command == 'config':
                a.config.update(validate_config(data))
                a.persist()
            else:
                raise ValueError('未知操作。')
        return web.json_response({'ok':True, 'account':a.state()})

    async def control(request):
        data = await request.json()
        if data.get('action') == 'resume' and not manager.shutting_down:
            if manager.login_only:
                spawn_notifier(manager.runtime)
                manager.login_only = False
            return web.json_response({'ok':True})
        if data.get('action') != 'shutdown' or data.get('confirmed') is not True:
            raise ValueError('請確認停止服務可能中斷獨立視窗與隊伍。')
        manager.shutting_down = True
        asyncio.get_running_loop().call_later(0.3, manager.exit_requested.set)
        return web.json_response({'ok':True})

    async def static(request):
        name = request.match_info.get('name') or 'index.html'
        if name not in {'index.html','app.js','style.css'}:
            raise web.HTTPNotFound()
        return web.FileResponse(HERE / 'web' / name)
    app.router.add_get('/api/state', state)
    app.router.add_post('/api/action', action)
    app.router.add_post('/api/control', control)
    app.router.add_get('/', static)
    app.router.add_get('/{name}', static)
    async def cleanup(app):
        await manager.shutdown()
    app.on_cleanup.append(cleanup)
    return app


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--runtime', type=Path, default=DEFAULT_RUNTIME)
    parser.add_argument('--no-browser', action='store_true')
    parser.add_argument('--login-only', action='store_true')
    args = parser.parse_args()
    args.runtime.mkdir(parents=True, exist_ok=True)
    session_file = args.runtime / 'panel-session.json'
    if session_file.exists():
        try:
            existing = json.loads(session_file.read_text(encoding='utf-8'))
            request = Request('http://127.0.0.1:18766/api/state', headers={'Authorization':'Bearer '+existing['token']})
            with urlopen(request, timeout=2) as response:
                if response.status == 200:
                    existing_url = 'http://127.0.0.1:18766/#' + existing['token']
                    print('Kuji Manager: http://127.0.0.1:18766/', flush=True)
                    if not args.no_browser:
                        webbrowser.open(existing_url)
                    return
        except Exception:
            pass
    listener=bind_listener()
    if listener is None:
        print('另一份背景服務已在執行，未重複啟動或修改登入憑證。',flush=True)
        return
    if not args.login_only:
        spawn_notifier(args.runtime)
    manager = Manager(args.runtime, login_only=args.login_only)
    url = 'http://127.0.0.1:18766/#' + manager.token
    async def open_panel(app):
        remember_runtime(args.runtime)
        session_file.write_text(json.dumps({'token':manager.token}), encoding='utf-8')
        (args.runtime / 'manager.pid').write_text(str(os.getpid()), encoding='utf-8')
        print('Kuji Manager: http://127.0.0.1:18766/', flush=True)
        if not args.no_browser:
            asyncio.get_running_loop().call_later(1, webbrowser.open, url)
        app['notifier_keepalive'] = asyncio.create_task(keep_notifier())
        app['reattach'] = asyncio.create_task(manager.reattach_loop())
        app['recheck'] = asyncio.create_task(manager.recheck_loop())
    async def keep_notifier():
        # Restart the Discord notifier/bot if it exited (e.g. an old build quit on version change).
        while not manager.shutting_down:
            await asyncio.sleep(NOTIFIER_KEEPALIVE_SECONDS)
            if not manager.login_only and not manager.shutting_down:
                try:
                    spawn_notifier(manager.runtime)
                except OSError:
                    pass
    app = create_app(manager)
    app.on_startup.append(open_panel)
    async def serve():
        runner = web.AppRunner(app, access_log=None)
        await runner.setup()
        try:
            await web.SockSite(runner, sock=listener).start()
            await manager.exit_requested.wait()
        finally:
            await runner.cleanup()
    try:
        asyncio.run(serve())
    except KeyboardInterrupt:
        pass
    finally:
        listener.close()


if __name__ == '__main__':
    main()
