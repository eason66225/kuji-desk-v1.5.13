# Discord Bot 手機遙控：連通方案

> 適用版本：1.5.53 起（T-025）。程式：`discord_bot.py`、`notifications.py`、`manager.py`、`native_ui.py`。
> 決策紀錄：根目錄 HANDOFF H-068（選案）、H-069（實作）、H-073（版面、配率、/遙控）。

## 1. 一句話

家裡電腦上的通知程序**主動**連到 Discord，手機在 Discord 按按鈕時，Discord 把點擊從這條連線送回家裡，通知程序再轉給本機的背景服務執行。**家裡不開任何對外連接埠，不需要公開網址、轉發或通道。**

## 2. 架構圖

```
 手機 Discord App
       │  按按鈕／輸入 /遙控
       ▼
 Discord 伺服器（雲端）
       ▲  │
       │  │  ① Gateway（WSS，常駐連線，由家裡主動連出）
       │  │     → 收到 INTERACTION_CREATE（按鈕、指令）
       │  ▼
       │ ② REST（HTTPS，由家裡主動送出）
       │     → 回覆點擊、更新控制訊息、註冊 /遙控
 ┌─────┴───────────────────── 家裡電腦 ─────────────────────────┐
 │  通知程序  KujiDesk.exe --notifier                           │
 │   ├─ Webhook 通知（原有，不變）                              │
 │   └─ DiscordBot（discord_bot.py）                            │
 │          │  ③ 本機 API：http://127.0.0.1:18766/api/…         │
 │          │     Authorization: Bearer <panel-session token>   │
 │          ▼                                                   │
 │  背景服務  KujiDesk.exe --server（manager.py）               │
 │          │  ④ Playwright CDP（127.0.0.1:19231～19233）       │
 │          ▼                                                   │
 │  專用 Chrome A／B／C（一番賞網站）                            │
 └──────────────────────────────────────────────────────────────┘
```

所有連線都是「家裡往外」或「家裡本機內部」。外部無法主動連進家裡任何程式。

## 3. 為什麼選這個方案

| 方案 | 優點 | 缺點 | 結論 |
|---|---|---|---|
| **Discord Bot（本方案）** | 不開埠、不需公網；手機已有 Discord；已有 Webhook 通知可共用 | 依賴 Discord 服務；按鈕介面受 Discord 限制 | **採用** |
| 家裡 Wi-Fi 網頁面板 | 介面自由 | 出門就不能用；要放寬本機 API 的 Host／Origin 限制 | 備案（方案 B） |
| Tailscale／VPN | 出門可用 | 要另裝軟體、設定裝置 | 未採用 |
| 遠端桌面 | 全功能 | 手機操作 Tk 介面困難，風險大 | 未採用 |
| Discord Interactions 端點（HTTP 回呼） | 不需常駐連線 | 需要公開 HTTPS 網址連進家裡 | 未採用 |

「不行就改方案 B」的判準（H-068）：Gateway 在家裡網路經常斷線、重連失敗，或按鈕到執行延遲太長。

## 4. 元件與責任

| 元件 | 檔案 | 責任 |
|---|---|---|
| 背景服務 | `manager.py` | 唯一操作網站的程式。本機 API 只收 127.0.0.1／localhost，Bearer 驗證。`source:'discord'` 的請求只接受白名單操作並記事件。每 30 秒補啟動通知程序。 |
| 通知程序 | `notifications.py` | 每秒讀 `/api/state`。Webhook 通知照舊；同時供 Bot 使用最新狀態。發現服務版本與自己不同就自行結束。 |
| Discord Bot | `discord_bot.py` | Gateway 連線、心跳、重連；控制訊息；處理按鈕與 `/遙控`；權限檢查；離箱確認碼。 |
| 設定視窗 | `native_ui.py` | 「手機遙控（Discord Bot）」區：啟用、權杖（遮蔽）、頻道 ID、本人 ID、狀態列。 |

## 5. 流程

