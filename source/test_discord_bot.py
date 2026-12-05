"""Offline tests for the Discord bot remote (T-025). No network: Discord and the local API are fakes."""
import asyncio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch

import aiohttp
from aiohttp.test_utils import TestClient, TestServer

try:
    import tkinter  # noqa: F401
except ModuleNotFoundError:  # Headless CI without Tk.
    import sys
    stub = Mock()
    sys.modules.update({'tkinter':stub, 'tkinter.messagebox':stub.messagebox,
                        'tkinter.simpledialog':stub.simpledialog, 'tkinter.ttk':stub.ttk})

import discord_bot
from discord_bot import BotConfigError, DiscordBot, bot_config, control_message
import manager
from manager import Manager, create_app
from notifications import Notifier

TOKEN = 'M' * 24 + '.' + 'G' * 6 + '.' + 'x' * 38
CHANNEL, OWNER, STRANGER = '123456789012345678', '234567890123456789', '345678901234567890'
SETTINGS = {'bot_enabled':True, 'bot_token':TOKEN, 'bot_channel_id':CHANNEL, 'bot_owner_id':OWNER}
ACCOUNT = {'id':'A', 'label':'主帳', 'phase':'waiting', 'phaseLabel':'排隊中', 'opened':True,
           'target':{'id':'X', 'seq':338}, 'queueAhead':4, 'inventory':{'remaining':70},
           'canInspect':True, 'canStart':False, 'canStop':False, 'canRequeue':True,
           'config':{'count':1, 'minSeconds':5, 'maxSeconds':8}}


def click(custom_id, user=OWNER, channel=CHANNEL):
    return {'type':3, 'id':'1', 'token':'t', 'channel_id':channel,
            'member':{'user':{'id':user}}, 'data':{'custom_id':custom_id}}


class FakeNotifier:
    def __init__(self, runtime):
        self.runtime = Path(runtime)
        self.stop = False
        self.accounts = [ACCOUNT]
        self.status = {}
        self.local_api = AsyncMock(return_value=(200, {'ok':True}))
        self.value = dict(SETTINGS)

    def report(self, **values):
        self.status.update(values)

    def settings(self):
        return self.value

    def bot_signature(self):
        return json.dumps(bot_config(self.value), sort_keys=True)

    def save(self, path, value):
        Path(path).write_text(json.dumps(value), encoding='utf-8')


class BotTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.notifier = FakeNotifier(self.folder.name)
        self.bot = DiscordBot(self.notifier)
        self.bot.config = bot_config(SETTINGS)

    async def asyncTearDown(self):
        self.folder.cleanup()

    def test_config_validation(self):
        self.assertIsNone(bot_config({}))
        self.assertIsNone(bot_config({**SETTINGS, 'bot_enabled':False}))
        self.assertEqual(bot_config(SETTINGS), {'token':TOKEN, 'channel':CHANNEL, 'owner':OWNER})
        for key, bad in (('bot_token', 'short'), ('bot_token', TOKEN+' x'), ('bot_channel_id', 'abc'),
                         ('bot_owner_id', '12'), ('bot_owner_id', '')):
            with self.subTest(key=key, bad=bad), self.assertRaises(BotConfigError):
                bot_config({**SETTINGS, key:bad})

    def test_invite_url_comes_from_token_with_minimum_permissions(self):
        import base64
        head = base64.urlsafe_b64encode(b'123456789012345678').decode().rstrip('=')
        token = head + '.' + 'G' * 6 + '.' + 'x' * 38
        url = discord_bot.invite_url('  ' + token + '  ')
        self.assertEqual(url, 'https://discord.com/oauth2/authorize?client_id=123456789012345678&scope=bot&permissions=3072')
        for bad in ('', 'short', TOKEN):   # TOKEN's first part is not a numeric ID.
            with self.subTest(bad=bad), self.assertRaises(BotConfigError):
                discord_bot.invite_url(bad)

    def test_control_message_shows_cards_and_only_available_buttons(self):
        accounts = [dict(ACCOUNT, id=i, label='很長的*帳號*名稱'*10, note='備註'*100) for i in 'ABC']
        message = control_message(accounts)
        self.assertLessEqual(len(message['content']), 2000)
        self.assertLessEqual(len(message['components']), 5)
        self.assertEqual(message['allowed_mentions'], {'parse':[]})
        self.assertEqual(len(message['embeds']), 3)
        card = message['embeds'][0]
        self.assertTrue(card['title'].startswith('A · '))
        self.assertIn('BOX-00338', card['description'])
        self.assertIn('前方 4 人', card['description'])
        self.assertIn('\\*', card['title'])  # Names cannot turn into Discord formatting.
        self.assertLessEqual(sum(len(e['title'])+len(e['description']) for e in message['embeds']), 6000)
        for row in message['components']:
            self.assertTrue(0 < len(row['components']) <= 5)
            for button in row['components']:
                self.assertLessEqual(len(button['label']), 80)
        first = [(b['custom_id'], b['label']) for b in message['components'][0]['components']]
        self.assertEqual(first, [('kd:inspect:A', 'A 查看'), ('kd:requeue:A', 'A 離箱')])  # Disabled ones hidden.
        self.assertEqual(message['components'][-1]['components'][0]['custom_id'], 'kd:refresh')
        idle = control_message([dict(ACCOUNT, canInspect=False, canRequeue=False)])
        self.assertEqual(len(idle['components']), 1)  # No empty row; refresh only.

    async def test_only_owner_in_control_channel_may_press(self):
        for interaction in (click('kd:inspect:A', user=STRANGER), click('kd:inspect:A', channel='999999999999999999')):
            callback, follow = await self.bot.handle(interaction, [ACCOUNT])
            self.assertIsNone(follow)
            self.assertEqual(callback['data']['flags'], discord_bot.EPHEMERAL)
            self.assertIn('沒有操作', callback['data']['content'])
        self.notifier.local_api.assert_not_awaited()
        self.assertIn('bot_last_rejected', self.notifier.status)

    async def test_unknown_or_forged_buttons_do_nothing(self):
        for custom_id in ('kd:restart:A', 'kd:inspect:Z', 'other', 'kd:open:A', 'kd:confirm:A:forged'):
            callback, follow = await self.bot.handle(click(custom_id), [ACCOUNT])
            self.assertIsNone(follow, custom_id)
        self.notifier.local_api.assert_not_awaited()

    async def test_requeue_needs_one_time_confirmation(self):
        callback, follow = await self.bot.handle(click('kd:requeue:A'), [ACCOUNT])
        self.assertIsNone(follow)
        self.assertEqual(callback['data']['flags'], discord_bot.EPHEMERAL)
        confirm = callback['data']['components'][0]['components'][0]['custom_id']
        self.assertTrue(confirm.startswith('kd:confirm:A:'))
        callback, follow = await self.bot.handle(click(confirm), [ACCOUNT])
        self.assertEqual(callback['type'], discord_bot.UPDATE)
        text = await follow
        self.assertIn('已送出', text)
        self.notifier.local_api.assert_awaited_once_with('action',
            {'id':'A', 'action':'requeue', 'source':'discord', 'confirmed':True})
        callback, follow = await self.bot.handle(click(confirm), [ACCOUNT])  # Reused.
        self.assertIsNone(follow)
        self.assertIn('已失效', callback['data']['content'])
        self.notifier.local_api.assert_awaited_once()

    async def test_requeue_confirmation_expires_and_cancel_sends_nothing(self):
        callback, _ = await self.bot.handle(click('kd:requeue:A'), [ACCOUNT])
        confirm = callback['data']['components'][0]['components'][0]['custom_id']
        nonce = confirm.rsplit(':', 1)[1]
        self.bot.pending[nonce] = ('A', 0)  # Expired.
        callback, follow = await self.bot.handle(click(confirm), [ACCOUNT])
        self.assertIsNone(follow)
        callback, _ = await self.bot.handle(click('kd:requeue:A'), [ACCOUNT])
        cancel = callback['data']['components'][0]['components'][1]['custom_id']
        callback, follow = await self.bot.handle(click(cancel), [ACCOUNT])
        self.assertIsNone(follow)
        self.assertIn('已取消', callback['data']['content'])
        self.notifier.local_api.assert_not_awaited()

    async def test_start_uses_saved_config_and_detected_url(self):
        with patch('native_ui.detected_product_url', return_value='https://on-line.1kuji.com/x?pid=p') as url:
            callback, follow = await self.bot.handle(click('kd:start:A'), [ACCOUNT])
            self.assertEqual(callback['type'], discord_bot.DEFERRED)
            await follow
        url.assert_called_once_with(ACCOUNT)
        self.notifier.local_api.assert_awaited_once_with('action', {
            **ACCOUNT['config'], 'url':'https://on-line.1kuji.com/x?pid=p',
            'id':'A', 'action':'start', 'source':'discord'})

    async def test_start_without_detected_product_reports_and_sends_nothing(self):
        with patch('native_ui.detected_product_url', side_effect=ValueError('請先開啟此帳號的 Chrome 並選擇商品。')):
            _, follow = await self.bot.handle(click('kd:start:A'), [ACCOUNT])
            text = await follow
        self.assertIn('請先開啟', text)
        self.notifier.local_api.assert_not_awaited()

    async def test_local_api_error_is_shown(self):
        self.notifier.local_api.return_value = (400, {'error':'離箱流程仍在處理'})
        _, follow = await self.bot.handle(click('kd:inspect:A'), [ACCOUNT])
        self.assertIn('離箱流程仍在處理', await follow)

    async def test_odds_rereads_box_and_shows_rates(self):
        prizes = [{'label':'A賞', 'remaining':1, 'total':2}, {'label':'B賞', 'remaining':3, 'total':4}]
        account = dict(ACCOUNT, canRefresh=True, inventory={'remaining':40, 'prizes':prizes, 'readAt':1})
        message = control_message([account])
        self.assertIn('kd:odds:A', [b['custom_id'] for b in message['components'][0]['components']])
        fresh = {'remaining':4, 'prizes':prizes, 'readAt':2}
        self.notifier.local_api.return_value = (200, {'ok':True, 'account':{'inventory':fresh}})
        callback, follow = await self.bot.handle(click('kd:odds:A'), [account])
        self.assertEqual(callback['type'], discord_bot.DEFERRED)
        self.assertEqual(callback['data']['flags'], discord_bot.EPHEMERAL)
        text = await follow
        self.notifier.local_api.assert_awaited_once_with('action', {'id':'A', 'action':'api_inventory', 'source':'discord'})
        self.assertIn('剛讀取', text)
        self.assertIn('25.0%', text)   # 1 of 4 remaining.
        self.assertIn('75.0%', text)
        self.assertIn('1／2', text)

    async def test_odds_without_reread_uses_last_data_and_says_so(self):
        prizes = [{'label':'A賞', 'remaining':2, 'total':2}]
        account = dict(ACCOUNT, inventory={'remaining':8, 'prizes':prizes, 'readAt':1796450000000})
        _, follow = await self.bot.handle(click('kd:odds:A'), [account])
        text = await follow
        self.notifier.local_api.assert_not_awaited()
        self.assertIn('25.0%', text)
        self.assertIn('上次資料', text)
        _, follow = await self.bot.handle(click('kd:odds:A'), [dict(ACCOUNT, inventory={})])
        self.assertIn('還沒有', await follow)

    async def test_summon_and_status_loop_never_post_two_panels(self):
        # Seen live (1.5.54): /遙控 while the 1 s status loop ran left two control messages.
        self.bot.ready.set()
        self.bot.session = object()
        self.bot.message_id = 'old'
        calls = []
        async def rest(session, method, path, payload=None, auth=True, files=None):
            calls.append(method)
            await asyncio.sleep(0.01)   # Discord round trip; lets the other task run.
            return (200, {'id':'new%d' % len(calls)}) if method == 'POST' else (200, {})
        self.bot.rest = rest
        _, follow = await self.bot.handle(dict(click(''), type=2, data={'name':'remote'}), [ACCOUNT])
        await asyncio.gather(follow, self.bot.update_status(None, [dict(ACCOUNT, queueAhead=3)]),
                             self.bot.update_status(None, [dict(ACCOUNT, queueAhead=2)], force=True))
        self.assertEqual(calls.count('POST'), 1)
        self.assertEqual(calls.count('DELETE'), 1)

    async def test_summon_command_reposts_panel_and_deletes_old(self):
        command = dict(click(''), type=2, data={'name':'remote'})
        self.bot.ready.set()
        self.bot.session = object()
        self.bot.message_id = 'old'
        calls = []
        async def rest(session, method, path, payload=None, auth=True, files=None):
            calls.append((method, path))
            return (200, {'id':'new'}) if method == 'POST' else (204, {})
        self.bot.rest = rest
        callback, follow = await self.bot.handle(command, [ACCOUNT])
        self.assertEqual(callback['type'], discord_bot.DEFERRED)
        self.assertIn('最下方', await follow)
        self.assertEqual(calls, [('POST', f'/channels/{CHANNEL}/messages'), ('DELETE', f'/channels/{CHANNEL}/messages/old')])
        self.assertEqual(self.bot.message_id, 'new')
        stranger = dict(command, member={'user':{'id':STRANGER}})
        callback, follow = await self.bot.handle(stranger, [ACCOUNT])
        self.assertIsNone(follow)
        callback, follow = await self.bot.handle(dict(command, data={'name':'other'}), [ACCOUNT])
        self.assertIsNone(follow)


