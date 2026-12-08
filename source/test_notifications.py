import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import AsyncMock, Mock, patch
import aiohttp
import asyncio
from notifications import Notifier, event_key, payload_for, save_json, send_webhook, spawn_notifier, validate_webhook


ACCOUNT={'id':'A','label':'帳號 A','phase':'ready','target':{'id':'94C35B3D5257C400','seq':338},
         'metrics':{'startedAt':1234,'readyAt':5678},'queueAhead':0,
         'inventory':{'remaining':70,'prizes':[{'label':'A賞','remaining':2,'total':2}]}}
WEBHOOK='https://discord.com/api/webhooks/123456/test-token'


class Response:
    def __init__(self,status,data):self.status,self.data=status,data
    async def __aenter__(self):return self
    async def __aexit__(self,*args):pass
    async def json(self):return self.data


class NotificationTests(unittest.IsolatedAsyncioTestCase):
    async def test_sold_out_notification(self):
        with tempfile.TemporaryDirectory() as folder:
            worker = Notifier(folder)
            config = {'webhook_url': WEBHOOK, 'events': ['ready', 'uncertain', 'sold_out']}
            account = {**ACCOUNT, 'phase': 'uncertain', 'soldOut': True, 'inventory': {'remaining': 0}}
            sent_payloads = []
            async def mock_send(session, url, payload):
                sent_payloads.append(payload)
                return {'ok': True, 'message_id': '99'}
            with patch('notifications.send_webhook', new=AsyncMock(side_effect=mock_send)), patch('notifications.asyncio.sleep', new=AsyncMock()):
                await worker.process([account], config, None)
                self.assertEqual(len(sent_payloads), 1)
                self.assertIn('籤筒已抽完', sent_payloads[0]['embeds'][0]['title'])
                # Deduplication check
                await worker.process([account], config, None)
                self.assertEqual(len(sent_payloads), 1)

    async def test_entry_passed_notification(self):
        with tempfile.TemporaryDirectory() as folder:
            worker = Notifier(folder)
            config = {'webhook_url': WEBHOOK, 'events': ['entry_passed']}
            account = {**ACCOUNT, 'phase': 'idle', 'entryPassedAt': 987654}
            sent_payloads = []
            async def mock_send(session, url, payload):
                sent_payloads.append(payload)
                return {'ok': True, 'message_id': '101'}
            with patch('notifications.send_webhook', new=AsyncMock(side_effect=mock_send)), patch('notifications.asyncio.sleep', new=AsyncMock()):
                await worker.process([account], config, None)
                self.assertEqual(len(sent_payloads), 1)
                self.assertIn('可進入商品／籤箱頁', sent_payloads[0]['embeds'][0]['title'])
                # Deduplication check with same entryPassedAt
                await worker.process([account], config, None)
                self.assertEqual(len(sent_payloads), 1)
                # Different entryPassedAt should notify again
                account['entryPassedAt'] = 987655
                await worker.process([account], config, None)
                self.assertEqual(len(sent_payloads), 2)

    async def test_threshold_repeat_interval_and_unknown_rank(self):
        with tempfile.TemporaryDirectory() as folder:
            worker=Notifier(folder)
            config={'webhook_url':WEBHOOK,'events':[],'ahead_threshold':5,
                    'repeat_enabled':True,'repeat_seconds':60}
            account={**ACCOUNT,'phase':'waiting','queueAhead':6}
            with patch('notifications.send_webhook',new=AsyncMock(return_value={'ok':True})) as send,patch('notifications.asyncio.sleep',new=AsyncMock()),patch('notifications.time.time',return_value=1000) as clock:
                await worker.process([account],config,None)
                await worker.process([{**account,'queueAhead':None}],config,None)
                send.assert_not_awaited()
                account['queueAhead']=5
                await worker.process([account],config,None)
                clock.return_value=1059
                await Notifier(folder).process([{**account,'queueAhead':3}],config,None)
                self.assertEqual(send.await_count,1)
                clock.return_value=1060
                await Notifier(folder).process([account],config,None)
                self.assertEqual(send.await_count,2)
                clock.return_value=1200
                await worker.process([account],{**config,'repeat_enabled':False},None)
                self.assertEqual(send.await_count,2)

    def test_endpoint_validation_and_payload_do_not_expose_credentials(self):
        self.assertEqual(validate_webhook(WEBHOOK),WEBHOOK)
        for bad in [WEBHOOK.replace('discord.com','other.example'),WEBHOOK.replace('https:','http:'),WEBHOOK+'?token=secret']:
            with self.assertRaises(ValueError):validate_webhook(bad)
        payload=payload_for({**ACCOUNT,'note':'secret cookie hidden here'})
        self.assertEqual(payload['allowed_mentions'],{'parse':[]})
        self.assertNotIn('secret cookie',json.dumps(payload))
        self.assertIn('70',json.dumps(payload))

    def test_ready_timestamp_updates_do_not_create_duplicate_alerts_for_same_job(self):
        self.assertEqual(event_key(ACCOUNT),event_key({**ACCOUNT,'metrics':{'startedAt':1234,'readyAt':9999}}))
        self.assertNotEqual(event_key(ACCOUNT),event_key({**ACCOUNT,'metrics':{'startedAt':9999}}))

    async def test_dedup_survives_worker_restart_and_ignores_waiting_phase(self):
        with tempfile.TemporaryDirectory() as folder:
            worker=Notifier(folder)
            async def delivered(session,url,payload):
                ledger=json.loads((Path(folder)/'discord-events.json').read_text(encoding='utf-8'))
                self.assertEqual(ledger[event_key(ACCOUNT)]['state'],'reserved')
                return {'ok':True,'message_id':'42'}
            with patch('notifications.send_webhook',new=AsyncMock(side_effect=delivered)) as send,patch('notifications.asyncio.sleep',new=AsyncMock()):
                config={'webhook_url':WEBHOOK,'events':['ready','uncertain']}
                await worker.process([ACCOUNT,{**ACCOUNT,'id':'B','phase':'waiting'}],config,None)
                await Notifier(folder).process([ACCOUNT],config,None)
                self.assertEqual(send.await_count,1)

    async def test_only_explicit_rate_limit_is_retried(self):
        session=Mock(post=Mock(side_effect=[Response(429,{'retry_after':1}),Response(200,{'id':'42'})]))
        with patch('notifications.asyncio.sleep',new=AsyncMock()):
            result=await send_webhook(session,WEBHOOK,payload_for(ACCOUNT))
        self.assertTrue(result['ok'])
        self.assertEqual(session.post.call_count,2)
        session=Mock(post=Mock(side_effect=aiohttp.ClientConnectionError(WEBHOOK)))
        result=await send_webhook(session,WEBHOOK,payload_for(ACCOUNT))
        self.assertFalse(result['ok'])
        self.assertNotIn(WEBHOOK,json.dumps(result))
        self.assertEqual(session.post.call_count,1)

    async def test_ambiguous_send_is_reserved_and_not_resent_after_restart(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch('notifications.send_webhook',new=AsyncMock(return_value={'ok':False,'error':'結果不明'})) as send,patch('notifications.asyncio.sleep',new=AsyncMock()):
                config={'webhook_url':WEBHOOK}
                await Notifier(folder).process([ACCOUNT],config,None)
                await Notifier(folder).process([ACCOUNT],config,None)
                self.assertEqual(send.await_count,1)



class LockedFileTests(unittest.TestCase):
    """T-031: WinError 5 on the atomic rename (file briefly open elsewhere) must not stop the notifier."""

    def test_save_json_retries_a_briefly_locked_target(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / 'discord-status.json'
            real = Path.replace
            calls = []
            def flaky(self, dest):
                calls.append(dest)
                if len(calls) < 3:
                    raise PermissionError(5, '存取被拒。')
                return real(self, dest)
            with patch.object(Path, 'replace', flaky), patch('notifications.time.sleep') as sleep:
                save_json(target, {'ok': True})
            self.assertEqual(len(calls), 3)
            self.assertEqual(sleep.call_count, 2)
            self.assertEqual(json.loads(target.read_text(encoding='utf-8')), {'ok': True})

    def test_save_json_still_raises_when_the_lock_never_clears(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(Path, 'replace', side_effect=PermissionError(5, '存取被拒。')),                     patch('notifications.time.sleep'):
                with self.assertRaises(PermissionError):
                    save_json(Path(folder) / 'discord.json', {}, delays=(0.01,))

    def test_status_report_and_ledger_survive_a_locked_file(self):
        with tempfile.TemporaryDirectory() as folder:
            worker = Notifier(folder)
            with patch('notifications.save_json', side_effect=PermissionError(5, '存取被拒。')):
                worker.report(last_error='背景服務未回應')
                self.assertFalse(worker.persist(worker.ledger_path, {'k': 1}))
                self.assertFalse(worker.save(Path(folder) / 'discord-control.json', {}))
            self.assertEqual(worker.status['last_error'], '背景服務未回應')
            worker.report(last_error=None)
            self.assertIsNone(json.loads((Path(folder) / 'discord-status.json').read_text(encoding='utf-8'))['last_error'])



class PanelHostTests(unittest.IsolatedAsyncioTestCase):
    """T-032: the notifier hosts the Tailscale phone panel in place of the Discord bot."""

    async def test_panel_starts_retries_and_stops_with_the_notifier(self):
        with tempfile.TemporaryDirectory() as folder:
            worker = Notifier(folder)
            stop = AsyncMock()
            identity = Mock(side_effect=[ValueError('讀不到這台電腦的 Tailscale 帳號'), ('me@github', 'https://pc.ts.net/')])
            started = AsyncMock(return_value=stop)
            with patch('remote_panel.tailscale_identity', identity), patch('remote_panel.start', started):
                task = asyncio.create_task(worker.panel(retry=0))
                for _ in range(50):
                    await asyncio.sleep(0)
                    if worker.status.get('panel_running'):
                        break
                self.assertTrue(worker.status['panel_running'])
                self.assertEqual(worker.status['panel_url'], 'https://pc.ts.net/')
                started.assert_awaited_once_with(Path(folder), ['me@github'])
                task.cancel()
                with self.assertRaises(asyncio.CancelledError):
                    await task
            stop.assert_awaited_once()
            self.assertFalse(worker.status['panel_running'])

    def test_spawn_needs_webhook_settings_or_tailscale(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch('notifications.subprocess.Popen') as popen,                     patch('remote_panel.tailscale_installed', return_value=False):
                spawn_notifier(folder)
                popen.assert_not_called()
            with patch('notifications.subprocess.Popen') as popen,                     patch('remote_panel.tailscale_installed', return_value=True):
                spawn_notifier(folder)
                popen.assert_called_once()

    async def test_bot_and_panel_run_side_by_side(self):
        with tempfile.TemporaryDirectory() as folder:
            worker = Notifier(folder)
            bot_run, panel = AsyncMock(), AsyncMock()
            worker.panel = panel
            async def poll():   # give both side tasks a chance to start before poll ends
                await asyncio.sleep(0.05)
            worker.poll = poll
            with patch('discord_bot.DiscordBot') as bot:
                bot.return_value.run = bot_run
                await worker.run()
            bot_run.assert_awaited_once()
            panel.assert_awaited_once()
            self.assertIs(worker.bot, bot.return_value)


class CloudflareDelayTests(unittest.IsolatedAsyncioTestCase):
    """1.5.57: challenges that clear by themselves within 20 s send no Discord notice."""
    async def test_only_a_challenge_lasting_20_seconds_is_notified(self):
        from notifications import CLOUDFLARE_NOTICE, CLOUDFLARE_NOTIFY_SECONDS
        self.assertEqual(CLOUDFLARE_NOTIFY_SECONDS, 20)
        paused = {**ACCOUNT, 'phase':'watching', 'note':CLOUDFLARE_NOTICE,
                  'events':[{'at':111, 'message':CLOUDFLARE_NOTICE}]}
        cleared = {**paused, 'note':'基準 BOX-01349，等待新開滿箱。'}
        config = {'webhook_url':WEBHOOK}
        clock = [1000.0]
        with tempfile.TemporaryDirectory() as folder,                 patch('notifications.send_webhook', new=AsyncMock(return_value={'ok':True})) as send,                 patch('notifications.asyncio.sleep', new=AsyncMock()),                 patch('notifications.time.monotonic', side_effect=lambda: clock[0]):
            worker = Notifier(folder)
            await worker.process([paused], config, None)
            clock[0] += 19
            await worker.process([paused], config, None)
            send.assert_not_awaited()                       # Still within 20 s.
            await worker.process([cleared], config, None)   # Passed by itself: never notified.
            clock[0] += 30
            await worker.process([cleared], config, None)
            send.assert_not_awaited()
            again = {**paused, 'events':[{'at':222, 'message':CLOUDFLARE_NOTICE}]}
            await worker.process([again], config, None)
            clock[0] += 20
            await worker.process([again], config, None)
            self.assertEqual(send.await_count, 1)           # Lasted 20 s: one notice.
            clock[0] += 60
            await worker.process([again], config, None)
            self.assertEqual(send.await_count, 1)           # Same challenge, never twice.
