# Kuji Desk 開發說明

本檔說明怎麼開發、測試與打包。功能介紹請看 [根目錄 README](../README.md)，模組與資料流請看 [ARCHITECTURE.md](ARCHITECTURE.md)。

## 環境

- Windows、Python 3.13、Google Chrome。依賴版本見 `requirements.txt`：aiohttp、playwright、beautifulsoup4。
- 使用系統安裝的 Chrome，不需要下載 Playwright 的 Chromium。

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python desktop.py
```

製作A 的本機環境使用 `Documents/Codex/PrintLab/Runtime/kuji-manager/venv/Scripts/python.exe`。系統 Python 沒有安裝依賴，不能拿來跑測試或打包。

## 入口

| 命令 | 作用 |
|---|---|
| `desktop.py` | 開主視窗（Tk）；需要時自動啟動背景服務 |
| `desktop.py --server` | 背景服務（本機 aiohttp，127.0.0.1:18766） |
| `desktop.py --notifier` | 通知程序（Webhook 通知、Discord 遙控，並帶起 Tailscale 手機面板） |
| `desktop.py --remote-panel` | 單獨執行手機面板（127.0.0.1:18767），測試用 |
| `desktop.py --self-test <輸出檔>` | 打包後的自我檢查：Playwright 驅動、web 資源、Tk |

## 檢查與測試

```powershell
.venv/Scripts/python -m py_compile kuji_site.py account.py account_cloudflare.py account_queue.py account_inventory.py account_requeue.py manager.py ui_client.py native_ui.py native_discord.py native_logs.py ui_theme.py notifications.py discord_bot.py remote_panel.py desktop.py
.venv/Scripts/python -m unittest discover -s . -p "test_*.py"
```

- 離線全套目前有 171 項，約 15 秒。依專案規則，**跑測試前要先問本人**。
- `test_properties.py` 是屬性與窮舉測試，對應 [INVARIANTS.md](INVARIANTS.md)。
- 離線通過不等於實站成功，不能把兩者混為一談。

## 打包

```powershell
.venv/Scripts/python -m pip install pyinstaller==6.22.3
.venv/Scripts/python build_exe.py --share
```

產物會放在上一層的 `KujiDesk-share-v<UI_VERSION>/KujiDesk.exe`。分享包不包含 Runtime 或任何私人設定。

## 升版

版本號分散在三個地方，必須一起改：

- `manager.py` 的 `VERSION`（服務版本）
- `ui_client.py` 的 `VERSION`（主視窗連線時的相容版本）
- `native_ui.py` 的 `UI_VERSION`（視窗標題與分享資料夾名稱）

`test_properties.py` 會檢查這三個值是否相同。改動 `source/` 之後，要重算根目錄的 `SOURCE-SHA256.json`。

## 保留但不是現行入口的檔案

- `web/`：舊網頁面板。本機 API 仍會提供這些頁面，自我檢查也會檢查它們，所以不要刪。
- `browser-box-scan/`：舊的獨立擴充套件。
- `queue-flow-demo.html`：流程示意頁。
- 舊的 `*.bak` 備份已移出；要看舊版請用 git 歷史（`git log -- source/manager.py`）。
- `start.cmd`：從來源只啟動背景服務（`manager.py`），需要時會自動建立 Runtime 的 venv。
- `開啟桌面總控.bat`：用 Runtime 的 venv，從來源開主視窗。