### 5.1 啟動與連線
1. 背景服務啟動時呼叫 `spawn_notifier`；之後每 30 秒再叫一次（已在跑就因鎖檔 `discord-worker.lock` 不重複）。
2. 通知程序讀 `discord.json`，`bot_enabled` 為真且格式正確才連 Gateway。
3. Gateway：收 Hello → 送 Identify（`intents: 0`，不讀任何訊息內容）→ 收 READY → 註冊 `/遙控` 指令（PUT，重複執行也安全）。
4. 心跳照 Discord 指定間隔；沒收到回應就視為殭屍連線並重連。

### 5.2 控制訊息（狀態）
- 每次讀到新狀態就比對內容，有變化且距上次編輯 ≥ 3 秒才更新同一則訊息（避免 Discord 限速）。
- 每帳號一張卡片（A 藍、B 綠、C 橘）：階段、箱號、前方人數、剩餘籤數、備註。
- 按鈕只顯示**目前能按的**，判斷與主視窗完全相同（`canInspect`／`canStart`／`canStop`／`canRequeue`；配率看 `canRefresh` 或已有獎項資料）。
- 訊息 ID 存在 Runtime 的 `discord-control.json`；訊息被刪掉（404）就重新貼一則。
- 卡片等寬（1.5.60）：每張卡片附同一張 400×1 透明圖（`kd-width.png`，每次貼文／編輯一起上傳），卡片寬度不再隨文字長短變化。Discord 若拒收此圖，自動改為不附圖繼續更新。
- 永遠在最下方（1.5.60）：每 10 秒讀一次頻道的最後一則訊息 ID（`GET /channels/{id}`，不讀內容、不需額外權限或 intents）；比控制訊息新，就貼一則新的控制訊息並刪掉舊的。

### 5.3 按一個按鈕
1. Discord 經 Gateway 送來 `INTERACTION_CREATE`。
2. 檢查：點擊者是本人使用者 ID，且在指定控制頻道。不符就回「沒有權限」（只有對方看得到），什麼都不做。
3. 3 秒內先回 Discord「處理中」（僅自己可見）。
4. 呼叫本機 API `POST /api/action`，帶 `source:'discord'`。
5. 把結果改寫到同一則私密回覆（✅ 已送出／⚠️ 原因）。

| 按鈕 | 本機 API 動作 | 備註 |
|---|---|---|
| 查看 | `inspect` | 重新讀目前頁面，不點網站按鈕 |
| 開始 | `start` | 用帳號已存設定＋與主視窗相同的商品網址抓取規則 |
| 停止 | `stop` | |
| 離箱 | `requeue`（`confirmed:true`） | 先跳確認，見 5.4 |
| 配率 | `api_inventory` | 只讀 fetch，與主視窗「重新讀取籤數」相同；回覆各賞剩餘／原始與機率 |
| 重整 | `reload` | 1.5.58 起。只在箱頁、且排隊／待命或 Cloudflare 驗證暫停中出現（1.5.59）；輪到或操作中不出現。對該帳號 Chrome 做整頁重新整理（F5），不點網站任何按鈕 |
| 更新 | 無 | 只用最新狀態重畫控制訊息 |

### 5.4 離箱確認
- 按「離箱」→ 私密訊息「確定離箱／取消」，附一次性確認碼，**60 秒有效**。
- 確定：確認碼核對帳號、未過期、未用過，才送出；送出前就作廢，不會重送。
- 取消、過期、重複點擊都不送出。

### 5.5 `/遙控` 指令
- 本人在控制頻道輸入 `/遙控`（英文介面 `/remote`）。
- Bot 在頻道最下方貼一則新的控制訊息，再刪掉舊的（Bot 刪自己的訊息不需額外權限）。

### 5.6 換版
- 新服務起來後，舊通知程序讀到不同 `version` 就自行結束、釋放鎖；新服務 30 秒內補啟動新通知程序，Bot 自動重連並沿用同一則控制訊息。
- 1.5.53 首次實證：1.5.52 通知程序自行結束，無需手動停止（H-074）。

## 6. 安全邊界

