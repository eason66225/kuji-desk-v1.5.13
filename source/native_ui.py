"""Native Windows/Tk UI. Queue automation stays in the authenticated local service."""
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import queue
import time
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from urllib.parse import parse_qs, urlencode, urlparse
from manager import entry_url, ORIGIN, LIST_PATH, DETAIL_PATH
from windows_focus import find_account_window, activate_account_window, should_minimize, minimize_account_window, foreground_window

from ui_client import Client, VERSION
from kuji_site import INVENTORY_SECONDS, validate_requeue_rules
from native_discord import DiscordSettingsMixin
from native_logs import LogsMixin
UI_VERSION='1.5.73'
# Phases where stopping the service would interrupt a live website queue.
LIVE_PHASES={'opening','submitting','waiting','ready','leaving'}
from ui_theme import BG, PANEL, TEXT, MUTED, LIME, RED, GREEN, ON_ACCENT, DISABLED_BG, DISABLED_FG, COLORS


def detected_product_url(account):
    if not account.get('opened'):
        raise ValueError('請先開啟此帳號的 Chrome 並選擇商品。')
    import html
    current = urlparse(html.unescape(account.get('url') or ''))
    if current.scheme != 'https' or current.netloc != 'on-line.1kuji.com':
        raise ValueError('請先在此帳號的 Chrome 開啟一番賞商品或選箱頁。')
    if current.path == DETAIL_PATH:
        current = current._replace(path=LIST_PATH, query=urlencode({'pid':parse_qs(current.query).get('pid',[''])[0], 'pno':1}))
    url, pid = entry_url(current.geturl())
    if not pid or current.path not in {LIST_PATH, '/Form/Product/ProductDetail.aspx'}:
        raise ValueError('尚未讀到商品，請先在此帳號的 Chrome 選擇商品。')
    return url


def stamp(value):
    return time.strftime('%H:%M:%S',time.localtime(value/1000)) if value else '—'