class FakeWS:
    def __init__(self, packets, close_code):
        self.packets, self.close_code, self.sent = list(packets), close_code, []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        pass

    async def receive_json(self, timeout=None):
        return self.packets.pop(0)

    async def send_json(self, value):
        self.sent.append(value)

    async def receive(self, timeout=None):
        await asyncio.sleep(0)
        if self.packets:
            return Mock(type=aiohttp.WSMsgType.TEXT, data=json.dumps(self.packets.pop(0)))
        return Mock(type=aiohttp.WSMsgType.CLOSE, data=self.close_code)


class GatewayTests(unittest.IsolatedAsyncioTestCase):
    async def test_identify_ready_interaction_and_bad_token(self):
        with tempfile.TemporaryDirectory() as folder:
            notifier = FakeNotifier(folder)
            bot = DiscordBot(notifier)
            bot.respond = AsyncMock()
            bot.register_command = AsyncMock()
            ws = FakeWS([{'op':10, 'd':{'heartbeat_interval':41250}},
                         {'op':0, 's':1, 't':'READY', 'd':{'application':{'id':'777'}}},
                         {'op':0, 's':2, 't':'INTERACTION_CREATE', 'd':click('kd:inspect:A')}], 4004)
            session = Mock(ws_connect=Mock(return_value=ws))
            with self.assertRaises(BotConfigError):
                await bot.connect_once(session, bot_config(SETTINGS))
            identify = ws.sent[0]
            self.assertEqual(identify['op'], 2)
            self.assertEqual(identify['d']['intents'], 0)
            self.assertEqual(bot.application_id, '777')
            self.assertFalse(bot.ready.is_set())  # Cleared when the connection ends.
            for _ in range(3):
                await asyncio.sleep(0)
            bot.respond.assert_awaited_once()
            bot.register_command.assert_awaited_once_with(session)  # /遙控 registered after READY.

    async def test_changed_settings_reconnect(self):
        with tempfile.TemporaryDirectory() as folder:
            notifier = FakeNotifier(folder)
            bot = DiscordBot(notifier)
            ws = FakeWS([{'op':10, 'd':{'heartbeat_interval':41250}}], 1000)
            notifier.value = {**SETTINGS, 'bot_channel_id':'111111111111111111'}
            await bot.connect_once(Mock(ws_connect=Mock(return_value=ws)), bot_config(SETTINGS))  # Returns, no raise.