- **不開埠**：只有向外連線；本機 API 的 Host／Origin 限制完全沒放寬。
- **身分**：每次點擊與指令都核對本人使用者 ID＋控制頻道。頻道裡其他人看得到訊息，但按了不會執行。
- **白名單**：背景服務對 `source:'discord'` 只接受 `inspect`、`start`、`stop`、`requeue`、`api_inventory`、`reload`；開啟、重啟、重設、改設定、改名、導覽一律拒絕。
- **網站操作範圍不變**：手機只遙控助手。輪到後的抽籤、付款、Cloudflare 驗證仍由本人在電腦處理；助手不付款、不處理驗證碼。
- **權杖**：只存在 Runtime 的 `discord.json`（不進 git、不打包）；設定視窗遮蔽顯示；錯誤訊息一律不帶例外內容，避免帶出權杖。
- **最小權限**：Gateway intents 為 0；邀請只要「檢視頻道」「傳送訊息」（permissions=3072）。
- **提及**：所有訊息 `allowed_mentions` 為空，不會 @ 任何人。

## 7. 設定

`%LOCALAPPDATA%\KujiDesk-T019\discord.json`（與 Webhook 設定同檔，儲存時合併保留其他鍵）：

| 鍵 | 格式 | 說明 |
|---|---|---|
| `bot_enabled` | true／false | 啟用遙控 |
| `bot_token` | 50～100 字元 `[A-Za-z0-9_.-]` | Developer Portal → Bot → Reset Token |
| `bot_channel_id` | 15～21 位數字 | 控制頻道（右鍵「複製頻道 ID」，需開開發者模式） |
| `bot_owner_id` | 15～21 位數字 | 本人使用者 ID |

其他 Runtime 檔：`discord-status.json`（`bot_connected`、`bot_error` 等，設定視窗狀態列讀這個）、`discord-control.json`（控制訊息所在頻道與 ID）。

### 建立 Bot（每人一次）
1. https://discord.com/developers/applications → New Application。
2. Bot 頁：Reset Token 取得權杖；「需要 OAuth2 代碼授權」關閉；三個 Privileged Intents 都不用開。
3. 邀請網址：`https://discord.com/oauth2/authorize?client_id=<應用程式ID>&scope=bot&permissions=3072`，用電腦瀏覽器開，選伺服器授權。
4. 主視窗 → Discord 設定 → 手機遙控區填三項 → 儲存，數秒後頻道出現控制訊息。

## 8. 重連與錯誤處理

| 狀況 | 行為 | 設定視窗狀態列 |
|---|---|---|
| 網路斷線、Discord 要求重連（op 7／9） | 退避 5→60 秒重連；穩定超過 60 秒後退避歸零 | 「Discord 連線中斷，稍後自動重連」 |
| 權杖無效（4004） | 停止重連，等設定改變 | 「Discord Bot 權杖無效…」 |
| 其他設定錯誤（4010～4014） | 同上 | 「Discord 拒絕連線（代碼 …）」 |
| 沒有頻道權限 | 按鈕仍能回覆；控制訊息無法更新 | 「控制訊息更新失敗（HTTP 403）…」 |
| `/遙控` 註冊失敗 | 只回報，按鈕照常 | 「/遙控 指令註冊失敗（HTTP …）」 |
| 背景服務沒回應 | 按鈕回「背景服務未回應，結果未確認；勿重複操作」 | — |
| 設定改了 | 偵測到設定簽章變化就斷線、用新設定重連 | — |

## 9. 已驗證／未驗證

- **離線測試**：`test_discord_bot.py` 16 項（設定驗證、版面限制、權限拒絕、偽造按鈕、離箱確認碼、開始監看資料、配率、/遙控、Gateway 流程、版本自退、manager 白名單）；Windows 全套 131/131（H-073）。
- **實站**：1.5.52 控制訊息實際出現在本人頻道（H-073）；1.5.53 換版時舊通知程序自行結束、Bot 重連（H-074）。
- **待本人驗收**：卡片版面在手機的呈現、配率回覆、`/遙控` 指令是否出現、長時間連線穩定度與按鈕延遲。

## 10. 備案：方案 B（家裡 Wi-Fi 網頁面板）

若 Discord 方案不穩定才啟用。需要另行設計：區網認證、只綁定區網介面、CSRF 防護，且不能直接放寬現有本機 API 的 Host／Origin 檢查（應另起一個只轉送白名單操作的區網服務）。動工前需本人再次決定。
