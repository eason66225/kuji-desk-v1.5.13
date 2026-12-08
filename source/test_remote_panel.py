"""T-030: Tailscale phone panel. Offline only: the service and Tailscale are faked."""
import json
import unittest
from unittest.mock import AsyncMock, Mock, patch

from aiohttp.test_utils import TestClient, TestServer

import remote_panel
from remote_panel import RemotePanel, pick_target, public_account, tailscale_owner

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
        self.panel.service.assert_awaited_once_with('action', {'id':'B', 'action':'inspect'})

    async def test_requeue_needs_single_use_confirmation(self):
        first = await (await self.post({'id':'A', 'action':'requeue'})).json()
        self.assertIn('confirm', first)
        self.panel.service.assert_not_awaited()
        self.assertEqual((await self.post({'id':'A', 'action':'requeue', 'confirm':'wrong'})).status, 400)
        again = await (await self.post({'id':'A', 'action':'requeue'})).json()
        ok = await self.post({'id':'A', 'action':'requeue', 'confirm':again['confirm']})
        self.assertEqual(ok.status, 200)
        self.panel.service.assert_awaited_once_with('action', {'id':'A', 'action':'requeue', 'confirmed':True})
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
        status = {'Self':{'UserID':42}, 'User':{'42':{'LoginName':OWNER}, '7':{'LoginName':'someone@else'}}}
        run = Mock(return_value=Mock(stdout=json.dumps(status).encode()))
        with patch('remote_panel.tailscale_exe', return_value='tailscale'):
            self.assertEqual(tailscale_owner(run), OWNER)
            run.return_value = Mock(stdout=b'{"Self":{}}')
            with self.assertRaises(ValueError):
                tailscale_owner(run)

    def test_actions_match_discord_remote(self):
        import manager
        self.assertEqual(remote_panel.ACTIONS, manager.DISCORD_ACTIONS)


if __name__ == '__main__':
    unittest.main()