class NotifierTests(unittest.TestCase):
    def test_old_notifier_exits_on_version_change(self):
        with tempfile.TemporaryDirectory() as folder:
            worker = Notifier(folder)
            self.assertTrue(worker.outdated({'version':'0.0.1'}))
            self.assertFalse(worker.outdated({'version':manager.VERSION}))
            self.assertFalse(worker.outdated({}))


class ManagerWhitelistTests(unittest.IsolatedAsyncioTestCase):
    async def test_discord_source_only_allows_four_buttons_and_logs(self):
        with tempfile.TemporaryDirectory() as folder:
            m = Manager(Path(folder))
            a = m.accounts['A']
            a.inspect_current = AsyncMock()
            headers = {'Host':'127.0.0.1:18766', 'Authorization':'Bearer '+m.token}
            async with TestClient(TestServer(create_app(m)), headers=headers) as client:
                for action in ('restart', 'reset', 'open', 'config', 'label', 'navigate', 'inventory'):
                    response = await client.post('/api/action', json={'id':'A', 'action':action,
                                                                      'source':'discord', 'confirmed':True})
                    self.assertEqual(response.status, 400, action)
                    self.assertIn('Discord', (await response.json())['error'])
                response = await client.post('/api/action', json={'id':'A', 'action':'inspect', 'source':'discord'})
                self.assertEqual(response.status, 200)
            a.inspect_current.assert_awaited_once()
            self.assertEqual([e['message'] for e in a.events if 'Discord' in e['message']], ['收到 Discord 遙控：重新查看'])


