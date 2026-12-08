"""The Discord notification / phone remote settings window (split out of native_ui.py in 1.5.72).

NativeUI mixes this in; it uses self.root, self.runtime, self.notice, self.label, self.button and self.submit.
"""
import json
import tkinter as tk
from tkinter import messagebox

from ui_theme import BG, PANEL, TEXT, MUTED, GREEN, ON_ACCENT


class DiscordSettingsMixin:
    def discord_settings(self):
        from notifications import save_json, validate_webhook, spawn_notifier
        existing = getattr(self, 'discord_dialog', None)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            return
        try:
            config = json.loads((self.runtime / 'discord.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            config = {}
        dialog = tk.Toplevel(self.root)
        self.discord_dialog = dialog
        dialog.title('Discord 通知與手機遙控設定')
        dialog.configure(bg=PANEL)
        dialog.geometry('680x1010')
        dialog.resizable(False, False)
        dialog.transient(self.root)

        body = tk.Frame(dialog, bg=PANEL, padx=24, pady=20)
        body.pack(fill='both', expand=True)

        enabled = tk.BooleanVar(value=config.get('enabled', False))
        webhook = tk.StringVar(value=config.get('webhook_url', ''))
        ready = tk.BooleanVar(value='ready' in config.get('events', ['ready', 'uncertain', 'sold_out']))
        uncertain = tk.BooleanVar(value='uncertain' in config.get('events', ['ready', 'uncertain', 'sold_out']))
        sold_out = tk.BooleanVar(value='sold_out' in config.get('events', ['ready', 'uncertain', 'sold_out']))
        entry_passed = tk.BooleanVar(value='entry_passed' in config.get('events', ['ready', 'uncertain', 'sold_out', 'entry_passed']))
        cloudflare = tk.BooleanVar(value=config.get('cloudflare_enabled', True))
        cloudflare_popup = tk.BooleanVar(value=config.get('cloudflare_popup', False))
        ahead_enabled = tk.BooleanVar(value=config.get('ahead_threshold') is not None)
        ahead_count = tk.StringVar(value=str(config.get('ahead_threshold') if config.get('ahead_threshold') is not None else 5))
        repeat = tk.BooleanVar(value=config.get('repeat_enabled', False))
        repeat_seconds = tk.StringVar(value=str(config.get('repeat_seconds', 60)))

        tk.Checkbutton(body, text='啟用 Discord 通知', variable=enabled, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 11, 'bold')).pack(anchor='w', pady=(0, 8))

        self.label(body, 'Discord Webhook 網址（可直接按貼上）：', color=MUTED, size=10).pack(anchor='w', pady=(6, 4))

        url_row = tk.Frame(body, bg=PANEL)
        url_row.pack(fill='x', pady=(0, 10))
        entry = tk.Entry(url_row, textvariable=webhook, bg=BG, fg=TEXT, insertbackground=TEXT,
                         relief='flat', font=('Segoe UI', 10))
        entry.pack(side='left', fill='x', expand=True, ipady=7, padx=(0, 8))

        def paste_cb():
            try:
                clip = self.root.clipboard_get().strip()
                if clip: webhook.set(clip)
            except Exception: pass

        self.button(url_row, '📋 貼上', paste_cb).pack(side='left', padx=(0, 4))
        self.button(url_row, '❌ 清除', lambda: webhook.set('')).pack(side='left')

        events_frame = tk.LabelFrame(body, text=' 通知事件 ', bg=PANEL, fg=MUTED, font=('Microsoft JhengHei UI', 10), padx=12, pady=8)
        events_frame.pack(fill='x', pady=8)

        tk.Checkbutton(events_frame, text='輪到你進入頁面時通知（輪到你了！）', variable=ready, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 10)).pack(anchor='w', pady=2)
        tk.Checkbutton(events_frame, text='網站開放進入商品頁／籤箱頁時通知', variable=entry_passed, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 10)).pack(anchor='w', pady=2)
        tk.Checkbutton(events_frame, text='籤筒抽完（售完）時通知', variable=sold_out, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 10)).pack(anchor='w', pady=2)
        tk.Checkbutton(events_frame, text='排隊異常、需要確認時通知', variable=uncertain, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 10)).pack(anchor='w', pady=2)
        tk.Checkbutton(events_frame, text='出現 Cloudflare 真人驗證時發送 DC 通知（同次只通知一次）', variable=cloudflare, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 10)).pack(anchor='w', pady=2)
        tk.Checkbutton(events_frame, text='出現 Cloudflare 真人驗證時彈出提示視窗（需保持 Kuji Desk 主視窗開啟）', variable=cloudflare_popup, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 10)).pack(anchor='w', pady=2)

        ahead_row = tk.Frame(events_frame, bg=PANEL)
        ahead_row.pack(fill='x', pady=2)
        tk.Checkbutton(ahead_row, text='前方等待人數小於或等於：', variable=ahead_enabled, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 10)).pack(side='left')
        tk.Entry(ahead_row, textvariable=ahead_count, width=6, bg=BG, fg=TEXT, insertbackground=TEXT, relief='flat').pack(side='left', padx=4, ipady=4)
        self.label(ahead_row, '人時通知', color=MUTED).pack(side='left')

        rep_row = tk.Frame(events_frame, bg=PANEL)
        rep_row.pack(fill='x', pady=2)
        tk.Checkbutton(rep_row, text='重複通知（符合條件期間，每隔：', variable=repeat, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 10)).pack(side='left')
        tk.Entry(rep_row, textvariable=repeat_seconds, width=6, bg=BG, fg=TEXT, insertbackground=TEXT, relief='flat').pack(side='left', padx=4, ipady=4)
        self.label(rep_row, '秒提醒一次，最短 10 秒）', color=MUTED).pack(side='left')

        # T-025: phone remote through a Discord bot (outbound Gateway only; no web panel exposed).
        bot_enabled = tk.BooleanVar(value=config.get('bot_enabled', False))
        bot_token = tk.StringVar(value=config.get('bot_token', ''))
        bot_channel = tk.StringVar(value=config.get('bot_channel_id', ''))
        bot_owner = tk.StringVar(value=config.get('bot_owner_id', ''))
        bot_frame = tk.LabelFrame(body, text=' 手機遙控（Discord Bot） ', bg=PANEL, fg=MUTED, font=('Microsoft JhengHei UI', 10), padx=12, pady=8)
        bot_frame.pack(fill='x', pady=8)
        tk.Checkbutton(bot_frame, text='啟用手機遙控（重新查看／開始監看／停止／離箱）', variable=bot_enabled, bg=PANEL, fg=TEXT, selectcolor=BG,
                       activebackground=PANEL, activeforeground=TEXT, font=('Microsoft JhengHei UI', 10)).pack(anchor='w', pady=2)
        for text, var, secret in (('Bot 權杖（Token）：', bot_token, True), ('控制頻道 ID：', bot_channel, False),
                                  ('你的 Discord 使用者 ID（只有這個人能按）：', bot_owner, False)):
            row = tk.Frame(bot_frame, bg=PANEL)
            row.pack(fill='x', pady=2)
            self.label(row, text, color=MUTED).pack(side='left')
            tk.Entry(row, textvariable=var, show='•' if secret else '', bg=BG, fg=TEXT, insertbackground=TEXT,
                     relief='flat', font=('Segoe UI', 10)).pack(side='left', fill='x', expand=True, ipady=4, padx=(6, 0))

        def invite():
            from discord_bot import BotConfigError, invite_url
            try:
                url = invite_url(bot_token.get())
            except BotConfigError as error:
                messagebox.showerror('Discord 設定', str(error), parent=dialog)
                return
            dialog.clipboard_clear()
            dialog.clipboard_append(url)
            import webbrowser
            webbrowser.open(url)
            self.notice.set('已複製邀請網址並用瀏覽器開啟；選你的伺服器後按「授權」。')

        invite_row = tk.Frame(bot_frame, bg=PANEL)
        invite_row.pack(fill='x', pady=(4, 2))
        self.button(invite_row, '🔗 產生邀請網址', invite).pack(side='left')
        self.label(invite_row, '貼上權杖後按這裡，把 Bot 邀請進你的伺服器（會複製網址並開啟瀏覽器）。',
                   size=9, color=MUTED).pack(side='left', padx=(8, 0))
        try:
            bot_state = json.loads((self.runtime / 'discord-status.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            bot_state = {}
        if not config.get('bot_enabled'):
            bot_text = '遙控狀態：未啟用'
        elif bot_state.get('bot_error'):
            bot_text = '遙控狀態：' + str(bot_state['bot_error'])[:120]
        else:
            bot_text = '遙控狀態：' + ('已連線，控制訊息在指定頻道' if bot_state.get('bot_connected') else '連線中…')
        self.label(bot_frame, bot_text, size=9, color=MUTED).pack(anchor='w', pady=(4, 0))
        self.label(bot_frame, '權杖等同 Bot 密碼，只存在這台電腦，勿分享。輪到後的抽籤與付款仍需在電腦上由你操作。',
                   size=9, color=MUTED).pack(anchor='w', pady=(2, 0))

        # T-032/T-033: the Tailscale phone panel runs with the notifier, next to the Discord bot.
        try:
            worker_state = json.loads((self.runtime / 'discord-status.json').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            worker_state = {}
        panel_frame = tk.LabelFrame(body, text=' 手機面板（Tailscale） ', bg=PANEL, fg=MUTED, font=('Microsoft JhengHei UI', 10), padx=12, pady=8)
        panel_frame.pack(fill='x', pady=8)
        if worker_state.get('panel_running'):
            panel_text = '狀態：執行中' + (f'。手機開 {worker_state["panel_url"]}' if worker_state.get('panel_url') else '')
        elif worker_state.get('panel_error'):
            panel_text = '狀態：未啟動，' + str(worker_state['panel_error'])[:120]
        else:
            panel_text = '狀態：未啟動（需要安裝並登入 Tailscale）'
        self.label(panel_frame, panel_text, size=9, color=MUTED).pack(anchor='w')
        self.label(panel_frame, '和 Discord 遙控並存。手機先開 Tailscale；面板另外可以看畫面、點 Cloudflare 驗證。說明見 TAILSCALE_PANEL.md。',
                   size=9, color=MUTED, wraplength=520, justify='left').pack(anchor='w', pady=(2, 0))

        self.label(body, '設定只儲存在這台電腦；儲存後立即生效，不會中斷排隊。', size=9, color=MUTED).pack(anchor='w', pady=(8, 12))

        actions = tk.Frame(body, bg=PANEL)
        actions.pack(fill='x', pady=(8, 0))

        def values(require_url=False):
            url = webhook.get().strip()
            if enabled.get() or require_url or url:
                url = validate_webhook(url)
            events = [name for name, var in [('ready', ready), ('uncertain', uncertain), ('sold_out', sold_out), ('entry_passed', entry_passed)] if var.get()]
            try:
                threshold = int(ahead_count.get()) if ahead_enabled.get() else None
                seconds = int(repeat_seconds.get())
            except ValueError:
                raise ValueError('等待人數與重複間隔請填整數。') from None
            if threshold is not None and not 0 <= threshold <= 100000:
                raise ValueError('等待人數需為 0～100000。')
            if not 10 <= seconds <= 86400:
                raise ValueError('重複間隔需為 10～86400 秒。')
            if enabled.get() and not events and not cloudflare.get() and threshold is None:
                raise ValueError('請至少選擇一種通知事件。')
            return {'enabled': enabled.get(), 'webhook_url': url, 'events': events,
                    'cloudflare_enabled': cloudflare.get(),
                    'cloudflare_popup': cloudflare_popup.get(),
                    'ahead_threshold': threshold, 'repeat_enabled': repeat.get(), 'repeat_seconds': seconds}

        def bot_values():
            from discord_bot import bot_config
            value = {'bot_enabled': bot_enabled.get(), 'bot_token': bot_token.get().strip(),
                     'bot_channel_id': bot_channel.get().strip(), 'bot_owner_id': bot_owner.get().strip()}
            bot_config(value)  # Raises a readable error when enabled with bad fields.
            return value

        def save():
            try:
                value = {**config, **values(), **bot_values()}
                save_json(self.runtime / 'discord.json', value)
                spawn_notifier(self.runtime)
            except Exception as error:
                messagebox.showerror('Discord 設定', str(error), parent=dialog)
                return
            self.notice.set('Discord 設定已儲存，立即生效。')
            dialog.destroy()

        def test():
            try:
                url = values(True)['webhook_url']
            except ValueError as error:
                messagebox.showerror('Discord 設定', str(error), parent=dialog)
                return
            def send():
                import asyncio
                import aiohttp
                from notifications import send_webhook
                async def run():
                    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
                        return await send_webhook(session, url, {'content': 'Kuji Desk：Discord Webhook 測試通知成功！', 'allowed_mentions': {'parse': []}})
                try:
                    return asyncio.run(run())
                except Exception:
                    return {'ok': False}
            self.notice.set('正在發送 Discord 測試通知…')
            self.submit('discord-test', send)

        self.button(actions, '發送測試通知', test).pack(side='left')
        self.button(actions, '儲存設定', save, primary=True, bg=GREEN, fg=ON_ACCENT).pack(side='right')
        self.button(actions, '取消', dialog.destroy).pack(side='right', padx=8)
