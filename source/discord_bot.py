"""Discord bot remote control (T-025).

Runs inside the notifier process. It keeps one outbound Gateway connection (no public
URL, no new dependency) and maintains a single control message in one channel. Buttons
are accepted only from the owner's user ID in that channel and are turned into calls to
the local API, exactly like pressing the button in the main window. It never touches the
website, verification, ticket selection or payment.
"""
import asyncio
import base64
import html
import json
import random
import re
import secrets
import time
import struct
import zlib
from urllib.parse import urlparse

import aiohttp

API = 'https://discord.com/api/v10'
GATEWAY = 'wss://gateway.discord.gg/?v=10&encoding=json'
EPHEMERAL = 64
CONFIRM_SECONDS = 60
EDIT_INTERVAL = 3          # Seconds between control-message edits (Discord rate limits).
BOTTOM_SECONDS = 10        # How often to check that the panel is still the channel's last message.
ACTIONS = {'inspect':'重新查看', 'start':'開始監看', 'stop':'停止', 'requeue':'離箱', 'reload':'重整頁面'}
ALLOWED = {'canInspect':'inspect', 'canStart':'start', 'canStop':'stop', 'canRequeue':'requeue'}
# No grey (2): 1 blurple, 3 green, 4 red (1.5.59).
STYLE = {'inspect':3, 'start':3, 'stop':1, 'requeue':4, 'reload':3}
BOX_PAGE = '/Form/Product/SelectBoxDetail.aspx'   # 重整 (F5) only exists for a box page, as in the main window.
# Callback types: 4 message, 5 deferred message, 7 update the clicked message.
MESSAGE, DEFERRED, UPDATE = 4, 5, 7
# Slash command that brings the control panel to the bottom of the channel.
COMMAND = {'name':'remote', 'name_localizations':{'zh-TW':'遙控'}, 'type':1, 'contexts':[0],
           'description':'Show the Kuji Desk remote panel',
           'description_localizations':{'zh-TW':'叫出 Kuji Desk 遙控面板'}}


class BotConfigError(ValueError):
    pass


def bot_config(value):
    """Return the bot settings from discord.json, or None when the bot is off."""
    if not value or not value.get('bot_enabled'):
        return None
    token = str(value.get('bot_token', '')).strip()
    channel = str(value.get('bot_channel_id', '')).strip()
    owner = str(value.get('bot_owner_id', '')).strip()
    if not re.fullmatch(r'[A-Za-z0-9_.-]{50,100}', token):
        raise BotConfigError('Discord Bot 權杖格式無效。')
    if not re.fullmatch(r'\d{15,21}', channel):
        raise BotConfigError('控制頻道 ID 需為 15～21 位數字。')
    if not re.fullmatch(r'\d{15,21}', owner):
        raise BotConfigError('你的 Discord 使用者 ID 需為 15～21 位數字。')
    return {'token':token, 'channel':channel, 'owner':owner}


SHORT = {'inspect':'查看', 'start':'開始', 'stop':'停止', 'requeue':'離箱', 'reload':'重整'}
COLORS = {'A':0x8BB9FF, 'B':0xD7F896, 'C':0xFFBE84}   # Same account colours as the main window.


def plain(value, limit):
    """Collapse whitespace and stop names/notes from being read as Discord markdown."""
    text = ' '.join(str(value or '').split())
    if len(text) > limit:
        text = text[:limit-1] + '…'
    return re.sub(r'([\\*_`~|>#\[\]()])', r'\\\1', text)


INVITE_PERMISSIONS = 1024 | 2048   # View Channel + Send Messages; nothing else.


def invite_url(token):
    """Invite link for the bot this token belongs to (the token starts with the bot's own ID)."""
    token = str(token or '').strip()
    head = token.split('.', 1)[0]
    try:
        ident = base64.urlsafe_b64decode(head + '=' * (-len(head) % 4)).decode('ascii')
    except (ValueError, UnicodeDecodeError):
        ident = ''
    if not re.fullmatch(r'[A-Za-z0-9_.-]{50,100}', token) or not re.fullmatch(r'\d{15,21}', ident):
        raise BotConfigError('請先貼上正確的 Bot 權杖，才能產生邀請網址。')
    return f'https://discord.com/oauth2/authorize?client_id={ident}&scope=bot&permissions={INVITE_PERMISSIONS}'


