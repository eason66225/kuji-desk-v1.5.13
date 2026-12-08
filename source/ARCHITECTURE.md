# Kuji Desk 架構說明

更新：2026-12-07（來源 v1.5.63：v1.5.60 加上 T-027 拆分、T-028 屬性測試、T-029 自動重排條件）。本檔描述的是目前來源；換版、套用和驗證狀態，以根目錄 HANDOFF.md 的最新紀錄為準。

## 程序與資料流

```mermaid
flowchart LR
    User[本人] --> GUI[主視窗 Tk<br/>native_ui.py]
    Phone[手機 Discord] <-->|Gateway／REST，家裡主動連出| Discord[Discord]
    GUI -->|ui_client.Client<br/>Bearer token| Server[背景服務 aiohttp<br/>127.0.0.1:18766<br/>manager.py]
    Worker[通知程序<br/>notifications.py＋discord_bot.py＋remote_panel.py] -->|同一個本機 API| Server
    Worker -->|Webhook／Bot| Discord
    Phone[手機（Tailscale）] -->|tailscale serve HTTPS| Worker
    Server --> Acc[Account A／B／C<br/>account*.py]
    Acc -->|Playwright CDP<br/>19231～19233| Chrome[專用 Chrome A／B／C<br/>plain_chrome.py]
    Chrome -->|頁內同源 fetch／網站原有操作| Site[一番賞網站]
    GUI --> Runtime[(本機 Runtime)]
    Server --> Runtime
    Worker --> Runtime
```

主視窗、背景服務和通知程序都是同一個 `KujiDesk.exe`，只是啟動參數不同（`desktop.py`、`--server`、`--notifier`）。三者各自有自己的生命週期：

- 關掉主視窗不會關掉服務，也不會離開網站的隊伍。
- 開助手時會自動啟動服務；關助手時會一併關服務，但如果有帳號正在排隊或已輪到，會先問你。
- 服務每 30 秒檢查一次，通知程序不在就補啟動。舊版的通知程序遇到新版服務，會自己結束。

## 模組責任

### 進入點與程序

| 檔案 | 責任 |
| --- | --- |
| desktop.py | EXE 進入點。預設開主視窗；`--server` 開背景服務、`--notifier` 開通知程序、`--self-test` 做打包後的自我檢查 |
| service_runtime.py | 找到已認證的 Runtime；先佔用 18766 埠，再發布 token；提供子程序的環境變數 |
| build_exe.py | 用 PyInstaller 打包成單一 EXE，不包含 Runtime 和私人設定 |

### 主視窗

| 檔案 | 責任 |
| --- | --- |
| native_ui.py | Tk 主視窗：帳號卡片、監看設定、非模態的驗證提示；`UI_VERSION` |
| native_discord.py | Discord 通知與手機遙控設定視窗（NativeUI 的 mixin） |
| native_logs.py | 執行紀錄視窗，依籤筒分組（NativeUI 的 mixin） |
| ui_theme.py | Tk 視窗共用顏色 |
| ui_client.py | `Client`：呼叫本機 API、啟動與停止服務、核對服務版本；`VERSION`（相容版本） |
| windows_focus.py | 「切回視窗」：找出帳號專用 Chrome 唯一的主視窗；行為和點工作列一樣，在前面就縮小，否則叫出 |

### 背景服務

| 檔案 | 責任 |
| --- | --- |
| manager.py | `Manager`：共用 Playwright、每 30 秒自動接回、關閉流程；`create_app` 提供本機 HTTP API（state、action、control、靜態頁）；`main`；`VERSION`。另外轉出舊名稱，讓舊程式和測試照常匯入 |
| kuji_site.py | 網站網址與路徑常數、頁面內執行的 JS（FETCH_BOX_HTML、FETCH_QUEUE_JSON）、各階段標籤、`list_url`／`entry_url`／`parse_boxes`／`select_box`／`validate_config`、Cloudflare 相關文字與常數 |
| account.py | `Account`：狀態、事件與持久化，開啟與接回 Chrome，開始（同一時間只會有一個）／停止／重設，監看新箱（`hunt`）。由下面四組功能合成 |
| account_cloudflare.py | `CloudflareMixin`：偵測驗證、暫停、自動重新整理一次、通過後接續；`reload_allowed`（決定能不能 F5） |
| account_queue.py | `QueueMixin`：入場限制頁、五分頁入場、進箱排隊、查詢前方人數、觀察隊伍 |
| account_inventory.py | `InventoryMixin`：讀選箱列表、箱子明細、配率；售完、付款逾時或指定賞歸零後接續 |
| account_requeue.py | `RequeueMixin`：輪到後走購入取消、退出入口、離箱後重新排隊 |
| plain_chrome.py | 啟動或連接各帳號的專用 Chrome（`Runtime/profiles-plain-chrome/A～C`，CDP 埠 19231～19233） |
| details.py | `READ_DETAIL` 讀取畫面上看得到的 DOM；解析自己的順位、籤數、各賞，並把「自己的順位」和「總等待人數」分開 |
| cloudflare_pause.py | 只在看到明確的真人驗證文字或 `cf-mitigated: challenge` 時，才判定為需要驗證 |

