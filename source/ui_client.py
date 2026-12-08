"""主視窗與本機背景服務之間的 HTTP 連線、啟動與停止服務。"""
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Lock
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from service_runtime import background_environment

# 主視窗與服務的相容版本；升版時與 manager.py 的 VERSION、native_ui.py 的 UI_VERSION 一起改。
VERSION='1.5.70'


class Client:
    def __init__(self,runtime):
        self.runtime=Path(runtime)
        self.server_lock=Lock()

    def call(self,path='state',data=None,timeout=40):
        auth=json.loads((self.runtime/'panel-session.json').read_text(encoding='utf-8'))
        headers={'Authorization':'Bearer '+auth['token']}
        body=None
        if data is not None:
            headers['Content-Type']='application/json';body=json.dumps(data).encode()
        try:
            with urlopen(Request('http://127.0.0.1:18766/api/'+path,data=body,headers=headers),timeout=timeout) as response:
                return json.load(response)
        except HTTPError as error:
            try: message=json.loads(error.read()).get('error','操作失敗')
            except (ValueError,AttributeError):message='目前服務版本不支援此操作，請按「重新啟動服務」套用新版。'
            raise ValueError(message) from None
        except TimeoutError:
            action=(data or {}).get('action',path)
            raise ValueError(f'背景服務等候逾時（{action}）；操作結果尚未確認，請查看執行紀錄，勿重複操作。') from None

    def alive(self):
        try:return self.call(timeout=2)
        except Exception:return None

    def spawn_server(self, login_only=False):
        command=([sys.executable,'--server'] if getattr(sys,'frozen',False)
                 else [sys.executable,str(Path(__file__).with_name('manager.py'))])
        log=(self.runtime/'native-server.log').open('a',encoding='utf-8')
        command += ['--runtime', str(self.runtime), '--no-browser']
        if login_only:
            command.append('--login-only')
        subprocess.Popen(command,stdin=subprocess.DEVNULL, env=background_environment(),
            stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)

    def ensure_server(self, login_only=False):
        with self.server_lock:
            current = self.alive()
            if not current:
                self.spawn_server(login_only=login_only)
                for _ in range(40):
                    current = self.alive()
                    if current:
                        break
                    time.sleep(.25)
                else:
                    raise ValueError('背景服務未成功啟動，請查看 Runtime 的 native-server.log。')
            if current.get('loginOnly') and not login_only:
                self.call('control', {'action':'resume'})

    def restart_server(self):
        current=self.alive()
        login_only = bool(current and current.get('loginOnly'))
        if current:
            if 'loginOnly' in current or current.get('version')==VERSION:
                self.call('control',{'action':'shutdown','confirmed':True})
            else:
                self.stop_legacy_server()
            for _ in range(120):
                if not self.alive():break
                time.sleep(.25)
            else:raise ValueError('舊服務尚未停止，沒有啟動另一份服務。')
        self.ensure_server(login_only=login_only)

    def stop_legacy_server(self):
        # Only the authenticated service's recorded PID owning our local port.
        pid=int((self.runtime/'manager.pid').read_text(encoding='utf-8-sig').strip())
        script=(f'$p=Get-CimInstance Win32_Process -Filter "ProcessId = {pid}"; '
                '$o=@(Get-NetTCPConnection -LocalPort 18766 -State Listen -ErrorAction SilentlyContinue); '
                '[pscustomobject]@{Pid=$p.ProcessId;Name=$p.Name;Command=$p.CommandLine;Owners=@($o.OwningProcess)} | ConvertTo-Json -Compress')
        flags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
        raw=subprocess.check_output(['powershell.exe','-NoProfile','-Command',script],creationflags=flags)
        process=json.loads(raw.decode('utf-8-sig',errors='replace'))
        command=str(process.get('Command','')).lower().replace('\\','/')
        own_command=('kuji-manager/manager.py' in command or 'kujidesk.exe' in command)
        if process.get('Pid')!=pid or pid not in process.get('Owners',[]) or not own_command:
            raise ValueError('無法確認舊版背景服務的程序身分，未強制關閉。')
        subprocess.run(['taskkill.exe','/PID',str(pid),'/T','/F'],check=True,
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=flags)
