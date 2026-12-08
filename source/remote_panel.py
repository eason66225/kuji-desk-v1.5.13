"""Tailscale phone panel (T-030; runs inside the notifier companion process since T-032).

A small web app on 127.0.0.1:18767, started and stopped with the notifier (see notifications.Notifier.panel);
`--remote-panel` still runs it on its own. `tailscale serve` publishes it to your own tailnet over
HTTPS; nothing is opened to the internet. It never touches the running background service directly:
it calls the same local API as the main window, with a small set of actions (manager.REMOTE_ACTIONS),
and it can show a screenshot of each account's Chrome page. The only click it ever sends is the person's
own tap on that screenshot, and only while the page is a Cloudflare check (re-read right before clicking).

Only requests that Tailscale marks with an allowed `Tailscale-User-Login` are served (default: the
Tailscale account this computer is logged in with). Payment, verification and the turn page stay with you.
"""
import argparse
import asyncio
import base64
import json
import os
import re
from pathlib import Path
import secrets
import shutil
import subprocess
import time
from urllib.parse import urlparse

import aiohttp
from aiohttp import web

from cloudflare_pause import requires_cloudflare_verification

PORT = 18767
SERVICE = 'http://127.0.0.1:18766/api/'
# Same set as manager.REMOTE_ACTIONS (the service checks it again); anything else is refused here.
ACTIONS = {'inspect':'重新查看', 'start':'開始監看', 'stop':'停止', 'requeue':'離箱',
           'api_inventory':'查詢配率', 'reload':'重整頁面',
           'open':'開啟視窗', 'label':'改名', 'config':'套用監看設定', 'reset':'清除任務'}
CONFIRMED = {'requeue':'離箱會放棄目前隊伍', 'reset':'清除任務只清助手的任務，不會替你退出網站隊伍'}
# T-037 phone console: the same monitor settings as the main window's form (runtime ui-settings.json).
SETTINGS_FILE = 'ui-settings.json'
SETTINGS_DEFAULTS = {'count':70, 'minSeconds':2.2, 'maxSeconds':4.5, 'entryRefresh':True,
                     'autoRefreshInventory':True, 'requeuePrizes':[], 'requeueAhead':None, 'inventorySeconds':180}
EVENTS_SHOWN = 30
# T-038 phone F5: reload the account's Chrome page, any page, but only while the account has no task.
# Never during a hunt, queue, turn or operation, and never on the order pages (the site forbids reloading there).
PAGE_RELOAD_PHASES = {'closed', 'idle'}
PAGE_RELOAD_GAP_SECONDS = 3
CHROME_PORTS = {'A':19231, 'B':19232, 'C':19233}
SITE = 'on-line.1kuji.com'
BOX_PAGE = '/Form/Product/SelectBoxDetail.aspx'
CONFIRM_SECONDS = 60
TAP_GAP_SECONDS = 1.5   # one relayed tap at a time per account
# T-036 full remote operation: the person's own taps, drags and typing, relayed one by one. Nothing is automatic.
INPUT_GAP_SECONDS = 0.15
INPUT_KEYS = {'Enter':13, 'Backspace':8, 'Tab':9, 'Escape':27}
INPUT_TEXT_MAX = 200
SCROLL_MAX = 3000          # CSS pixels per relayed scroll
BODY_TEXT = "document.body ? document.body.innerText : ''"
# T-034 live view: Chrome's own screencast, pushed to the phone over a WebSocket. Read-only; ends on its own
# so a forgotten phone tab does not keep Chrome encoding frames during a long queue.
LIVE_SECONDS = 300
LIVE_CHECK_SECONDS = 3     # how often the stream re-reads whether the page is a Cloudflare check
LIVE_FRAME = {'format':'jpeg', 'quality':50, 'maxWidth':800, 'maxHeight':1400, 'everyNthFrame':1}
STATIC = Path(__file__).resolve().with_name('remote')
FILES = {'/':('index.html', 'text/html'), '/app.js':('app.js', 'text/javascript'),
         '/style.css':('style.css', 'text/css'), '/sw.js':('sw.js', 'text/javascript'),
         '/manifest.webmanifest':('manifest.webmanifest', 'application/manifest+json'),
         '/icon-180.png':('icon-180.png', 'image/png'), '/icon-192.png':('icon-192.png', 'image/png'),
         '/icon-512.png':('icon-512.png', 'image/png'), '/icon-maskable-512.png':('icon-maskable-512.png', 'image/png')}