class NativeUI(DiscordSettingsMixin, LogsMixin):
    def __init__(self,runtime,root=None,connect=True):
        self.runtime=Path(runtime);self.client=Client(runtime)
        self.root=root or tk.Tk();self.root.title('suto 1 ban kuji · 獨立視窗 v'+UI_VERSION)
        self.activated_at=0.0
        self.last_foreground=(None,0.0)  # Last window other than this helper that was active, and when.
        self.root.bind('<Activate>',lambda event:setattr(self,'activated_at',time.monotonic()) if event.widget is self.root else None,add='+')
        if os.name=='nt':self.root.after(200,self.track_foreground)
        self.root.geometry('1280x980');self.root.minsize(1080,850);self.root.configure(bg=BG)
        self.icon=tk.PhotoImage(file=str(Path(__file__).with_name('logo.png')))
        self.root.iconphoto(True,self.icon)
        self.pool=ThreadPoolExecutor(max_workers=5);self.results=queue.Queue()
        self.service_version=None
        self.accounts={};self.cards={};self.busy=set();self.polling=False;self.closed=False
        self.monitor_color={}  # T-009：記住每張卡監看鈕當下該用的綠或紅
        try:
            self.cloudflare_popups=json.loads((self.runtime/'cloudflare-popups.json').read_text(encoding='utf-8'))
        except (OSError,ValueError):
            self.cloudflare_popups={}
        self.connection=tk.StringVar(value='正在連接背景服務…')
        self.notice=tk.StringVar(value='關閉此視窗不會自動退出網站隊伍。')
        self.count=tk.StringVar(value='70');self.low=tk.StringVar(value='2.2');self.high=tk.StringVar(value='4.5')
        self.entry_refresh=tk.BooleanVar(value=True)
        self.auto_refresh_inv=tk.BooleanVar(value=True)
        self.requeue_prizes=tk.StringVar(value='');self.requeue_ahead=tk.StringVar(value='')
        self.inventory_seconds=tk.StringVar(value=str(INVENTORY_SECONDS))
        self.last_auto_inv_time=time.time()
        self.load_settings()
        self.setup_styles();self.build()
        self.render({'loginOnly':True, 'accounts':[]})
        self.root.protocol('WM_DELETE_WINDOW',self.close)
        self.root.after(100,self.drain)
        self.connect=connect
        if connect:
            self.submit('service',self.start_with_ui)
            self.root.after(600,self.poll)

    def setup_styles(self):
        style=ttk.Style(self.root);style.theme_use('clam')
        style.configure('Treeview',background='#121923',fieldbackground='#121923',foreground=TEXT,
                        borderwidth=0,bordercolor='#2a3543',lightcolor='#121923',darkcolor='#121923',
                        rowheight=26,font=('Microsoft JhengHei UI',10))
        style.configure('Treeview.Heading',background='#202c3a',foreground=MUTED,relief='flat',borderwidth=0,
                        bordercolor='#202c3a',lightcolor='#202c3a',darkcolor='#202c3a',font=('Microsoft JhengHei UI',10))
        style.layout('Treeview',[('Treeview.treearea',{'sticky':'nswe'})])
        style.configure('Vertical.TScrollbar',background='#314253',troughcolor='#121923',borderwidth=0,
                        bordercolor=PANEL,lightcolor='#314253',darkcolor='#314253',arrowcolor=MUTED,width=11)
        # Clam inherits light active/pressed heading colors unless each state
        # is mapped explicitly. Do not let hover fall back to system white.
        heading_states=['disabled','pressed','active','focus']
        style.map('Treeview.Heading',
                  background=[(state,'#202c3a') for state in heading_states],
                  foreground=[(state,MUTED) for state in heading_states],
                  bordercolor=[(state,'#202c3a') for state in heading_states],
                  lightcolor=[(state,'#202c3a') for state in heading_states],
                  darkcolor=[(state,'#202c3a') for state in heading_states],
                  relief=[(state,'flat') for state in heading_states])
        style.map('Treeview',background=[('selected','#334c60')],
                  foreground=[('selected',TEXT)])
        style.map('Vertical.TScrollbar',
                  background=[('disabled','#263442'),('pressed','#3b5064'),('active','#3b5064')],
                  arrowcolor=[('disabled','#69788a'),('active',MUTED),('pressed',MUTED)],
                  bordercolor=[('active',PANEL),('pressed',PANEL)],
                  lightcolor=[('active','#3b5064'),('pressed','#3b5064')],
                  darkcolor=[('active','#3b5064'),('pressed','#3b5064')])

    def label(self,parent,text=None,var=None,size=11,color=TEXT,bold=False,**kwargs):
        kwargs.setdefault('anchor','w')
        return tk.Label(parent,text=text,textvariable=var,bg=parent.cget('bg'),fg=color,
                        font=('Microsoft JhengHei UI',size,'bold' if bold else 'normal'),**kwargs)

    def style_toggle(self, b, enabled, color=None):
        """T-009：監看類切換鈕的啟用／停用外觀。停用時改中性底，避免綠／紅底配灰字讀不到。"""
        if enabled:
            b.config(state='normal', bg=color, activebackground=color,
                     fg=ON_ACCENT, activeforeground=ON_ACCENT, cursor='hand2')
        else:
            b.config(state='disabled', bg=DISABLED_BG, activebackground=DISABLED_BG,
                     disabledforeground=DISABLED_FG, cursor='arrow')

    def button(self,parent,text,command,primary=False,bg=None,fg=None):
        btn_bg = bg or (LIME if primary else '#283648')
        btn_fg = fg or ('#16220d' if primary else TEXT)
        return tk.Button(parent,text=text,command=command,bg=btn_bg,
                         fg=btn_fg,activebackground=btn_bg,
                         activeforeground=btn_fg,highlightthickness=0,
                         disabledforeground='#6b7786',relief='flat',padx=10,pady=7,
                         font=('Microsoft JhengHei UI',10,'bold' if bg or primary else 'normal'),cursor='hand2')

    def build(self):
        # The old 設定／工具 menu bar only duplicated buttons in the header and settings area; removed.
        self.root.bind('<F5>', lambda e: self.reload_gui())

        header=tk.Frame(self.root,bg=BG);header.pack(fill='x',padx=24,pady=(18,12))
        self.label(header,'suto 1 ban kuji',size=22,color=LIME,bold=True).pack(side='left')
        self.label(header,'三個帳號 · 獨立 Windows 視窗',color=MUTED).pack(side='left',padx=20)
        self.button(header,'執行紀錄',self.show_logs).pack(side='right',padx=4)
        self.button(header,'重新啟動服務',self.restart_service).pack(side='right')
        self.btn_control = self.button(header,'開啟背景服務',self.toggle_control,bg=GREEN,fg=ON_ACCENT)
        self.btn_control.pack(side='right',padx=8)
        self.button(header,'🔔 DC Webhook 設定',self.discord_settings,bg='#2b3d52',fg='#ffffff').pack(side='right')
        self.label(self.root,var=self.connection,color=MUTED,anchor='w').pack(fill='x',padx=24)
        settings=tk.Frame(self.root,bg=PANEL,padx=16,pady=12);settings.pack(fill='x',padx=24,pady=12)
        for col,(label,var) in enumerate([('目標籤數',self.count),('最短秒數',self.low),('最長秒數',self.high)],1):
            self.label(settings,label,size=10,color=MUTED).grid(row=0,column=col,sticky='w')
            tk.Entry(settings,textvariable=var,width=8,bg='#101720',fg=TEXT,insertbackground=TEXT,
                     relief='flat').grid(row=1,column=col,padx=5,ipady=7)
        settings.columnconfigure(0,weight=1)
        self.button(settings,'停止全部監看',lambda:self.batch('stop'),bg=RED,fg=ON_ACCENT).grid(row=2,column=1,columnspan=2,pady=(8,0))
        self.button(settings,'一起開始監看',lambda:self.batch('start'),bg=GREEN,fg=ON_ACCENT).grid(row=2,column=3,pady=(8,0))
        tk.Checkbutton(settings,text='啟用入場重新整理功能',variable=self.entry_refresh,bg=PANEL,fg=TEXT,
                       selectcolor=BG,activebackground=PANEL,activeforeground=TEXT).grid(row=0,column=0,sticky='w',pady=(4,0))
        tk.Checkbutton(settings,text='依查詢間隔自動重新讀取全部籤數',variable=self.auto_refresh_inv,bg=PANEL,fg=TEXT,
                       selectcolor=BG,activebackground=PANEL,activeforeground=TEXT).grid(row=1,column=0,sticky='w',pady=(4,0))
        self.button(settings,'更新全部籤數',lambda:self.batch('api_inventory')).grid(
            row=3,column=1,columnspan=2,padx=8,pady=(4,0))
        self.button(settings,'儲存秒數／監看設定',self.save_settings).grid(row=3,column=3,sticky='e',pady=(4,0))
        rules=tk.Frame(settings,bg=PANEL);rules.grid(row=2,column=0,rowspan=2,sticky='sw',pady=(8,0))  # Left of the buttons, under the checkboxes.
        for col,(label,var,width) in enumerate([('賞抽完就重排（例 A,B；空白＝不用）',self.requeue_prizes,16),
                                                ('前方超過幾人重排（空白＝不用）',self.requeue_ahead,8),
                                                ('賞數查詢間隔（秒，30–1800）',self.inventory_seconds,8)]):
            self.label(rules,label,size=10,color=MUTED).grid(row=0,column=col,sticky='w',padx=5)
            tk.Entry(rules,textvariable=var,width=width,bg='#101720',fg=TEXT,insertbackground=TEXT,
                     relief='flat').grid(row=1,column=col,sticky='w',padx=5,ipady=7)
        cards=tk.Frame(self.root,bg=BG);cards.pack(fill='both',expand=True,padx=24,pady=(0,12))
        for col,ident in enumerate('ABC'):
            cards.columnconfigure(col,weight=1,uniform='card');cards.rowconfigure(0,weight=1)
            f=tk.Frame(cards,bg=PANEL,padx=14,pady=12,highlightbackground='#2b3848',highlightthickness=1)
            f.grid(row=0,column=col,sticky='nsew',padx=(0,10 if col<2 else 0))
            title=self.label(f,f'{ident}   帳號 {ident}',size=16,color=COLORS[ident],bold=True);title.pack(anchor='w')
            phase=self.label(f,'未連接',color=MUTED);phase.pack(anchor='w',pady=(4,0))
            rank=self.label(f,'—',size=25,color=COLORS[ident],bold=True);rank.pack(anchor='w',pady=(12,0))
            box=self.label(f,'目前箱子：—',size=10,color=MUTED);box.pack(anchor='w')
            note=self.label(f,'',size=10,color=TEXT,anchor='nw',justify='left',wraplength=340,height=3);note.pack(fill='x',pady=(10,8))
            stock=self.label(f,'剩餘籤數：—',size=36,color=LIME,bold=True);stock.pack(anchor='w',pady=(4,2))
            tree=ttk.Treeview(f,columns=('prize','left'),show='headings',height=10)
            tree.heading('prize',text='賞別');tree.heading('left',text='剩餘／原始')
            tree.column('prize',width=95,stretch=True);tree.column('left',width=115,stretch=True,anchor='center')
            tree.tag_configure('even',background='#16202b')
            tree.tag_configure('odd',background='#121923')
            tree.tag_configure('zero',foreground='#c59772',background='#121923')
            tree.pack(fill='both',expand=True,pady=(8,4))
            updated=self.label(f,'尚未讀取箱子資訊',size=9,color=MUTED);updated.pack(anchor='w')
            actions=tk.Frame(f,bg=PANEL);actions.pack(fill='x',pady=(10,0))
            actions.columnconfigure(0,weight=1);actions.columnconfigure(1,weight=1)
            buttons={}
            for row,pair in enumerate([ [('open','開啟／登入'),('monitor','開始監看')],
                                        [('requeue','離開目前箱並監看'),('inspect','重新查看／修復')],
                                        [('rename','修改帳號名稱')],
                                        ]):
                for column,(action,text) in enumerate(pair):
                    b=self.button(actions,text,lambda i=ident,a=action:self.act(i,a),action=='monitor')
                    b.grid(row=row,column=column,columnspan=2 if len(pair)==1 else 1,sticky='ew',padx=2,pady=3);buttons[action]=b
            # Keep controls visible when the window is shorter; only the stock
            # table flexes and scrolls instead of pushing recovery buttons away.
            f.columnconfigure(0,weight=1);f.rowconfigure(6,weight=1)
            widgets=[title,phase,rank,box,note,stock,tree,updated,actions]
            for widget in widgets:
                widget.pack_forget()
            for row,widget in enumerate(widgets):
                widget.grid(row=row,column=0,sticky='nsew' if row==6 else 'ew',pady=3)
            scrollbar=ttk.Scrollbar(f,orient='vertical',command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.grid(row=6,column=1,sticky='ns')
            self.cards[ident]={'frame':f,'title':title,'phase':phase,'rank':rank,'box':box,'note':note,
                               'stock':stock,'tree':tree,'updated':updated,'buttons':buttons,'stock_key':None}
        self.label(self.root,var=self.notice,size=10,color=MUTED,anchor='w',justify='left').pack(fill='x',padx=24,pady=(0,14))

    def settings_stamp(self):
        try:
            return (self.runtime / 'ui-settings.json').stat().st_mtime_ns
        except OSError:
            return None

    def load_settings(self):
        settings_file = self.runtime / 'ui-settings.json'
        self.settings_seen = self.settings_stamp()
        if settings_file.exists():
            try:
                data = json.loads(settings_file.read_text(encoding='utf-8'))
                if 'count' in data: self.count.set(str(data['count']))
                if 'minSeconds' in data: self.low.set(str(data['minSeconds']))
                if 'maxSeconds' in data: self.high.set(str(data['maxSeconds']))
                if 'entryRefresh' in data: self.entry_refresh.set(bool(data['entryRefresh']))
                if 'autoRefreshInventory' in data: self.auto_refresh_inv.set(bool(data['autoRefreshInventory']))
                if 'requeuePrizes' in data: self.requeue_prizes.set(','.join(data['requeuePrizes'] or []))
                if 'requeueAhead' in data: self.requeue_ahead.set('' if data['requeueAhead'] is None else str(data['requeueAhead']))
                if 'inventorySeconds' in data: self.inventory_seconds.set(str(data['inventorySeconds']))
            except Exception:
                pass

    def save_settings(self, silent=False, apply=True):
        try:
            cfg = self.config()
            if cfg['minSeconds'] <= 0 or cfg['maxSeconds'] <= 0:
                raise ValueError('隨機等待秒數必須大於 0。')
            if cfg['minSeconds'] > cfg['maxSeconds']:
                raise ValueError('最短秒數不能大於最長秒數。')
            cfg.update(validate_requeue_rules(cfg))
            self.requeue_prizes.set(','.join(cfg['requeuePrizes']))
            settings_file = self.runtime / 'ui-settings.json'
            settings_file.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding='utf-8')
            self.settings_seen = self.settings_stamp()
            for ident,account in self.accounts.items() if apply else []:
                if 'config' not in account:
                    continue
                try:
                    saved = {**cfg, 'url':account.get('config',{}).get('url') or ORIGIN}
                    self.submit(ident, lambda i=ident,c=saved: self.client.call('action', {'id': i, 'action': 'config', **c}))
                except Exception:
                    pass
            if not silent:
                self.notice.set(f'已儲存監看設定：最短 {cfg["minSeconds"]} 秒，最長 {cfg["maxSeconds"]} 秒，目標 {cfg["count"]} 籤。')
                messagebox.showinfo('設定已儲存', f'監看秒數與設定已成功儲存！\n最短：{cfg["minSeconds"]} 秒\n最長：{cfg["maxSeconds"]} 秒\n目標籤數：{cfg["count"]} 籤', parent=self.root)
            return True
        except ValueError as e:
            if not silent:
                messagebox.showerror('設定錯誤', str(e), parent=self.root)
            return False

    def config(self):
        return {'url':ORIGIN,'count':int(self.count.get()),'minSeconds':float(self.low.get()),
                'maxSeconds':float(self.high.get()),'autoResumeSoldOut':True,
                'entryRefresh':self.entry_refresh.get(),
                'autoRefreshInventory':self.auto_refresh_inv.get(),
                'requeuePrizes':self.requeue_prizes.get(),'requeueAhead':self.requeue_ahead.get().strip() or None,
                'inventorySeconds':self.inventory_seconds.get().strip()}

    def submit(self,key,function):
        if key in self.busy:return
        self.busy.add(key)
        future=self.pool.submit(function)
        future.add_done_callback(lambda result:self.results.put((key,result)))

    def drain(self):
        if self.closed:return
        while True:
            try:key,future=self.results.get_nowait()
            except queue.Empty:break
            self.busy.discard(key)
            try:
                result=future.result()
                if key=='poll':self.render(result)
                elif isinstance(result,dict) and result.get('minimizeWindow'):
                    minimize_account_window(result['minimizeWindow'])
                    self.notice.set('已縮小帳號 '+key+' 的 Chrome 視窗；再按一次切回。')
                elif isinstance(result,dict) and result.get('focusWindow'):
                    activate_account_window(result['focusWindow'])
                    self.notice.set('已切回帳號 '+key+' 的 Chrome 視窗。')
                elif isinstance(result,dict) and result.get('inventoryError'):
                    message=f'帳號 {result["id"]} 籤數更新未成功：{result["inventoryError"]}（保留上次資料）'
                    self.notice.set(message)
                    if getattr(self,'log_window',None) is not None and self.log_window.winfo_exists():
                        self.add_log(result['id'],{'at':round(time.time()*1000),'message':message})
                elif key=='discord-test':
                    text='測試通知已送出。' if result.get('ok') else '測試通知未成功，請確認 Webhook 與網路連線。'
                    self.notice.set(text);messagebox.showinfo('Discord 通知',text,parent=self.root)
                elif isinstance(result,dict) and result.get('pending'):
                    self.notice.set('離箱並重排已受理，請查看帳號狀態或執行紀錄；勿重複操作。')
                elif key!='service':self.notice.set('操作完成：'+key)
            except Exception as error:
                if key=='poll':
                    self.render({'loginOnly':True, 'accounts':[]})
                else:self.notice.set(str(error));messagebox.showerror('Kuji Desk',str(error),parent=self.root)
        self.root.after(100,self.drain)

    def reload_gui(self):
        self.notice.set('正在重新整理介面與更新籤數…')
        self.batch('api_inventory')
        self.submit('poll',lambda:self.client.call(timeout=3))

    def track_foreground(self):
        """Remember the last other active window, so the window button knows what the person saw."""
        if self.closed:return
        try:
            current=foreground_window()
            if current and current!=int(self.root.wm_frame(),16):
                self.last_foreground=(current,time.monotonic())
        except (OSError,ValueError,tk.TclError):
            pass
        self.root.after(200,self.track_foreground)

    def poll(self):
        if self.closed:return
        now = time.time()
        try:
            every=max(30,int(float(self.inventory_seconds.get())))
        except ValueError:
            every=INVENTORY_SECONDS
        if self.auto_refresh_inv.get() and (now - self.last_auto_inv_time >= every):
            self.last_auto_inv_time = now
            self.batch('api_inventory')
        self.follow_remote_settings()
        self.submit('poll',lambda:self.client.call(timeout=3))
        self.root.after(1000,self.poll)

    def follow_remote_settings(self):
        # T-037: the phone console saves the same ui-settings.json; show its values here too, unless the
        # person is typing in this form right now (their edit wins when they press 儲存).
        stamp = self.settings_stamp()
        if stamp is None or stamp == getattr(self, 'settings_seen', None):
            return
        try:
            focus = self.root.focus_get()
        except (KeyError, tk.TclError):
            focus = None
        if isinstance(focus, (tk.Entry, ttk.Entry)):
            return
        self.load_settings()
        self.notice.set('已載入手機主控台儲存的監看設定。')

    def show_cloudflare_alerts(self):
        from notifications import cloudflare_event_key, save_json
        try:
            config=json.loads((self.runtime/'discord.json').read_text(encoding='utf-8'))
        except (OSError,ValueError):
            return
        if not config.get('cloudflare_popup', False):
            return
        labels=[]
        for account in self.accounts.values():
            key=cloudflare_event_key(account)
            if key and key not in self.cloudflare_popups:
                self.cloudflare_popups[key]=round(time.time()*1000)
                labels.append(str(account.get('label') or account['id'])+'（'+account['id']+'）')
        if not labels:
            return
        self.cloudflare_popups=dict(list(self.cloudflare_popups.items())[-1000:])
        try:
            save_json(self.runtime/'cloudflare-popups.json',self.cloudflare_popups)
        except OSError:
            self.notice.set('驗證提示紀錄無法儲存，重開介面後可能再次提示。')
        dialog=tk.Toplevel(self.root)
        dialog.title('Cloudflare 需要真人驗證')
        dialog.configure(bg=PANEL)
        self.label(dialog,'需要驗證的帳號：'+ '、'.join(labels),size=13,bold=True,
                   wraplength=460).pack(padx=24,pady=(24,12))
        self.label(dialog,'自動監看已暫停。請切回該帳號的 Chrome 視窗，由你手動完成驗證後，再重新啟動監看。',
                   wraplength=460).pack(padx=24,pady=(0,20))
        self.button(dialog,'知道了',dialog.destroy,True).pack(padx=24,pady=(0,24))
        dialog.lift()
        dialog.bell()

    def render(self,state):
        version=state.get('version','?')
        self.service_version=version
        login_only = state.get('loginOnly', False)
        self.control_active = not login_only
        color = GREEN if login_only else RED
        self.btn_control.config(text='開啟背景服務' if login_only else '關閉背景服務',
                                bg=color, fg=ON_ACCENT, activebackground=color, activeforeground=ON_ACCENT)
        status='已連線' if version==VERSION else '舊版背景服務正在執行，請按右上角「重新啟動服務」套用新版。'
        try:
            dc=json.loads((self.runtime/'discord-status.json').read_text(encoding='utf-8'))
            discord='DC 通知已連接' if dc.get('enabled') and dc.get('connected') else 'DC 通知未連接'
        except (OSError,ValueError):discord='DC 通知未設定'
        connection = f'服務 v{version}：{status}　｜　{discord}'
        if login_only:
            connection = '背景服務已關閉。請先重新開啟服務，或自行開啟 Chrome 視窗手動登入。'
            if version not in {'?', VERSION}:
                connection += ' 登入服務有新版，請按「重新啟動服務」套用。'
        self.connection.set(f'獨立介面 v{UI_VERSION}　｜　{connection}')
        self.accounts={a['id']:a for a in state.get('accounts',[])}
        self.show_cloudflare_alerts()
        self.refresh_logs()
        for ident,c in self.cards.items():
            if ident not in self.accounts:
                c['buttons']['open'].config(text='開啟／登入',state='normal' if ident not in self.busy else 'disabled')
                for action in ('monitor','inspect','requeue','rename'):
                    c['buttons'][action].config(state='disabled')
                # T-009：沒有帳號資料時，監看鈕不可留著前次的綠／紅底
                self.style_toggle(c['buttons']['monitor'], False)
                continue
            a = self.accounts[ident]
            c=self.cards[ident];c['title'].config(text=f'{ident}   '+a['label']);c['phase'].config(text='●  '+a['phaseLabel'],fg=LIME if a['phase']=='ready' else '#ffbe84' if a['phase']=='uncertain' else MUTED)
            rank='輪到你了！' if a['phase']=='ready' else f'前方 {a["queueAhead"]} 人' if a.get('queueAhead') is not None else '尚未排入隊伍'
            c['rank'].config(text=rank,font=('Microsoft JhengHei UI',25 if a.get('queueAhead') is not None or a['phase']=='ready' else 18,'bold'))
            from urllib.parse import urlparse,parse_qs
            current_id=parse_qs(urlparse(a.get('url') or '').query).get('lbdid',[''])[0]
            target=a.get('target') or {}
            box=current_id[:5] if current_id else str(target.get('seq') or '—')
            c['box'].config(text='目前視窗箱號：'+box)
            c['note'].config(text=a['note'],wraplength=max(270,c['frame'].winfo_width()-30))
            stock=a.get('inventory') or {}
            rem=stock.get('remaining')
            is_api = stock.get('source') == 'api'
            rem_str = f'{rem} 枚' if rem is not None else '—'
            c['stock'].config(text=f'剩餘籤數：{rem_str}',fg='#ff6b6b' if rem==0 else LIME if rem is not None else MUTED,font=('Microsoft JhengHei UI',36,'bold'))
            stock_key=json.dumps(stock.get('prizes',[]),sort_keys=True)
            if stock_key!=c['stock_key']:
                c['stock_key']=stock_key
                c['tree'].delete(*c['tree'].get_children())
                for i,prize in enumerate(stock.get('prizes',[])):
                    c['tree'].insert('', 'end',values=(prize['label'],f'{prize["remaining"]} / {prize["total"]}'),tags=('zero' if prize['remaining']==0 else 'even' if i%2==0 else 'odd',))
            if is_api:
                c['updated'].config(text='已更新 '+stamp(stock.get('readAt')),fg=LIME)
            else:
                c['updated'].config(text='頁面讀取 '+stamp(stock.get('readAt')),fg=MUTED)
            is_monitoring = bool(a.get('canStop'))
            c['buttons']['monitor'].config(
                text='停止監看' if is_monitoring else '開始監看',
                font=('Microsoft JhengHei UI',10,'bold')
            )
            self.monitor_color[ident] = RED if is_monitoring else GREEN
            c['buttons']['open'].config(text='切回視窗' if a.get('opened') else '開啟／登入')
            enabled={'open':True,'monitor':a.get('canStart') or a.get('canStop'),
                     'inspect':a.get('canInspect'),
                     'requeue':not login_only and a.get('canRequeue'),
                     'rename':True}
            for action,b in c['buttons'].items():
                on = bool(enabled[action]) and ident not in self.busy
                if action=='monitor':
                    self.style_toggle(b, on, self.monitor_color.get(ident, GREEN))
                else:
                    b.config(state='normal' if on else 'disabled')


    def act(self,ident,action):
        if action == 'open' and os.name == 'nt' and self.accounts.get(ident, {}).get('opened'):
            # The card button reads 「切回視窗」 once Chrome is open; it must use the window toggle
            # below, not ask the service to open (which only ever brought Chrome forward).
            action = 'focus'
        if action == 'focus' and os.name == 'nt':
            # Read on the Tk thread at click time: was the person in that Chrome just before?
            now = time.monotonic()
            just_activated = now-getattr(self,'activated_at',0) < 1.5
            previous, seen_at = getattr(self,'last_foreground',(None,0.0))
            recent = just_activated or now-seen_at < 1.0
            def focus_account():
                window = find_account_window(self.runtime, ident)
                if should_minimize(window, recent and previous == window['hwnd']):
                    return {'minimizeWindow':window}
                self.client.call('action', {'id':ident, 'action':'focus'}, timeout=10)
                return {'focusWindow':window}
            self.submit(ident, focus_account)
            return
        if action == 'open' and not self.accounts.get(ident, {}).get('opened'):
            try:
                config = self.config()
            except ValueError:
                if self.control_active:
                    messagebox.showerror('設定','請輸入正確籤數與秒數。',parent=self.root)
                    return
                config = {}
            def open_dedicated_chrome():
                self.client.ensure_server(login_only=True)
                current = self.client.alive()
                if not current or current.get('version') != VERSION:
                    raise ValueError('目前仍是舊版服務，請於隊伍結束後重新啟動服務再測試。')
                account=next((a for a in current.get('accounts',[]) if a['id']==ident),{})
                opened_config={**config, 'url':account.get('config',{}).get('url') or ORIGIN}
                return self.client.call('action', {**opened_config, 'id':ident, 'action':'open'}, timeout=190)
            self.submit(ident, open_dedicated_chrome)
            return
        if action=='api_inventory':
            def refresh_selected_box():
                current=next((a for a in self.client.call()['accounts'] if a['id']==ident),{})
                if not current.get('canRefresh') or current.get('phase') in {'watching','opening','leaving'}:
                    return {'skipped':True}
                try:
                    return self.client.call('action',{'id':ident,'action':'api_inventory'})
                except Exception as error:
                    return {'inventoryError':str(error),'id':ident}
            self.submit(ident,refresh_selected_box)
            return
        if action=='monitor':action='stop' if self.accounts.get(ident,{}).get('canStop') else 'start'
        if action=='rename':
            self.rename(ident)
            return
        if self.service_version != VERSION and action in {'start','requeue','inspect','navigate','api_inventory'}:
            messagebox.showinfo('套用新版','目前背景服務仍是舊版。請先按右上角「重新啟動服務」套用新版；重啟可能中斷目前隊伍，請於重啟後自行確認。',parent=self.root)
            return
        confirms={'requeue':'會放棄此帳號原順位，再開始找新滿箱。若已輪到，會確認輪到提示、進入訂單內容確認頁，並按「購入キャンセル」及「はい」取消後返回選箱；不選籤或付款。是否繼續？',
                  'reset':'只清除助手任務，不會替你退出網站隊伍。確認已完成或退出隊伍？'}
        if action in confirms and not messagebox.askyesno('確認操作',confirms[action],parent=self.root):return
        try:
            config = self.config()
        except ValueError:
            if action != 'open' or self.control_active:
                messagebox.showerror('設定','請輸入正確籤數與秒數。',parent=self.root)
                return
            config = {}
        data = {**config, 'id':ident, 'action':action, 'confirmed':True}
        def send_action():
            if action == 'open':
                self.client.ensure_server(login_only=True)
            if action == 'start':
                current=next((a for a in self.client.call()['accounts'] if a['id']==ident),{})
                data['url']=detected_product_url(current)
            return self.client.call('action', data, timeout=190 if action == 'open' else 40)
        self.submit(ident, send_action)

    def batch(self,action):
        if action == 'start' and not self.save_settings(silent=True, apply=False):return
        if action == 'api_inventory':
            selected=[]
            for ident,a in self.accounts.items():
                if a.get('canRefresh') and a.get('phase') not in {'watching','opening','leaving'} and ident not in self.busy:
                    selected.append(ident);self.act(ident,'api_inventory')
            self.notice.set('正在重新讀取帳號籤數：'+ '、'.join(selected) if selected else '尚未選定箱子的帳號已略過，監看繼續。')
            return
        key={'start':'canStart','stop':'canStop','inventory':'canRefresh'}[action]
        selected=[]
        for ident,a in self.accounts.items():
            if a.get(key) and ident not in self.busy:
                selected.append(ident);self.act(ident,action)
        if action=='inventory':
            self.notice.set('正在以 F5 更新帳號：'+ '、'.join(selected) if selected else '目前沒有可更新的箱子頁面；請先開啟帳號的箱子視窗。')

    def restart_service(self):
        current = self.client.alive()
        if not current:
            self.notice.set('目前沒有背景服務需要重新啟動。')
            return
        if messagebox.askyesno('重新啟動整體服務','這會重新啟動背景服務以套用新版。三個獨立視窗可能會關閉、網站隊伍也可能中斷（帳號登入與設定會保留），重啟後請由你親自確認隊伍狀態。要繼續嗎？',parent=self.root):
            self.submit('service',self.client.restart_server)
            self.notice.set('正在重新啟動服務，請稍候…')

    def rename(self,ident):
        label=simpledialog.askstring('帳號名稱','輸入此帳號的顯示名稱：',initialvalue=self.accounts.get(ident,{}).get('label',ident),parent=self.root)
        if label:self.submit(ident,lambda:self.client.call('action',{'id':ident,'action':'label','label':label}))

    def toggle_control(self):
        alive = self.client.alive()
        if alive and not alive.get('loginOnly'):
            if messagebox.askyesno('關閉背景服務', '確定要關閉背景服務嗎？\n獨立視窗與網站隊伍連線將會中斷，帳號登入與設定會保留。', parent=self.root):
                try:
                    self.client.call('control', {'action': 'shutdown', 'confirmed': True})
                except Exception:
                    try:
                        self.client.stop_legacy_server()
                    except Exception:
                        pass
                self.notice.set('正在關閉背景服務…')
                self.render({'loginOnly':True, 'accounts':[]})
        else:
            self.notice.set('正在啟動背景服務…')
            def start_srv():
                try:
                    self.client.ensure_server()
                    self.notice.set('背景服務已啟動。')
                except Exception as e:
                    self.notice.set(f'啟動失敗：{e}')
            self.submit('service', start_srv)

    def start_with_ui(self):
        """The service follows the window: start it, or swap an old one while no queue is live."""
        current=self.client.alive()
        if current and current.get('version')!=VERSION:
            if any(a.get('phase') in LIVE_PHASES for a in current.get('accounts',[])):
                return  # render() keeps asking the person to restart after the queue ends.
            self.client.restart_server()
        self.client.ensure_server()

    def close(self):
        current=self.client.alive() if self.connect and not self.closed else None
        if current and not current.get('loginOnly'):
            live=[a.get('label') or a.get('id') for a in current.get('accounts',[]) if a.get('phase') in LIVE_PHASES]
            if live and not messagebox.askyesno('關閉助手','帳號 '+'、'.join(map(str,live))+' 正在排隊或已輪到。\n關閉助手會一起關閉背景服務，網站隊伍可能中斷。確定要關閉嗎？',parent=self.root):
                return
            try:
                self.client.call('control',{'action':'shutdown','confirmed':True},timeout=5)
            except Exception:
                try:self.client.stop_legacy_server()
                except Exception:pass  # Closing the window must still work.
        self.closed=True;self.pool.shutdown(wait=False,cancel_futures=True);self.root.destroy()

    def run(self):self.root.mainloop()
