"""T-030: Tailscale phone panel. Offline only: the service and Tailscale are faked."""
import json
import unittest
from unittest.mock import AsyncMock, Mock, patch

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
        self.assertNotIn('events', a)
        self.assertEqual(a['box'], 'BOX-01397')
        self.assertEqual(a['prizes'], [{'label':'A賞', 'remaining':1, 'total':2}])
        self.assertTrue(a['canReload'])

    async def test_only_remote_actions_are_forwarded(self):
        for action in ('open', 'config', 'label', 'restart', 'focus', 'shutdown'):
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
        r = await self.post({'id':'A', 'action':'start'})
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


class TabClick(unittest.IsolatedAsyncioTestCase):
    async def test_click_scales_to_the_visible_viewport(self):
        tab = Tab(None, 19231, BOX)
        tab.call = AsyncMock(side_effect=[{'cssVisualViewport':{'clientWidth':800, 'clientHeight':600}}, {}, {}, {}])
        with patch('remote_panel.asyncio.sleep', AsyncMock()):
            self.assertEqual(await tab.click(0.25, 0.5), (200.0, 300.0))
        kinds = [c.args[1]['type'] for c in tab.call.await_args_list[1:]]
        self.assertEqual(kinds, ['mouseMoved', 'mousePressed', 'mouseReleased'])
        self.assertTrue(all(c.args[0] == 'Input.dispatchMouseEvent' for c in tab.call.await_args_list[1:]))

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
        self.assertEqual(manager.DISCORD_ACTIONS, manager.REMOTE_ACTIONS)   # T-033: one whitelist for both remotes


if __name__ == '__main__':
    unittest.main()