`Account` 的組成如下。這些分組只是把程式碼依功能分到不同檔案，狀態全部放在同一個 `Account` 物件上：

```
Account(CloudflareMixin, QueueMixin, InventoryMixin, RequeueMixin)
  account.py            狀態／開始／停止／監看
  account_cloudflare.py 驗證
  account_queue.py      入場／排隊
  account_inventory.py  查箱／配率
  account_requeue.py    離箱／重排
```

### 通知程序

| 檔案 | 責任 |
| --- | --- |
| notifications.py | 輪詢服務狀態、發送 Webhook、事件去重；一般異常要持續 15 秒才判定；Cloudflare 驗證要持續 20 秒才發 DC 通知 |
| discord_bot.py | Discord 手機遙控：在控制頻道維護一則遙控面板、處理按鈕和 `/遙控` 指令，只接受本人的使用者 ID 和指定頻道。詳見 DISCORD_REMOTE.md |
| remote_panel.py＋remote/ | Tailscale 手機面板（127.0.0.1:18767，PWA）：狀態、6 種操作、Chrome 截圖、只在 Cloudflare 驗證頁轉送本人的點擊。只接受本機登入的 Tailscale 帳號。詳見 TAILSCALE_PANEL.md |

### 測試與保留檔

- `test_*.py`：離線測試，共 171 項。`test_properties.py` 是屬性與窮舉測試，對應 INVARIANTS.md。
- `web/`：舊網頁面板，本機 API 仍會提供，自我檢查也會檢查；`browser-box-scan/`：舊的擴充套件。這兩者都不是現行入口。舊的 `*.bak` 備份已在 1.5.71 後移出（要看舊版請用 git 歷史）。

## 帳號與瀏覽器

1. 每個帳號都由 `plain_chrome.connect_account_chrome` 啟動系統 Chrome：設定檔目錄獨立、只在本機開 CDP 埠（`127.0.0.1:19231+n`），然後透過 CDP 連上。不使用你日常的 Chrome 設定檔。
2. 登入由你本人在該 Chrome 完成。程式不匯出、也不複製 Cookie；Cookie 只留在那個設定檔裡。
3. 服務停止或重開時，只中斷連線，不會關掉 Chrome，排隊的分頁會保留。服務重新啟動後，依 `resume_mode` 自動接回原本的分頁：排隊中的繼續排隊，監看中的繼續監看，不換頁。
4. Chrome 連線中斷但視窗還開著時，每 30 秒重試接回（`Manager.reattach_loop`）。

## 查箱、入場與排隊

- **選箱列表**：在帳號自己的分頁內執行 `FETCH_BOX_HTML`，以同源 fetch 讀取（帶 credentials、不用快取、15 秒逾時）。核對 HTTP 狀態、回應網址和驗證訊號後，用 `parse_boxes` 解析。不會整頁重新整理。
- **新箱**：以目前看到的最大序號當基準，只有籤數完全相等的箱子才算符合。符合的箱子中，前方人數最少者優先；人數不明的排最後；人數相同時選最新的箱。每一輪在最短與最長秒數之間隨機等待。
- **進箱**：找到箱子後，走網站原本的進箱或排隊入口，只送一次。結果不明時，先讀頁面狀態，不會重送。
- **入場限制**：頁面明確出現「一時的」，而且有開啟五分頁選項時，在原分頁之外再開四個助手頁，各自隨機刷新。最先通過的頁面接手，其他助手頁關掉。
- **前方人數**：原分頁每 10 秒 POST 一次 `GetLotteryBoxWaitCount`，讀取 `d.your_waiting_no`。
- **籤數與配率**：原分頁每 180 秒 GET 目前箱頁並解析 HTML；手動或從 Discord 按「配率」時也會查。這不是官方 JSON 庫存 API。讀到有效的 0 張時，自動接著找新箱。

主要階段：`idle → watching → opening → submitting → waiting → ready`。另外有三個狀態：`uncertain` 表示要你確認狀態，`recovering` 表示正在等入場或離箱，`leaving` 表示正在正式離箱。不要只看階段名稱就下判斷，一律以實際頁面為準。