def spacer_png(width=400):
    """A fully transparent width x 1 PNG. Every card shows it, so all cards are equally wide (1.5.60)."""
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    header = struct.pack('>IIBBBBB', width, 1, 8, 6, 0, 0, 0)          # RGBA, 8 bit
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', header)
            + chunk(b'IDAT', zlib.compress(b'\x00' + b'\x00' * 4 * width)) + chunk(b'IEND', b''))


SPACER_NAME = 'kd-width.png'
SPACER = spacer_png()


def account_card(account):
    """One embed per account: coloured bar, name, phase, then box / queue / stock on one line."""
    ident = str(account.get('id'))
    label = plain(account.get('label') or ident, 24)
    target = account.get('target') or {}
    box = f'BOX-{int(target["seq"]):05d}' if target.get('seq') is not None else '—'
    ahead = account.get('queueAhead')
    remaining = (account.get('inventory') or {}).get('remaining')
    lines = [f'**{plain(account.get("phaseLabel") or account.get("phase") or "—", 16)}**',
             f'箱號 {box}　前方 {"—" if ahead is None else f"{ahead} 人"}　剩 {"—" if remaining is None else f"{remaining} 枚"}']
    note = plain(account.get('note'), 96)
    if note:
        lines.append(f'-# {note}')
    return {'title':f'{ident} · {label}', 'description':'\n'.join(lines), 'color':COLORS.get(ident, 0x5865F2),
            'image':{'url':'attachment://' + SPACER_NAME}}


def control_message(accounts):
    """The single control message: one card per account, then one row of available buttons each."""
    embeds, rows = [], []
    for account in accounts[:3]:
        ident = account.get('id')
        embeds.append(account_card(account))
        buttons = [{'type':2, 'style':STYLE[op], 'label':f'{ident} {SHORT[op]}', 'custom_id':f'kd:{op}:{ident}'}
                   for flag, op in ALLOWED.items() if account.get(flag)]
        if account.get('canRefresh') or (account.get('inventory') or {}).get('prizes'):
            buttons.append({'type':2, 'style':1, 'label':f'{ident} 配率', 'custom_id':f'kd:odds:{ident}'})
        if account.get('canReload') and urlparse(html.unescape(str(account.get('url') or ''))).path == BOX_PAGE:
            buttons.append({'type':2, 'style':STYLE['reload'], 'label':f'{ident} {SHORT["reload"]}',
                            'custom_id':f'kd:reload:{ident}'})
        buttons = buttons[:5]   # Discord allows at most five buttons in one row.
        if buttons:  # Only what can be pressed now; nothing greyed out.
            rows.append({'type':1, 'components':buttons})
    rows.append({'type':1, 'components':[{'type':2, 'style':1, 'label':'🔄 更新', 'custom_id':'kd:refresh'}]})
    content = (f'**Kuji Desk 遙控**　<t:{int(time.time())}:T> 更新\n'
               '-# 只有你能操作；輪到後的網站操作仍需在電腦上由你處理')
    return {'content':content, 'embeds':embeds, 'components':rows, 'allowed_mentions':{'parse':[]}}


def odds_text(label, account, inventory, fresh):
    prizes = [p for p in inventory.get('prizes') or [] if isinstance(p, dict)]
    if not prizes:
        return f'📊 {label}：還沒有這箱的籤數資料；請先在電腦開啟箱子詳細頁。'
    counts = [p.get('remaining') if isinstance(p.get('remaining'), int) else None for p in prizes]
    pool = inventory.get('remaining') if isinstance(inventory.get('remaining'), int) else sum(c or 0 for c in counts)
    target = account.get('target') or {}
    box = f'　BOX-{int(target["seq"]):05d}' if target.get('seq') is not None else ''
    when = '剛讀取' if fresh else (f'<t:{int(inventory["readAt"]) // 1000}:R> 讀取' if inventory.get('readAt') else '上次讀取')
    lines = [f'📊 **{label}**{box}　剩 {pool if pool else "—"} 枚　（{when}）']
    for prize, count in zip(prizes, counts):
        rate = f'{count / pool * 100:.1f}%' if count is not None and pool else '—'
        lines.append(f'**{plain(prize.get("label"), 16)}**　{"—" if count is None else count}／{prize.get("total", "—")}　{rate}')
    lines.append('-# 機率＝該賞剩餘 ÷ 總剩餘籤數；以網站畫面為準。')
    return '\n'.join(lines)