class ReloadButtonTests(unittest.IsolatedAsyncioTestCase):
    """1.5.58: 重整 = the main window's F5 page reload, only for a box page."""
    BOX = 'https://on-line.1kuji.com/Form/Product/SelectBoxDetail.aspx?pid=p&amp;lbdid=94C35B3D5257C400'

    async def test_reload_button_only_on_box_page_and_reaches_local_reload(self):
        on_box = dict(ACCOUNT, canRefresh=True, canReload=True, url=self.BOX)
        ids = [b['custom_id'] for b in control_message([on_box])['components'][0]['components']]
        self.assertIn('kd:reload:A', ids)
        for other in (dict(on_box, url=self.BOX.replace('SelectBoxDetail', 'SelectBox')), dict(on_box, canReload=False)):
            ids = [b['custom_id'] for row in control_message([other])['components'] for b in row['components']]
            self.assertNotIn('kd:reload:A', ids)
        busy = dict(on_box, canStart=True, canStop=True)   # Never more than Discord's five per row.
        paused = dict(on_box, canRefresh=False)              # Cloudflare hides 配率 but keeps 重整.
        self.assertIn('kd:reload:A', [b['custom_id'] for b in control_message([paused])['components'][0]['components']])
        styles = {b['style'] for row in control_message([busy, dict(busy, id='B')])['components'] for b in row['components']}
        self.assertNotIn(2, styles)                           # No grey buttons.
        self.assertLessEqual(len(control_message([busy])['components'][0]['components']), 5)
        with tempfile.TemporaryDirectory() as folder:
            notifier = FakeNotifier(folder)
            bot = DiscordBot(notifier)
            bot.config = bot_config(SETTINGS)
            callback, follow = await bot.handle(click('kd:reload:A'), [on_box])
            self.assertEqual(callback['type'], discord_bot.DEFERRED)
            text = await follow
            notifier.local_api.assert_awaited_once_with('action', {'id':'A', 'action':'reload', 'source':'discord'})
            self.assertIn('重整頁面', text)

    async def test_manager_accepts_discord_reload_as_f5_only(self):
        with tempfile.TemporaryDirectory() as folder:
            m = Manager(Path(folder))
            a = m.accounts['A']
            a.refresh_inventory = AsyncMock()
            a.query_inventory_api = AsyncMock()
            a.reload_allowed = Mock(return_value=False)
            headers = {'Host':'127.0.0.1:18766', 'Authorization':'Bearer '+m.token}
            async with TestClient(TestServer(create_app(m)), headers=headers) as client:
                response = await client.post('/api/action', json={'id':'A', 'action':'reload', 'source':'discord'})
                self.assertEqual(response.status, 400)           # Turn page or mid-operation: refused.
                a.refresh_inventory.assert_not_awaited()
                a.reload_allowed.return_value = True
                response = await client.post('/api/action', json={'id':'A', 'action':'reload', 'source':'discord'})
                self.assertEqual(response.status, 200)
                a.refresh_inventory.side_effect = manager.CloudflarePaused('仍需驗證')
                response = await client.post('/api/action', json={'id':'A', 'action':'reload', 'source':'discord'})
                self.assertEqual(response.status, 200)           # Reloaded; the Cloudflare watch carries on.
            self.assertEqual(a.refresh_inventory.await_count, 2)
            self.assertIn('已重整頁面，Cloudflare 驗證仍在；通過後會自動接續', [e['message'] for e in a.events])
            a.query_inventory_api.assert_not_awaited()
            self.assertIn('收到 Discord 遙控：重整頁面', [e['message'] for e in a.events])

    def test_reload_allowed_only_where_the_site_permits(self):
        with tempfile.TemporaryDirectory() as folder:
            a = Manager(Path(folder)).accounts['A']
            box = self.BOX.replace('&amp;', '&')
            a.page = Mock(url=box, is_closed=Mock(return_value=False))
            for phase, expected in (('waiting', True), ('idle', True), ('ready', False), ('opening', False),
                                    ('leaving', False), ('submitting', False)):
                a.phase = phase
                self.assertEqual(a.reload_allowed(), expected, phase)
            a.phase, a.cloudflare_paused = 'uncertain', True
            a.cloudflare_task = Mock(done=Mock(return_value=False))   # Paused from watching/queueing.
            self.assertTrue(a.reload_allowed())
            a.cloudflare_task = None                                     # Paused on a turn page: no watch.
            self.assertFalse(a.reload_allowed())
            a.cloudflare_paused, a.phase = False, 'waiting'
            a.page.url = box.replace('SelectBoxDetail', 'SelectBox')
            self.assertFalse(a.reload_allowed())


