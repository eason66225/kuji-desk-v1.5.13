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

    def test_control_message_follows_main_window_flags_and_discord_limits(self):
        accounts = [dict(ACCOUNT, id=i, label='很長的帳號名稱'*10) for i in 'ABC']
        message = control_message(accounts)
        self.assertLessEqual(len(message['content']), 2000)
        self.assertLessEqual(len(message['components']), 5)
        self.assertEqual(message['allowed_mentions'], {'parse':[]})
        for row in message['components']:
            self.assertLessEqual(len(row['components']), 5)
            for button in row['components']:
                self.assertLessEqual(len(button['label']), 80)
        first = {b['custom_id']:b['disabled'] for b in message['components'][0]['components']}
        self.assertEqual(first, {'kd:inspect:A':False, 'kd:start:A':True, 'kd:stop:A':True, 'kd:requeue:A':False})
        self.assertIn('BOX-00338', message['content'])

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
                for action in ('restart', 'reset', 'open', 'config', 'label', 'navigate'):
                    response = await client.post('/api/action', json={'id':'A', 'action':action,
                                                                      'source':'discord', 'confirmed':True})
                    self.assertEqual(response.status, 400, action)
                    self.assertIn('Discord', (await response.json())['error'])
                response = await client.post('/api/action', json={'id':'A', 'action':'inspect', 'source':'discord'})
                self.assertEqual(response.status, 200)
            a.inspect_current.assert_awaited_once()
            self.assertEqual([e['message'] for e in a.events if 'Discord' in e['message']], ['收到 Discord 遙控：重新查看'])


if __name__ == '__main__':
    unittest.main()