def ephemeral(content, components=None, kind=MESSAGE):
    data = {'content':content[:1900], 'flags':EPHEMERAL, 'allowed_mentions':{'parse':[]}}
    if components is not None:
        data['components'] = components
    return {'type':kind, 'data':data}


class DiscordBot:
    def __init__(self, notifier):
        self.notifier = notifier
        self.session = None
        self.publish_lock = asyncio.Lock()  # One post/edit of the control message at a time.
        self.runtime = notifier.runtime
        self.store = self.runtime / 'discord-control.json'
        self.pending = {}            # nonce -> (account id, expires monotonic)
        self.ready = asyncio.Event()
        self.application_id = None
        self.config = None
        self.last_content = None
        self.last_edit = 0.0
        self.message_id = None
        self.bottom_checked = 0.0
        self.tasks = set()           # Click responses use REST, so they outlive a Gateway reconnect.

    # ---- REST -------------------------------------------------------------------
    async def rest(self, session, method, path, payload=None, auth=True, files=None):
        headers = {'Authorization':'Bot '+self.config['token']} if auth else {}
        for attempt in range(2):
            body_args = {'json':payload}
            if files:   # multipart: payload_json plus files[n]; rebuilt for every attempt.
                form = aiohttp.FormData()
                form.add_field('payload_json', json.dumps(
                    {**payload, 'attachments':[{'id':i, 'filename':name} for i, (name, _) in enumerate(files)]}),
                    content_type='application/json')
                for i, (name, data) in enumerate(files):
                    form.add_field(f'files[{i}]', data, filename=name, content_type='image/png')
                body_args = {'data':form}
            async with session.request(method, API+path, headers=headers, allow_redirects=False,
                                       **body_args) as response:
                if response.status == 429 and attempt == 0:
                    data = await response.json()
                    await asyncio.sleep(max(.5, min(float(data.get('retry_after', 1)), 10)))
                    continue
                body = await response.json() if response.content_type == 'application/json' else {}
                return response.status, body
        return 429, {}

    # ---- Interactions -----------------------------------------------------------
    def account(self, accounts, ident):
        return next((a for a in accounts if a.get('id') == ident), None)

    def authorized(self, interaction):
        user = (interaction.get('member') or {}).get('user') or interaction.get('user') or {}
        return (str(user.get('id')) == self.config['owner']
                and str(interaction.get('channel_id')) == self.config['channel'])

    async def handle(self, interaction, accounts):
        """Return (callback, follow-up coroutine or None) for one component interaction."""
        if interaction.get('type') not in {2, 3}:
            return None, None
        if not self.authorized(interaction):
            self.notifier.report(bot_last_rejected=round(time.time()*1000))
            return ephemeral('你沒有操作這個助手的權限（只限本人在控制頻道使用）。'), None
        if interaction.get('type') == 2:
            if (interaction.get('data') or {}).get('name') != COMMAND['name']:
                return ephemeral('無法辨識的指令。'), None
            return ephemeral('⏳ 正在叫出遙控…', kind=DEFERRED), self.summon(accounts)
        parts = str((interaction.get('data') or {}).get('custom_id', '')).split(':')
        if parts[:2] == ['kd', 'refresh']:
            return {'type':UPDATE, 'data':control_message(accounts)}, None
        if len(parts) < 3 or parts[0] != 'kd' or parts[2] not in {'A', 'B', 'C'}:
            return ephemeral('無法辨識的按鈕。'), None
        op, ident = parts[1], parts[2]
        account = self.account(accounts, ident)
        if account is None:
            return ephemeral('找不到這個帳號，請按「更新狀態」。'), None
        label = str(account.get('label') or ident)
        if op == 'requeue':
            nonce = secrets.token_hex(8)
            self.pending = {k:v for k, v in self.pending.items() if v[1] > time.monotonic()}
            self.pending[nonce] = (ident, time.monotonic() + CONFIRM_SECONDS)
            return ephemeral(
                f'確定讓 **{label}** 離開目前箱並重新監看？\n會放棄原順位；若已輪到，會走網站的「購入キャンセル」取消後返回選箱，不選籤、不付款。{CONFIRM_SECONDS} 秒內有效。',
                [{'type':1, 'components':[
                    {'type':2, 'style':4, 'label':'確定離箱', 'custom_id':f'kd:confirm:{ident}:{nonce}'},
                    {'type':2, 'style':2, 'label':'取消', 'custom_id':f'kd:cancel:{ident}:{nonce}'}]}]), None
        if op in {'confirm', 'cancel'}:
            nonce = parts[3] if len(parts) > 3 else ''
            entry = self.pending.pop(nonce, None)
            if op == 'cancel':
                return ephemeral('已取消，未離箱。', [], UPDATE), None
            if entry is None or entry[0] != ident or entry[1] < time.monotonic():
                return ephemeral('這個確認已失效或已使用過，未離箱；請重新按「離箱」。', [], UPDATE), None
            return ephemeral(f'⏳ {label}：正在送出離箱…', [], UPDATE), self.perform(ident, 'requeue', account)
        if op == 'odds':
            return ephemeral(f'⏳ {label}：正在讀取配率…', kind=DEFERRED), self.odds(ident, account)
        if op not in {'inspect', 'start', 'stop', 'reload'}:
            return ephemeral('不支援的操作。'), None
        return ephemeral(f'⏳ {label}：正在送出「{ACTIONS[op]}」…', kind=DEFERRED), self.perform(ident, op, account)

    async def perform(self, ident, op, account):
        """Run one action through the local API and return the text to show."""
        label = str(account.get('label') or ident)
        data = {'id':ident, 'action':op, 'source':'discord'}
        if op == 'requeue':
            data['confirmed'] = True
        if op == 'start':
            from native_ui import detected_product_url  # Same rule as the main window.
            try:
                data.update(account.get('config') or {})
                data['url'] = detected_product_url(account)
            except ValueError as error:
                return f'⚠️ {label}：{error}'
            data.update(id=ident, action=op, source='discord')
        status, body = await self.notifier.local_api('action', data)
        if status == 200:
            tail = '離箱在背景處理，結果會顯示在控制訊息。' if op == 'requeue' else ''
            return f'✅ {label}：已送出「{ACTIONS[op]}」。{tail}'
        return f'⚠️ {label}：{str(body.get("error") or "背景服務未回應")[:300]}'

    async def summon(self, accounts):
        """Post a fresh control message at the bottom of the channel and remove the old one."""
        # Hold the lock throughout, or the 1 s status loop sees "no message" and posts a second panel.
        async with self.publish_lock:
            if not await self.repost(self.session, accounts):
                return '⚠️ 遙控訊息沒有送出，請確認 Bot 能在這個頻道傳送訊息。'
        return '✅ 遙控已在頻道最下方。'

    async def repost(self, session, accounts):
        """Post the panel anew, then delete the old one. Callers hold publish_lock."""
        old, self.message_id, self.last_content = self.message_id, None, None
        await self.publish(session, accounts, force=True)
        if not self.message_id:
            self.message_id = old
            return False
        if old and old != self.message_id:
            await self.rest(session, 'DELETE', f'/channels/{self.config["channel"]}/messages/{old}')
        return True

    async def keep_at_bottom(self, session, accounts):
        """Something newer than the panel appeared in the channel: move the panel below it (1.5.60)."""
        if (not self.ready.is_set() or not self.config or not self.message_id
                or time.monotonic() - self.bottom_checked < BOTTOM_SECONDS):
            return False
        self.bottom_checked = time.monotonic()
        status, body = await self.rest(session, 'GET', f'/channels/{self.config["channel"]}')
        latest, mine = str((body or {}).get('last_message_id') or ''), str(self.message_id)
        # Snowflakes grow with time; a deleted newer message can still be listed, so compare numerically.
        if status != 200 or not (latest.isdigit() and mine.isdigit()) or int(latest) <= int(mine):
            return False
        return await self.repost(session, accounts)

    async def register_command(self, session):
        """Create or refresh the /遙控 command; idempotent, so it runs on every connection."""
        try:
            status, _ = await self.rest(session, 'PUT', f'/applications/{self.application_id}/commands', [COMMAND])
        except Exception:  # Never include exception text (token safety); buttons keep working.
            status = None
        if status != 200:
            self.notifier.report(bot_error=f'/遙控 指令註冊失敗（HTTP {status}）；按鈕仍可使用。')

    async def odds(self, ident, account):
        """Read the box's prize counts (same fetch-only read as the main window) and show the odds."""
        label = plain(account.get('label') or ident, 24)
        inventory, fresh, warning = account.get('inventory') or {}, False, ''
        if account.get('canRefresh'):
            status, body = await self.notifier.local_api('action', {'id':ident, 'action':'api_inventory', 'source':'discord'})
            latest = (body.get('account') or {}).get('inventory') if status == 200 else None
            if latest and latest.get('readAt') != inventory.get('readAt'):
                inventory, fresh = latest, True
            elif status != 200:
                warning = '\n-# 這次沒讀到：' + plain(body.get('error') or '背景服務未回應', 120) + '；以下是上次資料。'
            else:
                warning = '\n-# 這次沒讀到新資料（頁面可能不在箱子詳細頁）；以下是上次資料。'
        else:
            warning = '\n-# 目前不能重新讀取（監看中或不在箱子詳細頁）；以下是上次資料。'
        return odds_text(label, account, inventory, fresh) + warning

    # ---- Control message --------------------------------------------------------
    async def update_status(self, session, accounts, force=False):
        async with self.publish_lock:
            if await self.keep_at_bottom(session, accounts):
                return
            await self.publish(session, accounts, force)

    async def publish(self, session, accounts, force=False):
        """Edit (or post) the control message; callers hold publish_lock."""
        if not self.ready.is_set() or not self.config:
            return
        payload = control_message(accounts)
        signature = json.dumps([payload['components'], payload['embeds']], ensure_ascii=False, sort_keys=True)
        if not force and (signature == self.last_content or time.monotonic() - self.last_edit < EDIT_INTERVAL):
            return
        channel = self.config['channel']
        files = [(SPACER_NAME, SPACER)]   # Re-sent with every edit so attachment:// always resolves.
        posting, body = not self.message_id, {}
        if not posting:
            status, _ = await self.rest(session, 'PATCH', f'/channels/{channel}/messages/{self.message_id}', payload, files=files)
            posting = status == 404           # It was deleted: post a new one.
        if posting:
            status, body = await self.rest(session, 'POST', f'/channels/{channel}/messages', payload, files=files)
        if status == 400:   # Discord refused the width strip: keep the panel working without it.
            for embed in payload['embeds']:
                embed.pop('image', None)
            if posting:
                status, body = await self.rest(session, 'POST', f'/channels/{channel}/messages', payload)
            else:
                status, _ = await self.rest(session, 'PATCH', f'/channels/{channel}/messages/{self.message_id}', payload)
        if posting and status == 200:
            self.message_id = body.get('id')
            self.notifier.save(self.store, {'channel':channel, 'message_id':self.message_id})
        self.last_edit = time.monotonic()
        if status == 200:
            self.last_content = signature
            self.notifier.report(bot_connected=True, bot_error=None)
        else:
            self.notifier.report(bot_error=f'控制訊息更新失敗（HTTP {status}），請確認 Bot 能在該頻道傳送訊息。')

    # ---- Gateway ----------------------------------------------------------------
    async def respond(self, session, interaction, accounts):
        callback, follow = await self.handle(interaction, accounts)
        if callback is None:
            return
        path = f'/interactions/{interaction["id"]}/{interaction["token"]}/callback'
        status, _ = await self.rest(session, 'POST', path, callback, auth=False)
        if follow is None or status not in {200, 204}:
            return
        text = await follow
        await self.rest(session, 'PATCH', f'/webhooks/{self.application_id}/{interaction["token"]}/messages/@original',
                        {'content':text[:1900], 'components':[], 'allowed_mentions':{'parse':[]}}, auth=False)
        self.last_content = None  # Refresh the control message soon after any action.

    async def connect_once(self, session, config):
        """One Gateway session; returns to reconnect, raises BotConfigError to wait for new settings."""
        self.config = config
        self.session = session
        try:
            stored = json.loads(self.store.read_text(encoding='utf-8'))
            self.message_id = stored.get('message_id') if stored.get('channel') == config['channel'] else None
        except (OSError, ValueError):
            self.message_id = None
        async with session.ws_connect(GATEWAY, heartbeat=None, max_msg_size=4*1024*1024) as ws:
            hello = await ws.receive_json(timeout=30)
            interval = hello['d']['heartbeat_interval'] / 1000
            sequence, acked = None, True
            await ws.send_json({'op':2, 'd':{'token':config['token'], 'intents':0,
                'properties':{'os':'windows', 'browser':'KujiDesk', 'device':'KujiDesk'}}})
            next_beat = time.monotonic() + interval * random.random()
            try:
                while not self.notifier.stop:
                    if self.notifier.bot_signature() != json.dumps(config, sort_keys=True):
                        return  # Settings changed: reconnect with the new ones.
                    if time.monotonic() >= next_beat:
                        if not acked:
                            return  # Zombie connection: reconnect.
                        await ws.send_json({'op':1, 'd':sequence})
                        acked, next_beat = False, time.monotonic() + interval
                    try:
                        message = await ws.receive(timeout=max(.1, min(1, next_beat - time.monotonic())))
                    except asyncio.TimeoutError:
                        continue
                    if message.type in {aiohttp.WSMsgType.CLOSE, aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR}:
                        code = ws.close_code or (message.data if isinstance(message.data, int) else None)
                        if code == 4004:
                            raise BotConfigError('Discord Bot 權杖無效，已停止連線；請到設定更新權杖。')
                        if code in {4010, 4011, 4012, 4013, 4014}:
                            raise BotConfigError(f'Discord 拒絕連線（代碼 {code}），請確認 Bot 設定。')
                        return
                    if message.type != aiohttp.WSMsgType.TEXT:
                        continue
                    packet = json.loads(message.data)
                    if packet.get('s') is not None:
                        sequence = packet['s']
                    op = packet.get('op')
                    if op == 11:
                        acked = True
                    elif op == 1:
                        await ws.send_json({'op':1, 'd':sequence})
                    elif op in {7, 9}:
                        if op == 9:
                            await asyncio.sleep(random.uniform(1, 5))
                        return
                    elif op == 0 and packet.get('t') == 'READY':
                        self.application_id = packet['d']['application']['id']
                        self.ready.set()
                        self.notifier.report(bot_connected=True, bot_error=None)
                        self.last_content = None
                        task = asyncio.create_task(self.register_command(session))
                        self.tasks.add(task)
                        task.add_done_callback(self.tasks.discard)
                    elif op == 0 and packet.get('t') == 'INTERACTION_CREATE':
                        task = asyncio.create_task(self.respond(session, packet['d'], self.notifier.accounts))
                        self.tasks.add(task)
                        task.add_done_callback(self.tasks.discard)
            finally:
                self.ready.clear()

    async def run(self, session):
        delay = 5
        while not self.notifier.stop:
            try:
                config = bot_config(self.notifier.settings())
            except BotConfigError as error:
                self.notifier.report(bot_connected=False, bot_error=str(error))
                await asyncio.sleep(5)
                continue
            if not config:
                self.notifier.report(bot_connected=False, bot_error=None)
                await asyncio.sleep(5)
                continue
            started = time.monotonic()
            try:
                await self.connect_once(session, config)
            except BotConfigError as error:
                self.notifier.report(bot_connected=False, bot_error=str(error))
                while not self.notifier.stop and self.notifier.bot_signature() == json.dumps(config, sort_keys=True):
                    await asyncio.sleep(5)
                continue
            except asyncio.CancelledError:
                raise
            except Exception:
                # Never include exception text: it could echo the token.
                self.notifier.report(bot_connected=False, bot_error='Discord 連線中斷，稍後自動重連。')
            self.notifier.report(bot_connected=False)
            delay = 5 if time.monotonic() - started > 60 else min(delay * 2, 60)
            await asyncio.sleep(delay)