ACCOUNT_FIELDS = ('id', 'label', 'phase', 'phaseLabel', 'note', 'queueAhead', 'queueNo', 'opened',
                  'canInspect', 'canStart', 'canStop', 'canRequeue', 'canRefresh')


def tailscale_exe():
    found = shutil.which('tailscale')
    if found:
        return found
    default = Path(os.environ.get('ProgramFiles', r'C:\Program Files')) / 'Tailscale' / 'tailscale.exe'
    if default.is_file():
        return str(default)
    raise ValueError('找不到 tailscale.exe，請先安裝 Tailscale。')


def tailscale_identity(run=subprocess.run):
    """(login name of the Tailscale account this computer uses, https URL of this computer in the tailnet)."""
    flags = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
    raw = run([tailscale_exe(), 'status', '--json'], capture_output=True, check=True, creationflags=flags).stdout
    status = json.loads(raw)
    me = status.get('Self') or {}
    user = (status.get('User') or {}).get(str(me.get('UserID')))
    login = (user or {}).get('LoginName')
    if not login:
        raise ValueError('讀不到這台電腦的 Tailscale 帳號，請先登入 Tailscale。')
    name = str(me.get('DNSName') or '').rstrip('.')
    return login, (f'https://{name}/' if name else None)


def tailscale_owner(run=subprocess.run):
    """Login name of the Tailscale account this computer uses (e.g. name@github)."""
    return tailscale_identity(run)[0]


def tailscale_installed():
    try:
        tailscale_exe()
        return True
    except ValueError:
        return False


def public_account(account):
    """Only what the phone needs; no full URLs, config, events or tokens."""
    out = {k:account.get(k) for k in ACCOUNT_FIELDS}
    target = account.get('target') or {}
    out['box'] = f'BOX-{int(target["seq"]):05d}' if target.get('seq') is not None else None
    inventory = account.get('inventory') or {}
    out['remaining'] = inventory.get('remaining')
    out['prizes'] = [{'label':p.get('label'), 'remaining':p.get('remaining'), 'total':p.get('total')}
                     for p in inventory.get('prizes') or [] if isinstance(p, dict)]
    url = urlparse(str(account.get('url') or ''))
    out['canReload'] = bool(account.get('canReload')) and url.netloc == SITE and url.path == BOX_PAGE
    # T-037: the event log text only (no URLs or box ids), newest last, and whether a task can be cleared.
    out['events'] = [{'at':e.get('at'), 'message':str(e.get('message') or '')[:300]}
                     for e in (account.get('events') or [])[-EVENTS_SHOWN:] if isinstance(e, dict)]
    out['canReset'] = bool(account.get('canReset'))
    out['canPageReload'] = page_reload_block(account) is None
    return out


def page_reload_block(account):
    """Why the phone may not F5 this account's Chrome page right now (None = allowed)."""
    if not account.get('opened'):
        return '此帳號的 Chrome 還沒開。'
    if account.get('phase') not in PAGE_RELOAD_PHASES:
        return '帳號正在監看、排隊、輪到或操作中，不能重新整理；請先停止，或用「重整」（箱頁排隊時）。'
    url = urlparse(str(account.get('url') or ''))
    if url.scheme not in ('http', 'https'):
        return '目前的頁面不能重新整理。'
    if url.netloc == SITE and url.path.startswith('/Form/Order/'):
        return '訂單頁網站禁止重新整理，請在電腦上處理。'
    return None