## 離箱（輪到之後）

- 還沒輪到：用網站排隊用的退出入口離開，回到同一商品的列表後繼續監看。
- 已經輪到同一箱：不走排隊用的退出入口，改走「輪到提示 → 購入入口 → 訂單確認頁的購入キャンセル → はい → 回到同商品列表」，再繼續監看。輪到提示或購入入口還沒出現時，每秒重看，最多等 10 秒；等不到就不點，並提示你。
- 不選籤、不付款。送出取消前會再核對一次訂單內容；結果不明的取消不會重送。取消後最多等 45 秒。
- 同一帳號同時只會有一個離箱任務；處理中再按一次不會產生第二個。
- 自動接續遇到輪到頁或訂單頁時一律不點。只有你本人按「離箱」，才會走購入取消。

## Cloudflare

1. 在選箱頁監看或排隊中遇到驗證時，3 秒後自動重新整理一次，然後等網站自己的檢查，最多約 60 秒。同一帳號 5 分鐘內只會自動重整一次。
2. 通過的話，就自動接著原本的工作。沒通過，就暫停自動操作，並通知你（DC 和本機彈窗）。
3. 通知之後持續讀頁面，但不點任何東西；等你完成驗證，就自動接續。
4. 輪到頁和訂單頁一律不自動重新整理。Discord 的「重整」按鈕只在箱頁、而且是待命或排隊中時才出現（`reload_allowed`）。已知例外：Cloudflare 暫停期間如果收到輪到通知，按鈕仍會出現（INVARIANTS.md 的 INV-A1b）；本人已決定不修。

## 通知與去重

| 事件 | 時機 | 去重方式 |
| --- | --- | --- |
| 輪到你／順位門檻／售完 | 符合條件時 | 依工作事件鍵與設定的重複間隔 |
| 一般 uncertain | 同一帳號、同一箱、同一則備註持續 15 秒 | 以帳號＋商品＋箱號為鍵，重排後沿用；恢復正常就取消待發 |
| Cloudflare DC | 驗證畫面持續 20 秒 | 以帳號＋這次事件為鍵，同一次只發一次 |
| Cloudflare 彈窗 | 主視窗輪詢時發現，而且開關有開 | 和 DC 共用事件鍵；另外記錄本機提示 |

DC 是否送達不明時，不會自動重送。只有在明確被限速時，才依回應內容重試。

## Discord 遙控

- 通知程序內的 `DiscordBot` 從家裡主動連到 Discord Gateway，收到按鈕事件後，轉呼叫本機 API。家裡不開任何對外連接埠。
- 只接受設定好的本人使用者 ID 和控制頻道。按「離箱」後，要在 60 秒內再按一次確認。
- 遙控面板每 10 秒檢查一次，如果頻道裡有比它新的訊息，就把面板重新貼到最下方。
- 連線方式的細節請看 DISCORD_REMOTE.md。

## 手機遙控（Tailscale 面板）

- 與 Discord 遙控並存（T-033），白名單依來源分開（T-037）：Discord 是 `DISCORD_ACTIONS` 6 種，手機面板是 `REMOTE_ACTIONS`，多了開啟、改名、套用設定、清除任務；重啟帳號與服務只能在電腦上。通知程序啟動時帶起面板，`tailscale serve` 只發布到本人的 tailnet，不對網際網路開放。
- 只接受 `Tailscale-User-Login` 是本機登入帳號的請求；POST 要帶 `X-Kuji-Remote: 1`。按「離箱」後，要在 60 秒內再按一次確認。
- 操作帶 `source: remote`（Discord 是 `source: discord`）呼叫本機 API，服務以 `REMOTE_ACTIONS` 再檢查一次。
- 細節請看 TAILSCALE_PANEL.md。

## 本機資料與交付界線

- Runtime 內的檔案：
  - `job-A/B/C.json`：任務、設定、接續模式。
  - `events-A/B/C.jsonl`：事件紀錄。
  - `discord.json`、`discord-events.json`、`cloudflare-popups.json`：通知設定與去重紀錄。
  - `panel-session.json`：本機 API 的憑證。
  - `profiles-plain-chrome/`：各帳號專用的 Chrome 設定檔。
- 服務只監聽 loopback。先佔用連接埠，再發布 token，避免重複啟動時把 token 覆寫掉。
- 不能放進 EXE、分享 ZIP 或 GitHub 的東西：所有 Runtime、登入資料、Cookie、Webhook、Bot 權杖、token 與個人執行紀錄。
- 來源、EXE、正在執行的程序和 GitHub 標籤，要分開核對。
