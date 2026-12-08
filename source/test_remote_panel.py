"""T-030: Tailscale phone panel. Offline only: the service and Tailscale are faked."""
import asyncio
import base64
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch

import aiohttp
from aiohttp.test_utils import TestClient, TestServer

import remote_panel
from remote_panel import RemotePanel, Tab, pick_target, public_account, tailscale_identity, tailscale_owner

OWNER = 'owner@github'
BOX = 'https://on-line.1kuji.com/Form/Product/SelectBoxDetail.aspx?pid=p&lbdid=X'
ACCOUNT = {'id':'A', 'label':'甲', 'phase':'waiting', 'phaseLabel':'已確認排隊', 'note':'n', 'queueAhead':4,
           'canInspect':True, 'canRequeue':True, 'canReload':True, 'url':BOX, 'config':{'secret':1},
           'events':['x'], 'target':{'seq':1397, 'id':'X'},
           'inventory':{'remaining':40, 'prizes':[{'label':'A賞', 'remaining':1, 'total':2, 'extra':'y'}]}}


class Panel(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.panel = RemotePanel('unused', [OWNER])
        self.panel.service = AsyncMock(return_value=(200, {'version':'1.5.63', 'accounts':[ACCOUNT], 'ok':True,
                                                            'account':ACCOUNT}))
        self.client = TestClient(TestServer(self.panel.app()))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()

    def me(self, **extra):
        return {'Tailscale-User-Login':OWNER, **extra}

    async def post(self, data, login=OWNER):
        return await self.client.post('/api/action', json=data,
                                      headers={'Tailscale-User-Login':login, 'X-Kuji-Remote':'1'})

    async def test_only_the_owners_tailscale_login(self):
        self.assertEqual((await self.client.get('/api/state')).status, 403)
        self.assertEqual((await self.client.get('/api/state', headers={'Tailscale-User-Login':'other@github'})).status, 403)
        page = await self.client.get('/', headers=self.me())
        self.assertEqual(page.status, 200)
        self.assertIn("frame-ancestors 'none'", page.headers['Content-Security-Policy'])
        self.assertEqual((await self.post({'id':'A', 'action':'inspect'}, login='other@github')).status, 403)
        self.panel.service.assert_not_awaited()

    async def test_pwa_files_are_served_to_the_owner_only(self):
        for path, kind in (('/manifest.webmanifest', 'application/manifest+json'), ('/sw.js', 'text/javascript'),
                           ('/icon-180.png', 'image/png'), ('/icon-512.png', 'image/png'),
                           ('/icon-maskable-512.png', 'image/png')):
            self.assertEqual((await self.client.get(path)).status, 403, path)
            r = await self.client.get(path, headers=self.me())
            self.assertEqual(r.status, 200, path)
            self.assertEqual(r.content_type, kind, path)
        manifest = json.loads(await (await self.client.get('/manifest.webmanifest', headers=self.me())).text())
        self.assertEqual(manifest['display'], 'standalone')
        self.assertTrue(all(i['src'] in remote_panel.FILES for i in manifest['icons']))
        sw = await (await self.client.get('/sw.js', headers=self.me())).text()
        self.assertNotIn("'/api", sw.split('const SHELL')[1].split(';')[0])   # API is never in the cached shell

    async def test_post_needs_panel_header(self):
        r = await self.client.post('/api/action', json={'id':'A', 'action':'inspect'}, headers=self.me())
        self.assertEqual(r.status, 403)
        self.panel.service.assert_not_awaited()

    async def test_state_is_trimmed(self):
        body = await (await self.client.get('/api/state', headers=self.me())).json()
        a = body['accounts'][0]
        self.assertNotIn('url', a)
        self.assertNotIn('config', a)
        self.assertEqual(a['events'], [])   # only well-formed {at, message} records, text only
        self.assertEqual(a['box'], 'BOX-01397')
        self.assertEqual(a['prizes'], [{'label':'A賞', 'remaining':1, 'total':2}])
        self.assertTrue(a['canReload'])

    async def test_only_remote_actions_are_forwarded(self):
        for action in ('restart', 'focus', 'shutdown', 'navigate', 'inventory'):
            self.assertEqual((await self.post({'id':'A', 'action':action})).status, 400)
        self.assertEqual((await self.post({'id':'D', 'action':'inspect'})).status, 400)
        self.panel.service.assert_not_awaited()
        r = await self.post({'id':'B', 'action':'inspect'})
        self.assertEqual(r.status, 200)
        self.panel.service.assert_awaited_once_with('action', {'id':'B', 'action':'inspect', 'source':'remote'})

    async def test_requeue_needs_single_use_confirmation(self):
        first = await (await self.post({'id':'A', 'action':'requeue'})).json()
        self.assertIn('confirm', first)
        self.panel.service.assert_not_awaited()
        self.assertEqual((await self.post({'id':'A', 'action':'requeue', 'confirm':'wrong'})).status, 400)
        again = await (await self.post({'id':'A', 'action':'requeue'})).json()
        ok = await self.post({'id':'A', 'action':'requeue', 'confirm':again['confirm']})
        self.assertEqual(ok.status, 200)
        self.panel.service.assert_awaited_once_with('action', {'id':'A', 'action':'requeue', 'source':'remote', 'confirmed':True})
        reuse = await self.post({'id':'A', 'action':'requeue', 'confirm':again['confirm']})
        self.assertEqual(reuse.status, 400)
        self.assertEqual(self.panel.service.await_count, 1)

    async def test_requeue_confirmation_expires(self):
        first = await (await self.post({'id':'A', 'action':'requeue'})).json()
        with patch('remote_panel.time.monotonic', return_value=10**12):
            r = await self.post({'id':'A', 'action':'requeue', 'confirm':first['confirm']})
        self.assertEqual(r.status, 400)
        self.panel.service.assert_not_awaited()

    async def test_service_error_is_reported(self):
        self.panel.service.return_value = (400, {'error':'請先停止監看'})
        r = await self.post({'id':'A', 'action':'stop'})
        self.assertEqual(r.status, 400)
        self.assertEqual((await r.json())['error'], '請先停止監看')

    async def tap(self, data):
        return await self.client.post('/api/tap', json=data, headers={'Tailscale-User-Login':OWNER, 'X-Kuji-Remote':'1'})

    def fake_tab(self, challenge):
        tab = Mock(is_challenge=AsyncMock(return_value=challenge), click=AsyncMock())
        opened = Mock()
        opened.return_value.__aenter__ = AsyncMock(return_value=tab)
        opened.return_value.__aexit__ = AsyncMock(return_value=False)
        return opened, tab

    async def test_tap_clicks_only_on_a_cloudflare_check(self):
        opened, tab = self.fake_tab(challenge=False)
        with patch('remote_panel.Tab', opened):
            r = await self.tap({'id':'A', 'x':0.5, 'y':0.4})
        self.assertEqual(r.status, 409)
        tab.click.assert_not_awaited()
        self.panel.last_tap.clear()
        opened, tab = self.fake_tab(challenge=True)
        with patch('remote_panel.Tab', opened):
            r = await self.tap({'id':'A', 'x':0.5, 'y':0.4})
        self.assertEqual(r.status, 200)
        tab.click.assert_awaited_once_with(0.5, 0.4)
        self.assertEqual(opened.call_args.args[1:], (remote_panel.CHROME_PORTS['A'], BOX))

    async def test_tap_rejects_bad_input_and_needs_header(self):
        opened, tab = self.fake_tab(challenge=True)
        with patch('remote_panel.Tab', opened):
            for data in ({'id':'D', 'x':0.5, 'y':0.5}, {'id':'A', 'x':1.5, 'y':0.5}, {'id':'A', 'x':-0.1, 'y':0.5},
                         {'id':'A', 'x':'a', 'y':0.5}, {'id':'A'}):
                self.assertEqual((await self.tap(data)).status, 400, data)
            no_header = await self.client.post('/api/tap', json={'id':'A', 'x':0.5, 'y':0.5}, headers=self.me())
            self.assertEqual(no_header.status, 403)
        opened.assert_not_called()

    async def test_tap_is_rate_limited_per_account(self):
        opened, tab = self.fake_tab(challenge=True)
        with patch('remote_panel.Tab', opened):
            self.assertEqual((await self.tap({'id':'A', 'x':0.5, 'y':0.5})).status, 200)
            self.assertEqual((await self.tap({'id':'A', 'x':0.5, 'y':0.5})).status, 429)
            self.assertEqual((await self.tap({'id':'B', 'x':0.5, 'y':0.5})).status, 200)
        self.assertEqual(tab.click.await_count, 2)

    async def test_live_view_needs_the_owner_and_reports_errors(self):
        with self.assertRaises(Exception):
            await self.client.ws_connect('/api/live/A')
        r = await self.client.get('/api/live/D', headers=self.me())
        self.assertEqual(r.status, 404)
        opened = Mock()
        opened.return_value.__aenter__ = AsyncMock(side_effect=aiohttp.ClientError('refused'))
        opened.return_value.__aexit__ = AsyncMock(return_value=False)
        with patch('remote_panel.Tab', opened):
            ws = await self.client.ws_connect('/api/live/A', headers=self.me())
            msg = await ws.receive_json(timeout=5)
            self.assertIn('即時畫面中斷', msg['error'])
            await ws.close()
        self.assertEqual(self.panel.lives, {})

    async def test_live_view_streams_and_a_new_one_replaces_the_old(self):
        started = asyncio.Event()
        async def stream(client, seconds):
            await client.send_bytes(b'jpeg')
            started.set()
            while not client.closed:
                await asyncio.sleep(0.05)
            return False
        tab = Mock(stream=AsyncMock(side_effect=stream))
        opened = Mock()
        opened.return_value.__aenter__ = AsyncMock(return_value=tab)
        opened.return_value.__aexit__ = AsyncMock(return_value=False)
        with patch('remote_panel.Tab', opened):
            first = await self.client.ws_connect('/api/live/A', headers=self.me())
            self.assertEqual((await first.receive(timeout=5)).data, b'jpeg')
            second = await self.client.ws_connect('/api/live/A', headers=self.me())
            self.assertEqual((await second.receive(timeout=5)).data, b'jpeg')
            closed = await first.receive(timeout=5)
            self.assertIn(closed.type, (aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED))
            self.assertEqual(list(self.panel.lives), ['A'])
            await second.close()
            for _ in range(50):
                if not self.panel.lives:
                    break
                await asyncio.sleep(0.05)
        self.assertEqual(self.panel.lives, {})

    async def remote_input(self, data):
        return await self.client.post('/api/input', json=data, headers={'Tailscale-User-Login':OWNER, 'X-Kuji-Remote':'1'})

    async def test_remote_input_relays_click_scroll_text_and_key(self):
        tab = Mock(click=AsyncMock(), scroll=AsyncMock(), call=AsyncMock(), key=AsyncMock())
        opened = Mock()
        opened.return_value.__aenter__ = AsyncMock(return_value=tab)
        opened.return_value.__aexit__ = AsyncMock(return_value=False)
        with tempfile.TemporaryDirectory() as folder:
            self.panel.runtime = Path(folder)
            with patch('remote_panel.Tab', opened), patch('remote_panel.INPUT_GAP_SECONDS', 0):
                for data in ({'id':'A', 'kind':'click', 'x':0.2, 'y':0.9},
                             {'id':'A', 'kind':'scroll', 'x':0.5, 'y':0.5, 'dy':0.6},
                             {'id':'A', 'kind':'text', 'text':'秘密 password'},
                             {'id':'A', 'kind':'key', 'key':'Enter'}):
                    self.assertEqual((await self.remote_input(data)).status, 200, data)
            tab.click.assert_awaited_once_with(0.2, 0.9)          # anywhere, no Cloudflare check needed
            tab.scroll.assert_awaited_once_with(0.5, 0.5, 0.6)
            tab.call.assert_awaited_once_with('Input.insertText', {'text':'秘密 password'})
            tab.key.assert_awaited_once_with('Enter')
            log = (Path(folder) / 'remote-input.jsonl').read_text(encoding='utf-8')
            self.assertEqual([json.loads(l)['kind'] for l in log.splitlines()], ['click', 'scroll', 'text', 'key'])
            self.assertNotIn('password', log)                     # typed text is never stored
            self.assertIn('"length": 11', log)

    async def test_remote_input_rejects_bad_input_header_and_floods(self):
        tab = Mock(click=AsyncMock())
        opened = Mock()
        opened.return_value.__aenter__ = AsyncMock(return_value=tab)
        opened.return_value.__aexit__ = AsyncMock(return_value=False)
        with tempfile.TemporaryDirectory() as folder:
            self.panel.runtime = Path(folder)
            with patch('remote_panel.Tab', opened):
                for data in ({'id':'D', 'kind':'click', 'x':0.5, 'y':0.5}, {'id':'A', 'kind':'eval', 'x':0.5, 'y':0.5},
                             {'id':'A', 'kind':'click', 'x':1.2, 'y':0.5}, {'id':'A', 'kind':'scroll', 'x':0.5, 'y':0.5, 'dy':9},
                             {'id':'A', 'kind':'text', 'text':''}, {'id':'A', 'kind':'text', 'text':'x' * 201},
                             {'id':'A', 'kind':'key', 'key':'F12'}, {'id':'A', 'kind':'text', 'text':7}):
                    self.assertEqual((await self.remote_input(data)).status, 400, data)
                r = await self.client.post('/api/input', json={'id':'A', 'kind':'click', 'x':0.5, 'y':0.5}, headers=self.me())
                self.assertEqual(r.status, 403)
                opened.assert_not_called()
                self.assertEqual((await self.remote_input({'id':'A', 'kind':'click', 'x':0.5, 'y':0.5})).status, 200)
                self.assertEqual((await self.remote_input({'id':'A', 'kind':'click', 'x':0.5, 'y':0.5})).status, 429)
            self.assertEqual(tab.click.await_count, 1)


class FakeCDP:
    """Chrome's side of one tab socket: queued messages in, everything sent is recorded."""
    def __init__(self, messages):
        self.messages, self.sent, self.closed = list(messages), [], False
    async def send_json(self, data):
        self.sent.append(data)
    async def receive(self):
        if self.messages:
            return Mock(type=aiohttp.WSMsgType.TEXT, data=json.dumps(self.messages.pop(0)))
        await asyncio.sleep(10)


class FakePhone:
    def __init__(self, frames_wanted):
        self.frames, self.notes, self.wanted = [], [], frames_wanted
    @property
    def closed(self):
        return len(self.frames) >= self.wanted and bool(self.notes)
    async def send_bytes(self, data):
        self.frames.append(data)
    async def send_json(self, data):
        self.notes.append(data)


class TabStream(unittest.IsolatedAsyncioTestCase):
    async def test_frames_are_acked_forwarded_and_the_screencast_is_stopped(self):
        frame = lambda n: {'method':'Page.screencastFrame', 'params':{'sessionId':n, 'data':base64.b64encode(b'f%d' % n).decode()}}
        tab = Tab(None, 19231, BOX)
        # id 1 = startScreencast, id 2 = the first page-text check
        tab.ws = FakeCDP([frame(1), {'id':2, 'result':{'result':{'value':'請完成以下操作，驗證您是真人。'}}}, frame(2)])
        phone = FakePhone(frames_wanted=2)
        with patch('remote_panel.requires_cloudflare_verification', return_value=True) as check:
            self.assertFalse(await tab.stream(phone, 60))
        self.assertEqual(phone.frames, [b'f1', b'f2'])
        self.assertEqual(phone.notes, [{'challenge':True}])
        check.assert_called_once()
        methods = [m['method'] for m in tab.ws.sent]
        self.assertEqual(methods[0], 'Page.startScreencast')
        self.assertEqual(methods[-1], 'Page.stopScreencast')
        acks = [m['params']['sessionId'] for m in tab.ws.sent if m['method'] == 'Page.screencastFrameAck']
        self.assertEqual(acks, [1, 2])
        self.assertTrue(set(methods) <= {'Page.startScreencast', 'Page.screencastFrameAck', 'Runtime.evaluate',
                                         'Page.stopScreencast'})   # nothing that changes the page

    async def test_stream_ends_by_itself(self):
        tab = Tab(None, 19231, BOX)
        tab.ws = FakeCDP([])
        phone = FakePhone(frames_wanted=99)
        self.assertTrue(await tab.stream(phone, 0))
        self.assertEqual(tab.ws.sent[-1]['method'], 'Page.stopScreencast')


class TabClick(unittest.IsolatedAsyncioTestCase):
    async def test_click_scales_to_the_visible_viewport(self):
        tab = Tab(None, 19231, BOX)
        tab.call = AsyncMock(side_effect=[{'cssVisualViewport':{'clientWidth':800, 'clientHeight':600}}, {}, {}, {}])
        with patch('remote_panel.asyncio.sleep', AsyncMock()):
            self.assertEqual(await tab.click(0.25, 0.5), (200.0, 300.0))
        kinds = [c.args[1]['type'] for c in tab.call.await_args_list[1:]]
        self.assertEqual(kinds, ['mouseMoved', 'mousePressed', 'mouseReleased'])
        self.assertTrue(all(c.args[0] == 'Input.dispatchMouseEvent' for c in tab.call.await_args_list[1:]))

    async def test_scroll_and_keys_use_input_events_only(self):
        tab = Tab(None, 19231, BOX)
        tab.call = AsyncMock(side_effect=[{'cssVisualViewport':{'clientWidth':800, 'clientHeight':600}}, {}])
        self.assertEqual(await tab.scroll(0.5, 0.25, 0.5), 300)
        wheel = tab.call.await_args_list[1].args
        self.assertEqual(wheel[0], 'Input.dispatchMouseEvent')
        self.assertEqual(wheel[1]['type'], 'mouseWheel')
        self.assertEqual((wheel[1]['x'], wheel[1]['y'], wheel[1]['deltaY']), (400.0, 150.0, 300))
        tab.call = AsyncMock(return_value={})
        await tab.key('Enter')
        kinds = [c.args[1]['type'] for c in tab.call.await_args_list]
        self.assertEqual(kinds, ['rawKeyDown', 'keyUp', 'char'])
        self.assertEqual(tab.call.await_args_list[2].args[1]['text'], '\r')
        tab.call = AsyncMock(return_value={})
        await tab.key('Backspace')
        self.assertEqual([c.args[1]['windowsVirtualKeyCode'] for c in tab.call.await_args_list], [8, 8])

    async def test_is_challenge_reads_page_text(self):
        tab = Tab(None, 19231, BOX)
        tab.call = AsyncMock(return_value={'result':{'value':'一般頁面'}})
        self.assertFalse(await tab.is_challenge())
        self.assertEqual(tab.call.await_args.args[0], 'Runtime.evaluate')



class Embedded(unittest.IsolatedAsyncioTestCase):
    async def test_start_serves_and_stop_frees_the_port(self):
        with patch('remote_panel.PORT', 0):   # any free port; start() must not leak on success
            stop = await remote_panel.start('unused', [OWNER])
            await stop()

    async def test_start_cleans_up_when_the_port_is_taken(self):
        with patch('remote_panel.web.TCPSite') as site, patch('remote_panel.aiohttp.ClientSession') as session:
            session.return_value.close = AsyncMock()
            site.return_value.start = AsyncMock(side_effect=OSError(10048, 'in use'))
            with self.assertRaises(OSError):
                await remote_panel.start('unused', [OWNER])
            session.return_value.close.assert_awaited_once()


class Helpers(unittest.TestCase):
    def test_reload_button_only_on_box_page(self):
        for url, expected in ((BOX, True), ('https://on-line.1kuji.com/Form/Product/SelectBox.aspx?pid=p', False),
                              ('https://evil.test/Form/Product/SelectBoxDetail.aspx', False), ('', False)):
            self.assertEqual(public_account({**ACCOUNT, 'url':url})['canReload'], expected, url)
        self.assertFalse(public_account({**ACCOUNT, 'canReload':False})['canReload'])

    def test_pick_target(self):
        ws = 'ws://127.0.0.1:19231/devtools/page/'
        targets = [{'type':'page', 'url':'chrome://newtab/', 'webSocketDebuggerUrl':ws + '0'},
                   {'type':'page', 'url':'https://on-line.1kuji.com/', 'webSocketDebuggerUrl':ws + '1'},
                   {'type':'page', 'url':BOX, 'webSocketDebuggerUrl':ws + '2'},
                   {'type':'service_worker', 'url':BOX, 'webSocketDebuggerUrl':ws + '3'}]
        self.assertEqual(pick_target(targets, BOX)['webSocketDebuggerUrl'], ws + '2')
        self.assertEqual(pick_target(targets, 'https://elsewhere/')['webSocketDebuggerUrl'], ws + '1')
        with self.assertRaises(ValueError):
            pick_target(targets[:1], BOX)
        with self.assertRaises(ValueError):
            pick_target([{**targets[2], 'webSocketDebuggerUrl':'ws://10.0.0.5:9222/x'}], BOX)

    def test_tailscale_owner(self):
        status = {'Self':{'UserID':42, 'DNSName':'suto.example.ts.net.'}, 'User':{'42':{'LoginName':OWNER}, '7':{'LoginName':'someone@else'}}}
        run = Mock(return_value=Mock(stdout=json.dumps(status).encode()))
        with patch('remote_panel.tailscale_exe', return_value='tailscale'):
            self.assertEqual(tailscale_owner(run), OWNER)
            self.assertEqual(tailscale_identity(run), (OWNER, 'https://suto.example.ts.net/'))
            run.return_value = Mock(stdout=b'{"Self":{}}')
            with self.assertRaises(ValueError):
                tailscale_owner(run)

    def test_actions_match_the_service_whitelist(self):
        import manager
        self.assertEqual(remote_panel.ACTIONS, manager.REMOTE_ACTIONS)
        # T-037: the phone console adds open/label/config/reset; Discord keeps its six buttons.
        self.assertEqual(set(manager.REMOTE_ACTIONS) - set(manager.DISCORD_ACTIONS), {'open', 'label', 'config', 'reset'})
        self.assertTrue({'restart', 'navigate', 'inventory', 'focus'}.isdisjoint(manager.REMOTE_ACTIONS))


LIST = 'https://on-line.1kuji.com/Form/Product/SelectBox.aspx?pid=p1&pno=1'
SAVED = {'url':'https://on-line.1kuji.com', 'count':12, 'minSeconds':3.0, 'maxSeconds':6.0, 'entryRefresh':False,
         'autoRefreshInventory':True, 'requeuePrizes':['D'], 'requeueAhead':'30', 'inventorySeconds':'240'}


class Console(unittest.IsolatedAsyncioTestCase):
    """T-037 phone console: settings, start with the saved settings, open, rename, clear a task."""
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.runtime = Path(self.folder.name)
        (self.runtime / 'ui-settings.json').write_text(json.dumps(SAVED), encoding='utf-8')
        self.accounts = [{'id':'A', 'opened':True, 'url':LIST, 'config':{'url':LIST, 'count':70}, 'canReset':True},
                         {'id':'B', 'opened':False, 'url':None, 'config':{}},
                         {'id':'C', 'opened':True, 'url':LIST, 'config':{'url':LIST}}]
        async def service(path, data=None, timeout=45):
            return 200, {'version':'1.5.68', 'accounts':self.accounts, 'ok':True}
        self.panel = RemotePanel(self.runtime, [OWNER])
        self.panel.service = AsyncMock(side_effect=service)
        self.client = TestClient(TestServer(self.panel.app()))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()
        self.folder.cleanup()

    async def post(self, path, data):
        return await self.client.post('/api/' + path, json=data, headers={'Tailscale-User-Login':OWNER, 'X-Kuji-Remote':'1'})

    def sent(self):
        return [c.args[1] for c in self.panel.service.await_args_list if c.args[0] == 'action']

    async def test_start_sends_the_saved_settings_and_the_detected_product(self):
        r = await self.post('action', {'id':'A', 'action':'start'})
        self.assertEqual(r.status, 200)
        [data] = self.sent()
        self.assertEqual((data['id'], data['action'], data['source']), ('A', 'start', 'remote'))
        self.assertEqual((data['count'], data['minSeconds'], data['maxSeconds']), (12, 3.0, 6.0))
        self.assertEqual((data['requeuePrizes'], data['requeueAhead'], data['inventorySeconds']), (['D賞'], 30, 240))   # same label rule as the main window
        self.assertFalse(data['entryRefresh'])
        self.assertEqual(data['url'], LIST)

    async def test_start_without_a_product_is_refused_before_the_service(self):
        r = await self.post('action', {'id':'B', 'action':'start'})
        self.assertEqual(r.status, 400)
        self.assertIn('B：', (await r.json())['error'])
        self.assertEqual(self.sent(), [])

    async def test_start_refuses_broken_saved_settings(self):
        (self.runtime / 'ui-settings.json').write_text(json.dumps({**SAVED, 'minSeconds':9, 'maxSeconds':3}), encoding='utf-8')
        self.assertEqual((await self.post('action', {'id':'A', 'action':'start'})).status, 400)
        self.assertEqual(self.sent(), [])

    async def test_open_keeps_the_accounts_url_and_waits_longer(self):
        r = await self.post('action', {'id':'B', 'action':'open'})
        self.assertEqual(r.status, 200)
        call = [c for c in self.panel.service.await_args_list if c.args[0] == 'action'][0]
        self.assertEqual(call.args[1]['url'], 'https://on-line.1kuji.com')
        self.assertEqual(call.kwargs['timeout'], 190)

    async def test_rename_is_trimmed_and_not_empty(self):
        self.assertEqual((await self.post('action', {'id':'A', 'action':'label', 'label':'  '})).status, 400)
        self.assertEqual((await self.post('action', {'id':'A', 'action':'label', 'label':'x' * 40})).status, 200)
        self.assertEqual(self.sent(), [{'id':'A', 'action':'label', 'source':'remote', 'label':'x' * 24}])

    async def test_reset_needs_its_own_confirmation(self):
        requeue = await (await self.post('action', {'id':'A', 'action':'requeue'})).json()
        self.assertEqual((await self.post('action', {'id':'A', 'action':'reset', 'confirm':requeue['confirm']})).status, 400)
        first = await (await self.post('action', {'id':'A', 'action':'reset'})).json()
        self.assertIn('不會替你退出網站隊伍', first['message'])
        self.assertEqual(self.sent(), [])
        ok = await self.post('action', {'id':'A', 'action':'reset', 'confirm':first['confirm']})
        self.assertEqual(ok.status, 200)
        self.assertEqual(self.sent(), [{'id':'A', 'action':'reset', 'source':'remote', 'confirmed':True}])

    async def test_settings_are_read_with_defaults(self):
        (self.runtime / 'ui-settings.json').unlink()
        r = await self.client.get('/api/settings', headers={'Tailscale-User-Login':OWNER})
        self.assertEqual((await r.json())['settings'], remote_panel.SETTINGS_DEFAULTS)
        self.assertEqual((await self.client.get('/api/settings')).status, 403)

    async def test_saving_settings_validates_writes_and_applies(self):
        bad = await self.post('settings', {**SAVED, 'count':0})
        self.assertEqual(bad.status, 400)
        self.assertEqual(self.sent(), [])
        r = await self.post('settings', {**SAVED, 'count':'20', 'requeuePrizes':'A, B', 'requeueAhead':''})
        self.assertEqual(r.status, 200)
        saved = json.loads((self.runtime / 'ui-settings.json').read_text(encoding='utf-8'))
        self.assertEqual((saved['count'], saved['requeuePrizes'], saved['requeueAhead']), (20, ['A賞', 'B賞'], None))
        sent = self.sent()
        self.assertEqual([d['id'] for d in sent], ['A', 'C'])   # B has no settings yet, as in the main window
        self.assertTrue(all(d['action'] == 'config' and d['url'] == LIST and d['count'] == 20 for d in sent))
        self.assertIn('A、C', (await r.json())['message'])

    async def test_settings_post_needs_the_panel_header(self):
        r = await self.client.post('/api/settings', json=SAVED, headers={'Tailscale-User-Login':OWNER})
        self.assertEqual(r.status, 403)


class PhoneF5(unittest.IsolatedAsyncioTestCase):
    """T-038: F5 the account's Chrome page from the phone, any page, only while the account has no task."""
    def test_rules(self):
        from remote_panel import page_reload_block
        ok = {'opened':True, 'phase':'idle', 'url':'https://on-line.1kuji.com/'}
        self.assertIsNone(page_reload_block(ok))
        self.assertIsNone(page_reload_block({**ok, 'phase':'closed', 'url':'https://example.com/x'}))
        for bad in ({**ok, 'opened':False}, {**ok, 'phase':'watching'}, {**ok, 'phase':'waiting'}, {**ok, 'phase':'ready'},
                    {**ok, 'phase':'uncertain'}, {**ok, 'url':'https://on-line.1kuji.com/Form/Order/CartAndShipping.aspx'},
                    {**ok, 'url':'chrome://settings'}, {**ok, 'url':None}):
            with self.subTest(bad=bad):
                self.assertIsNotNone(page_reload_block(bad))

    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.accounts = [{'id':'A', 'opened':True, 'phase':'idle', 'url':LIST},
                         {'id':'B', 'opened':True, 'phase':'waiting', 'url':BOX}]
        self.panel = RemotePanel(Path(self.folder.name), [OWNER])
        self.panel.service = AsyncMock(return_value=(200, {'accounts':self.accounts}))
        self.client = TestClient(TestServer(self.panel.app()))
        await self.client.start_server()

    async def asyncTearDown(self):
        await self.client.close()
        self.folder.cleanup()

    async def post(self, data, header=True):
        headers = {'Tailscale-User-Login':OWNER, **({'X-Kuji-Remote':'1'} if header else {})}
        return await self.client.post('/api/page-reload', json=data, headers=headers)

    def fake_tab(self):
        tab = Mock(call=AsyncMock(return_value={}))
        opened = Mock()
        opened.return_value.__aenter__ = AsyncMock(return_value=tab)
        opened.return_value.__aexit__ = AsyncMock(return_value=False)
        return opened, tab

    async def test_reload_only_when_allowed_once_per_gap_and_audited(self):
        opened, tab = self.fake_tab()
        with patch('remote_panel.Tab', opened):
            self.assertEqual((await self.post({'id':'A'}, header=False)).status, 403)
            self.assertEqual((await self.post({'id':'B'})).status, 409)
            self.assertEqual((await self.post({'id':'D'})).status, 400)
            tab.call.assert_not_awaited()
            r = await self.post({'id':'A'})
            self.assertEqual(r.status, 200)
            self.assertEqual((await self.post({'id':'A'})).status, 429)
        tab.call.assert_awaited_once_with('Page.reload', {'ignoreCache':False})
        self.assertEqual(opened.call_args.args[1:], (remote_panel.CHROME_PORTS['A'], LIST))
        log = (Path(self.folder.name) / 'remote-input.jsonl').read_text(encoding='utf-8').splitlines()
        self.assertEqual([json.loads(line)['kind'] for line in log], ['reload'])

    async def test_state_flags_the_button(self):
        body = await (await self.client.get('/api/state', headers={'Tailscale-User-Login':OWNER})).json()
        self.assertEqual([a['canPageReload'] for a in body['accounts']], [True, False])


class ServiceWhitelist(unittest.IsolatedAsyncioTestCase):
    async def test_phone_source_may_rename_but_not_restart(self):
        import manager
        from manager import Manager, create_app
        with tempfile.TemporaryDirectory() as folder:
            m = Manager(Path(folder))
            a = m.accounts['A']
            headers = {'Host':'127.0.0.1:18766', 'Authorization':'Bearer ' + m.token}
            async with TestClient(TestServer(create_app(m)), headers=headers) as client:
                for action in ('restart', 'navigate', 'inventory', 'focus'):
                    r = await client.post('/api/action', json={'id':'A', 'action':action, 'source':'remote', 'confirmed':True})
                    self.assertEqual(r.status, 400, action)
                r = await client.post('/api/action', json={'id':'A', 'action':'label', 'label':'甲帳', 'source':'remote'})
                self.assertEqual(r.status, 200)
                r = await client.post('/api/action', json={'id':'A', 'action':'label', 'label':'乙', 'source':'discord'})
                self.assertEqual(r.status, 400)
            self.assertEqual(a.label, '甲帳')
            self.assertIn('收到手機面板遙控：改名', [e['message'] for e in a.events])


if __name__ == '__main__':
    unittest.main()