def read_settings(runtime):
    """The main window's monitor settings, as it saved them; defaults for anything missing."""
    try:
        saved = json.loads((Path(runtime) / SETTINGS_FILE).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        saved = {}
    if not isinstance(saved, dict):
        saved = {}
    return {k:saved.get(k, v) for k, v in SETTINGS_DEFAULTS.items()}


def validate_settings(data):
    """Same rules as the main window's 儲存設定 (native_ui.save_settings + kuji_site.validate_config)."""
    from kuji_site import validate_requeue_rules
    try:
        count = int(str(data.get('count')).strip())
        low, high = float(data.get('minSeconds')), float(data.get('maxSeconds'))
    except (TypeError, ValueError):
        raise ValueError('請輸入正確籤數與秒數。') from None
    if not 1 <= count <= 1000 or not 2.2 <= low <= high <= 300:
        raise ValueError('張數需為 1–1000，隨機間隔需為 2.2–300 秒且最短不大於最長。')
    out = {'url':'https://on-line.1kuji.com', 'count':count, 'minSeconds':low, 'maxSeconds':high,
           'autoResumeSoldOut':True, 'entryRefresh':bool(data.get('entryRefresh')),
           'autoRefreshInventory':bool(data.get('autoRefreshInventory'))}
    out.update(validate_requeue_rules(data))
    return out


class RemotePanel:
    def __init__(self, runtime, allowed, session=None):
        self.runtime = Path(runtime)
        self.allowed = set(allowed)
        self.session = session
        self.confirms = {}   # account id -> (nonce, expires at)
        self.last_tap = {}   # account id -> monotonic time of the last relayed tap
        self.lives = {}      # account id -> the one open live-view WebSocket
        self.last_input = {} # account id -> monotonic time of the last relayed remote input
        self.last_reload = {} # account id -> monotonic time of the last phone F5 (T-038)

    async def service(self, path, data=None, timeout=45):
        auth = json.loads((self.runtime / 'panel-session.json').read_text(encoding='utf-8'))
        method = 'GET' if data is None else 'POST'
        try:
            async with self.session.request(method, SERVICE + path, json=data, allow_redirects=False,
                    headers={'Authorization':'Bearer ' + auth['token']}, timeout=aiohttp.ClientTimeout(total=timeout)) as r:
                body = await r.json(content_type=None)
                return r.status, body if isinstance(body, dict) else {}
        except (aiohttp.ClientError, TimeoutError, ValueError):
            return None, {'error':'背景服務未回應，結果未確認；請到電腦查看，勿重複操作。'}

    @web.middleware
    async def guard(self, request, handler):
        login = request.headers.get('Tailscale-User-Login', '')
        if login not in self.allowed:
            raise web.HTTPForbidden(text='只接受本人的 Tailscale 裝置。')
        if request.method != 'GET' and request.headers.get('X-Kuji-Remote') != '1':
            raise web.HTTPForbidden(text='請從手機面板操作。')
        response = await handler(request)
        if isinstance(response, web.WebSocketResponse):
            return response   # headers were sent when the socket opened
        host = re.sub(r'[^A-Za-z0-9.:-]', '', request.host)
        response.headers.update({'Cache-Control':'no-store', 'X-Content-Type-Options':'nosniff',
            'Referrer-Policy':'no-referrer', 'Content-Security-Policy':f"default-src 'self'; img-src 'self' blob:; connect-src 'self' wss://{host}; frame-ancestors 'none'"})
        return response

    async def static(self, request):
        name, kind = FILES[request.path]
        charset = None if kind.startswith('image/') else 'utf-8'
        return web.Response(body=(STATIC / name).read_bytes(), content_type=kind, charset=charset)

    async def state(self, request):
        status, body = await self.service('state')
        if status != 200:
            return web.json_response({'error':body.get('error') or '讀不到背景服務狀態。'}, status=502)
        accounts = body.get('accounts') or []
        if isinstance(accounts, dict):
            accounts = list(accounts.values())
        return web.json_response({'version':body.get('version'), 'readAt':int(time.time() * 1000),
                                  'accounts':[public_account(a) for a in accounts[:3]]})

    async def action(self, request):
        data = await request.json()
        ident, command = data.get('id'), data.get('action')
        if ident not in CHROME_PORTS or command not in ACTIONS:
            return web.json_response({'error':'手機面板不支援此操作。'}, status=400)
        payload = {'id':ident, 'action':command, 'source':'remote'}
        if command in CONFIRMED:
            nonce, expires, kind = self.confirms.get(ident, (None, 0, None))
            if not data.get('confirm'):
                nonce = secrets.token_urlsafe(12)
                self.confirms[ident] = (nonce, time.monotonic() + CONFIRM_SECONDS, command)
                return web.json_response({'confirm':nonce, 'message':f'{ident} {CONFIRMED[command]}，{CONFIRM_SECONDS} 秒內再按一次確定。'})
            if data.get('confirm') != nonce or kind != command or time.monotonic() > expires:
                self.confirms.pop(ident, None)
                return web.json_response({'error':f'確認已過期，請重新按{ACTIONS[command]}。'}, status=400)
            self.confirms.pop(ident, None)   # one use only
            payload['confirmed'] = True
        extra = {}
        if command == 'label':
            label = str(data.get('label') or '').strip()[:24]
            if not label:
                return web.json_response({'error':'名稱不能空白。'}, status=400)
            payload['label'] = label
        elif command in {'start', 'open', 'config'}:
            # T-037: send the main window's saved settings, exactly as its buttons do. Before this the phone's
            # 開始 sent none, and the service filled in its defaults (70 張, 2.2–4.5 秒) over the person's own.
            try:
                settings = validate_settings(read_settings(self.runtime))
                account = await self.account(ident)
                if command == 'start':
                    from native_ui import detected_product_url   # same rule as the main window and Discord
                    settings['url'] = detected_product_url(account)
                else:
                    settings['url'] = (account.get('config') or {}).get('url') or settings['url']
            except ValueError as error:
                return web.json_response({'error':f'{ident}：{error}'}, status=400)
            payload = {**settings, **payload}
            if command == 'open':
                extra['timeout'] = 190   # opening Chrome and the site can take minutes, as in the main window
        status, body = await self.service('action', payload, **extra)
        if status != 200:
            return web.json_response({'error':body.get('error') or '操作失敗。'}, status=status or 502)
        reply = {'ok':True, 'message':f'{ident} {ACTIONS[command]}：已送出。'}
        if body.get('account'):
            reply['account'] = public_account(body['account'])
        return web.json_response(reply)

    async def account(self, ident):
        """The service's full state for one account ({} if it cannot be read)."""
        status, body = await self.service('state')
        accounts = (body.get('accounts') or []) if status == 200 else []
        if isinstance(accounts, dict):
            accounts = list(accounts.values())
        return next((a for a in accounts if isinstance(a, dict) and a.get('id') == ident), {})

    async def account_url(self, ident):
        return (await self.account(ident)).get('url')

    async def settings(self, request):
        """T-037 phone console: read or save the main window's monitor settings."""
        if request.method == 'GET':
            return web.json_response({'settings':read_settings(self.runtime)})
        data = await request.json()
        try:
            settings = validate_settings(data if isinstance(data, dict) else {})
        except ValueError as error:
            return web.json_response({'error':str(error)}, status=400)
        from notifications import save_json
        save_json(self.runtime / SETTINGS_FILE, settings)
        # Like the main window's 儲存設定: accounts that already have settings get the new ones (keeping
        # each account's own product URL). A running hunt reads them on its next round.
        status, body = await self.service('state')
        accounts = (body.get('accounts') or []) if status == 200 else []
        if isinstance(accounts, dict):
            accounts = list(accounts.values())
        applied, failed = [], []
        for a in accounts[:3]:
            if not isinstance(a, dict) or a.get('id') not in CHROME_PORTS or not a.get('config'):
                continue
            url = (a.get('config') or {}).get('url') or settings['url']
            code, reply = await self.service('action', {**settings, 'url':url, 'id':a['id'], 'action':'config',
                                                        'source':'remote'})
            (applied if code == 200 else failed).append(a['id'] if code == 200 else f"{a['id']}（{reply.get('error') or '失敗'}）")
        message = '已儲存監看設定' + ('，已套用到 ' + '、'.join(applied) if applied else '') + '。'
        if failed:
            message += '未套用：' + '、'.join(failed)
        return web.json_response({'ok':True, 'settings':read_settings(self.runtime), 'message':message})

    async def screen(self, request):
        ident = request.match_info['ident']
        if ident not in CHROME_PORTS:
            raise web.HTTPNotFound()
        url = await self.account_url(ident)
        try:
            async with Tab(self.session, CHROME_PORTS[ident], url) as tab:
                image, challenge = await asyncio.wait_for(tab.snapshot(), timeout=12)
        except (aiohttp.ClientError, TimeoutError, ValueError, KeyError) as e:
            return web.json_response({'error':f'{ident} 畫面讀取失敗：{str(e)[:120] or "逾時"}（Chrome 縮小時可能無法擷取）'}, status=502)
        return web.Response(body=image, content_type='image/jpeg', headers={'X-Kuji-Challenge':'1' if challenge else '0'})

    async def live(self, request):
        """T-034: live view of one account's tab. Binary messages are JPEG frames, text messages are
        {"challenge": bool} or {"end"/"error": text}. One stream per account; a new one replaces the old."""
        ident = request.match_info['ident']
        if ident not in CHROME_PORTS:
            raise web.HTTPNotFound()
        client = web.WebSocketResponse(heartbeat=20, max_msg_size=4096)
        await client.prepare(request)
        old = self.lives.get(ident)
        self.lives[ident] = client
        if old is not None and not old.closed:
            await old.close()
        reader = asyncio.create_task(drain(client))
        try:
            url = await self.account_url(ident)
            async with Tab(self.session, CHROME_PORTS[ident], url) as tab:
                if await tab.stream(client, LIVE_SECONDS):
                    await client.send_json({'end':'即時畫面已播放 5 分鐘，自動暫停；按「看畫面」繼續。'})
        except (aiohttp.ClientError, TimeoutError, ValueError, KeyError) as e:
            if not client.closed:
                await client.send_json({'error':f'{ident} 即時畫面中斷：{str(e)[:120] or "逾時"}'})
        except ConnectionResetError:
            pass
        finally:
            reader.cancel()
            if self.lives.get(ident) is client:
                del self.lives[ident]
            await client.close()
        return client

    async def input(self, request):
        """T-036: one remote input from the phone's operate mode, anywhere on the page:
        {id, kind:'click', x, y} | {id, kind:'scroll', x, y, dy} | {id, kind:'text', text} | {id, kind:'key', key}.
        x, y are 0–1 fractions of the live view; dy is a fraction of the visible height."""
        data = await request.json()
        ident, kind = data.get('id'), data.get('kind')
        if ident not in CHROME_PORTS or kind not in ('click', 'scroll', 'text', 'key'):
            return web.json_response({'error':'不支援的操作。'}, status=400)
        try:
            if kind in ('click', 'scroll'):
                x, y = float(data.get('x')), float(data.get('y'))
                if not (0 <= x <= 1 and 0 <= y <= 1):
                    raise ValueError
            if kind == 'scroll':
                dy = float(data.get('dy'))
                if not -5 <= dy <= 5:
                    raise ValueError
            if kind == 'text':
                text = data.get('text')
                if not isinstance(text, str) or not 0 < len(text) <= INPUT_TEXT_MAX:
                    raise ValueError
            if kind == 'key' and data.get('key') not in INPUT_KEYS:
                raise ValueError
        except (TypeError, ValueError):
            return web.json_response({'error':'操作內容無效。'}, status=400)
        if time.monotonic() - self.last_input.get(ident, 0) < INPUT_GAP_SECONDS:
            return web.json_response({'error':'太快了，請稍候。'}, status=429)
        self.last_input[ident] = time.monotonic()
        url = await self.account_url(ident)
        try:
            async with Tab(self.session, CHROME_PORTS[ident], url) as tab:
                if kind == 'click':
                    await tab.click(x, y)
                elif kind == 'scroll':
                    await tab.scroll(x, y, dy)
                elif kind == 'text':
                    await tab.call('Input.insertText', {'text':text})
                else:
                    await tab.key(data['key'])
        except (aiohttp.ClientError, TimeoutError, ValueError, KeyError) as e:
            return web.json_response({'error':f'{ident} 操作失敗：{str(e)[:120] or "逾時"}'}, status=502)
        self.audit(ident, kind, data)
        return web.json_response({'ok':True})

    def audit(self, ident, kind, data):
        """Append-only record of remote input: time, account and kind. Typed text itself is never stored."""
        entry = {'at':int(time.time() * 1000), 'id':ident, 'kind':kind}
        if kind in ('click', 'scroll'):
            entry.update(x=round(float(data['x']), 3), y=round(float(data['y']), 3))
        if kind == 'text':
            entry['length'] = len(data['text'])
        if kind == 'key':
            entry['key'] = data['key']
        try:
            with (self.runtime / 'remote-input.jsonl').open('a', encoding='utf-8') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        except OSError:
            pass

    async def tap(self, request):
        """The person's own tap on the screenshot, relayed as one click — only on a Cloudflare check page."""
        data = await request.json()
        ident = data.get('id')
        try:
            x, y = float(data.get('x')), float(data.get('y'))
        except (TypeError, ValueError):
            x = y = -1.0
        if ident not in CHROME_PORTS or not (0 <= x <= 1 and 0 <= y <= 1):
            return web.json_response({'error':'點擊位置無效。'}, status=400)
        if time.monotonic() - self.last_tap.get(ident, 0) < TAP_GAP_SECONDS:
            return web.json_response({'error':'點太快了，請等畫面更新後再點。'}, status=429)
        self.last_tap[ident] = time.monotonic()
        url = await self.account_url(ident)
        try:
            async with Tab(self.session, CHROME_PORTS[ident], url) as tab:
                if not await tab.is_challenge():
                    return web.json_response({'error':'這個畫面不是 Cloudflare 驗證，手機面板不會點擊。'}, status=409)
                await tab.click(x, y)
        except (aiohttp.ClientError, TimeoutError, ValueError, KeyError) as e:
            return web.json_response({'error':f'{ident} 點擊失敗：{str(e)[:120] or "逾時"}'}, status=502)
        return web.json_response({'ok':True, 'message':f'{ident} 已點擊；畫面稍後更新。'})

    async def page_reload(self, request):
        """T-038: the person's F5 on the account's Chrome page (Page.reload), re-checked against the service state."""
        data = await request.json()
        ident = data.get('id')
        if ident not in CHROME_PORTS:
            return web.json_response({'error':'帳號無效。'}, status=400)
        if time.monotonic() - self.last_reload.get(ident, 0) < PAGE_RELOAD_GAP_SECONDS:
            return web.json_response({'error':'剛重新整理過，請等頁面載入。'}, status=429)
        account = await self.account(ident)
        reason = page_reload_block(account)
        if reason:
            return web.json_response({'error':f'{ident}：{reason}'}, status=409)
        self.last_reload[ident] = time.monotonic()
        try:
            async with Tab(self.session, CHROME_PORTS[ident], account.get('url')) as tab:
                await tab.call('Page.reload', {'ignoreCache':False})
        except (aiohttp.ClientError, TimeoutError, ValueError, KeyError) as e:
            return web.json_response({'error':f'{ident} 重新整理失敗：{str(e)[:120] or "逾時"}'}, status=502)
        self.audit(ident, 'reload', data)
        return web.json_response({'ok':True, 'message':f'{ident} 已重新整理 Chrome 頁面。'})

    def app(self):
        app = web.Application(middlewares=[self.guard], client_max_size=64 * 1024)
        for path in FILES:
            app.router.add_get(path, self.static)
        app.router.add_get('/api/state', self.state)
        app.router.add_post('/api/action', self.action)
        app.router.add_post('/api/page-reload', self.page_reload)
        app.router.add_get('/api/settings', self.settings)
        app.router.add_post('/api/settings', self.settings)
        app.router.add_get('/api/screen/{ident}', self.screen)
        app.router.add_get('/api/live/{ident}', self.live)
        app.router.add_post('/api/tap', self.tap)
        app.router.add_post('/api/input', self.input)
        return app


async def drain(client):
    """Read (and ignore) what the phone sends, so a closed socket is noticed."""
    async for _ in client:
        pass


def pick_target(targets, url):
    """The account's own website tab: exact URL first, else the first page on the site."""
    pages = [t for t in targets if t.get('type') == 'page' and urlparse(t.get('url', '')).netloc == SITE]
    exact = [t for t in pages if url and t.get('url') == url]
    chosen = (exact or pages or [None])[0]
    if not chosen or not chosen.get('webSocketDebuggerUrl'):
        raise ValueError('找不到此帳號的一番賞分頁')
    if urlparse(chosen['webSocketDebuggerUrl']).hostname not in {'127.0.0.1', 'localhost'}:
        raise ValueError('除錯端點不在本機')
    return chosen


class Tab:
    """One short local CDP connection to an account's website tab. Reads the page and, only for the
    person's tap on a Cloudflare check page, sends one mouse click. Never navigates or runs site scripts."""

    def __init__(self, session, port, url):
        self.session, self.port, self.url = session, port, url
        self.ws, self.next_id = None, 0

    async def __aenter__(self):
        async with self.session.get(f'http://127.0.0.1:{self.port}/json/list', timeout=aiohttp.ClientTimeout(total=5)) as r:
            target = pick_target(await r.json(content_type=None), self.url)
        self.ws = await self.session.ws_connect(target['webSocketDebuggerUrl'], max_msg_size=32 * 1024 * 1024)
        return self

    async def __aexit__(self, *exc):
        await self.ws.close()

    async def call(self, method, params=None):
        self.next_id += 1
        await self.ws.send_json({'id':self.next_id, 'method':method, 'params':params or {}})
        async for message in self.ws:
            if message.type != aiohttp.WSMsgType.TEXT:
                continue
            data = json.loads(message.data)
            if data.get('id') == self.next_id:
                if 'error' in data:
                    raise ValueError(data['error'].get('message', 'CDP error'))
                return data.get('result') or {}
        raise ValueError('Chrome 連線已中斷')

    async def is_challenge(self):
        result = await self.call('Runtime.evaluate', {'expression':BODY_TEXT, 'returnByValue':True})
        return requires_cloudflare_verification(str((result.get('result') or {}).get('value') or ''))

    async def snapshot(self):
        shot = await self.call('Page.captureScreenshot', {'format':'jpeg', 'quality':55, 'captureBeyondViewport':False})
        return base64.b64decode(shot['data']), await self.is_challenge()

    async def stream(self, client, seconds, check=LIVE_CHECK_SECONDS):
        """Forward screencast frames to `client` until it closes or `seconds` pass (returns True then).
        Frames are acknowledged right away, or Chrome stops sending. Only Page.* screencast commands and a
        read of the page text are sent; nothing on the page is changed."""
        def send(method, params=None):
            self.next_id += 1
            return self.next_id, self.ws.send_json({'id':self.next_id, 'method':method, 'params':params or {}})
        _, sent = send('Page.startScreencast', LIVE_FRAME)
        await sent
        deadline = time.monotonic() + seconds
        next_check, check_id = 0.0, None
        try:
            while not client.closed:
                now = time.monotonic()
                if now >= deadline:
                    return True
                if check_id is None and now >= next_check:
                    check_id, sent = send('Runtime.evaluate', {'expression':BODY_TEXT, 'returnByValue':True})
                    await sent
                try:
                    message = await asyncio.wait_for(self.ws.receive(), timeout=1)
                except TimeoutError:
                    continue
                if message.type in (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
                    raise ValueError('Chrome 連線已中斷')
                if message.type != aiohttp.WSMsgType.TEXT:
                    continue
                data = json.loads(message.data)
                if data.get('method') == 'Page.screencastFrame':
                    frame = data['params']
                    _, sent = send('Page.screencastFrameAck', {'sessionId':frame['sessionId']})
                    await sent
                    await client.send_bytes(base64.b64decode(frame['data']))
                elif check_id is not None and data.get('id') == check_id:
                    value = (((data.get('result') or {}).get('result') or {}).get('value')) or ''
                    await client.send_json({'challenge':requires_cloudflare_verification(str(value))})
                    check_id, next_check = None, time.monotonic() + check
            return False
        finally:
            if not self.ws.closed:
                _, sent = send('Page.stopScreencast')
                try:
                    await sent
                except (aiohttp.ClientError, ConnectionResetError):
                    pass

    async def viewport(self):
        view = (await self.call('Page.getLayoutMetrics'))['cssVisualViewport']
        return view['clientWidth'], view['clientHeight']

    async def scroll(self, x, y, dy):
        """One mouse-wheel scroll at (x, y); dy is a fraction of the visible height (positive = down)."""
        w, h = await self.viewport()
        delta = max(-SCROLL_MAX, min(SCROLL_MAX, round(dy * h)))
        await self.call('Input.dispatchMouseEvent', {'type':'mouseWheel', 'x':round(x * w, 1), 'y':round(y * h, 1),
                                                     'deltaX':0, 'deltaY':delta})
        return delta

    async def key(self, name):
        code = INPUT_KEYS[name]
        for kind in ('rawKeyDown', 'keyUp'):
            await self.call('Input.dispatchKeyEvent', {'type':kind, 'key':name, 'code':name,
                                                       'windowsVirtualKeyCode':code, 'nativeVirtualKeyCode':code})
        if name == 'Enter':   # rawKeyDown does not produce the character; Enter also needs its char event
            await self.call('Input.dispatchKeyEvent', {'type':'char', 'text':'\r', 'key':'Enter'})

    async def click(self, x, y):
        """x, y are 0–1 fractions of the screenshot, which covers exactly the visible viewport."""
        view = (await self.call('Page.getLayoutMetrics'))['cssVisualViewport']
        px, py = round(x * view['clientWidth'], 1), round(y * view['clientHeight'], 1)
        await self.call('Input.dispatchMouseEvent', {'type':'mouseMoved', 'x':px, 'y':py})
        await asyncio.sleep(0.08)
        for kind in ('mousePressed', 'mouseReleased'):
            await self.call('Input.dispatchMouseEvent', {'type':kind, 'x':px, 'y':py, 'button':'left', 'clickCount':1})
            await asyncio.sleep(0.06)
        return px, py


async def start(runtime, allowed):
    """Start the panel in the current event loop. Returns a coroutine function that stops it.
    Raises OSError when the port is taken (for example a manually started panel)."""
    session = aiohttp.ClientSession()
    runner = web.AppRunner(RemotePanel(runtime, allowed, session).app())
    try:
        await runner.setup()
        await web.TCPSite(runner, '127.0.0.1', PORT).start()
    except BaseException:
        await runner.cleanup()
        await session.close()
        raise

    async def stop():
        await runner.cleanup()
        await session.close()
    return stop


async def serve(runtime, allowed):
    stop = await start(runtime, allowed)
    try:
        print(f'手機面板：http://127.0.0.1:{PORT}/（請用 tailscale serve 發布到自己的 tailnet）；允許：{", ".join(sorted(allowed))}', flush=True)
        await asyncio.Event().wait()
    finally:
        await stop()


def main(runtime=None):
    parser = argparse.ArgumentParser(description='Kuji Desk Tailscale 手機面板（單獨執行；平常由通知程式自動啟動）')
    parser.add_argument('--runtime', default=runtime or os.environ.get('KUJI_RUNTIME')
                        or str(Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'KujiDesk'))
    parser.add_argument('--allow', action='append', help='允許的 Tailscale 登入名稱；預設為這台電腦登入的帳號')
    args, _ = parser.parse_known_args()
    allowed = args.allow or [tailscale_owner()]
    asyncio.run(serve(Path(args.runtime), allowed))


if __name__ == '__main__':
    main()