class PanelLayoutTests(unittest.IsolatedAsyncioTestCase):
    """1.5.60: equal-width cards and a panel that stays the channel's last message."""
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.notifier = FakeNotifier(self.folder.name)
        self.bot = DiscordBot(self.notifier)
        self.bot.config = bot_config(SETTINGS)
        self.bot.ready.set()
        self.calls = []

    async def asyncTearDown(self):
        self.folder.cleanup()

    def fake(self, replies):
        async def rest(session, method, path, payload=None, auth=True, files=None):
            self.calls.append((method, path, bool(files), [e.get('image') for e in (payload or {}).get('embeds', [])]))
            return replies.get(method, (200, {}))
        self.bot.rest = rest

    def test_every_card_carries_the_same_width_strip(self):
        message = control_message([dict(ACCOUNT, id=i) for i in 'ABC'])
        self.assertEqual({e['image']['url'] for e in message['embeds']}, {'attachment://kd-width.png'})
        png = discord_bot.SPACER
        self.assertTrue(png.startswith(b'\x89PNG'))
        self.assertEqual(int.from_bytes(png[16:20], 'big'), 400)   # 400 px wide
        self.assertEqual(int.from_bytes(png[20:24], 'big'), 1)     # 1 px tall

    async def test_post_and_edit_upload_the_strip_and_fall_back_without_it(self):
        self.fake({'POST':(200, {'id':'111'})})
        await self.bot.update_status(None, [ACCOUNT], force=True)
        self.assertEqual(self.calls[0][:3], ('POST', f'/channels/{CHANNEL}/messages', True))
        self.assertEqual(self.bot.message_id, '111')
        self.calls.clear()
        self.fake({'PATCH':(400, {})})
        await self.bot.publish(None, [dict(ACCOUNT, queueAhead=1)], force=True)
        self.assertEqual([c[:3] for c in self.calls], [('PATCH', f'/channels/{CHANNEL}/messages/111', True),
                                                       ('PATCH', f'/channels/{CHANNEL}/messages/111', False)])
        self.assertEqual(self.calls[1][3], [None])   # Retried without the strip.

    async def test_newer_message_moves_panel_to_bottom(self):
        self.bot.message_id = '1000'
        self.fake({'GET':(200, {'last_message_id':'1001'}), 'POST':(200, {'id':'1002'}), 'DELETE':(204, {})})
        await self.bot.update_status(None, [ACCOUNT])
        self.assertEqual([c[0] for c in self.calls], ['GET', 'POST', 'DELETE'])
        self.assertEqual(self.calls[2][1], f'/channels/{CHANNEL}/messages/1000')
        self.assertEqual(self.bot.message_id, '1002')
        self.calls.clear()
        await self.bot.update_status(None, [ACCOUNT])   # Within 10 s: no second check.
        self.assertNotIn('GET', [c[0] for c in self.calls])

    async def test_panel_already_last_or_unknown_ids_stay_put(self):
        for latest in ('1000', '999', None, 'abc'):
            with self.subTest(latest=latest):
                self.calls.clear()
                self.bot.message_id, self.bot.bottom_checked = '1000', 0.0
                self.fake({'GET':(200, {'last_message_id':latest})})
                await self.bot.update_status(None, [ACCOUNT], force=True)
                self.assertNotIn('POST', [c[0] for c in self.calls])
                self.assertNotIn('DELETE', [c[0] for c in self.calls])
                self.assertEqual(self.bot.message_id, '1000')

    async def test_rest_sends_multipart_with_payload_json(self):
        seen = {}
        class Response:
            status, content_type = 200, 'application/json'
            async def json(self):
                return {'id':'1'}
            async def __aenter__(self):
                return self
            async def __aexit__(self, *args):
                pass
        class Session:
            def request(self, method, url, **kwargs):
                seen.update(kwargs)
                return Response()
        await self.bot.rest(Session(), 'POST', '/x', {'content':'c'}, files=[('kd-width.png', b'png')])
        self.assertIsInstance(seen['data'], aiohttp.FormData)
        self.assertNotIn('json', seen)
        await self.bot.rest(Session(), 'GET', '/x')
        self.assertIsNone(seen['json'])


if __name__ == '__main__':
    unittest.main()
