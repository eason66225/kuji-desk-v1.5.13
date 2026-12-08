"""The run-log window: per-account event history grouped by box (split out of native_ui.py in 1.5.72).

NativeUI mixes this in; it uses self.root, self.runtime, self.accounts, self.notice, self.label and self.button.
"""
import json
import time
import tkinter as tk
from tkinter import ttk

from ui_theme import PANEL, MUTED


class LogsMixin:
    def show_logs(self):
        existing = getattr(self, 'log_window', None)
        if existing is not None and existing.winfo_exists():
            existing.lift()
            return
        dialog = tk.Toplevel(self.root)
        self.log_window = dialog
        dialog.title('監看與排隊執行紀錄')
        dialog.geometry('1000x560')
        dialog.configure(bg=PANEL)
        self.label(dialog, '選擇籤筒查看歷史 · 每頁最近 500 筆 · 自動更新', color=MUTED).pack(anchor='w',padx=12,pady=10)
        tabs = ttk.Notebook(dialog)
        tabs.pack(fill='both',expand=True,padx=12,pady=10)
        self.log_trees = {}
        self.log_records = {i:[] for i in 'ABC'}
        self.log_filters = {}
        self.log_loading = True
        self.log_seen = {i:set() for i in 'ABC'}
        for ident in 'ABC':
            frame=tk.Frame(tabs,bg=PANEL)
            tabs.add(frame,text=ident+' · '+self.accounts.get(ident,{}).get('label',ident))
            toolbar=tk.Frame(frame,bg=PANEL);toolbar.pack(fill='x',pady=6)
            choice=ttk.Combobox(toolbar,state='readonly',values=['全部紀錄'])
            choice.set('全部紀錄');choice.pack(side='left',fill='x',expand=True)
            self.log_filters[ident]=choice
            choice.bind('<<ComboboxSelected>>',lambda e,i=ident:self.draw_logs(i))
            self.button(toolbar,'上一個籤筒',lambda i=ident:self.previous_box_log(i)).pack(side='left',padx=6)
            tree=ttk.Treeview(frame,columns=('time','message'),show='headings')
            tree.heading('time',text='時間');tree.heading('message',text='步驟／結果／耗時')
            tree.column('time',width=170,stretch=False);tree.column('message',width=760)
            scroll=ttk.Scrollbar(frame,orient='vertical',command=tree.yview)
            tree.configure(yscrollcommand=scroll.set)
            scroll.pack(side='right',fill='y');tree.pack(fill='both',expand=True)
            self.log_trees[ident]=tree
            try:
                with (self.runtime/f'events-{ident}.jsonl').open(encoding='utf-8') as stream:
                    for line in stream:
                        try:self.add_log(ident,json.loads(line))
                        except (ValueError,KeyError,TypeError):pass
            except OSError:pass
        self.log_loading = False
        self.refresh_logs()
        for ident in 'ABC':self.draw_logs(ident)

    @staticmethod
    def log_box_label(event):
        if not event.get('boxId'):return '未分類／尚未選箱'
        box = f'BOX-{event["boxSeq"]:05d}' if event.get('boxSeq') is not None else 'BOX-'+event['boxId'][:5]
        return f'{box} · {event.get("pid") or "商品未知"} · {event["boxId"]}'

    def add_log(self,ident,event):
        key=(event['at'],event['message'])
        if key in self.log_seen[ident]:return
        self.log_seen[ident].add(key)
        self.log_records[ident].append(event)
        if not self.log_loading:self.draw_logs(ident)

    def draw_logs(self,ident):
        records=self.log_records[ident]
        labels=list(dict.fromkeys(self.log_box_label(e) for e in reversed(records)))
        choice=self.log_filters[ident]
        choice.configure(values=['全部紀錄']+labels)
        selected=choice.get()
        rows=[e for e in records if selected=='全部紀錄' or self.log_box_label(e)==selected][-500:]
        tree=self.log_trees[ident]
        tree.delete(*tree.get_children())
        for event in rows:
            at=event['at']
            label=time.strftime('%m-%d %H:%M:%S',time.localtime(at/1000))+f'.{at%1000:03d}'
            tree.insert('', 'end',values=(label,event['message']))
        if tree.get_children():tree.see(tree.get_children()[-1])

    def previous_box_log(self,ident):
        labels=list(dict.fromkeys(self.log_box_label(e) for e in reversed(self.log_records[ident]) if e.get('boxId')))
        current=(self.accounts.get(ident,{}).get('target') or {}).get('id')
        previous=next((label for label in labels if not current or not label.endswith(' · '+current)),None)
        if previous:
            self.log_filters[ident].set(previous);self.draw_logs(ident)
        else:self.notice.set('目前沒有可辨識的上一個籤筒紀錄；舊紀錄可在「全部紀錄」查看。')

    def refresh_logs(self):
        dialog=getattr(self,'log_window',None)
        if dialog is None or not dialog.winfo_exists():return
        for ident,a in self.accounts.items():
            for event in a.get('events',[]):self.add_log(ident,event)
