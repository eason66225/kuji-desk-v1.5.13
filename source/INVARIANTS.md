# 不變量清單（T-028）

這份清單列出程式必須一直成立的規則，以及每條規則的檢查方式。對應測試在 `test_properties.py`，沒有新增依賴：狀態少的就窮舉全部組合，其餘用固定種子的隨機產生器（每項 400～2000 組）。

「證明」只在下列範圍成立：

- 窮舉的情況：只涵蓋表中列出的狀態組合。
- 隨機的情況：只能找出反例，不能證明一定成立。
- 碰到 Playwright 與真實網站的非同步流程時，無法做正式證明。

## 網站與解析（kuji_site.py）

| ID | 不變量 | 方法 | 守護的歷史問題 |
|---|---|---|---|
| INV-S1 | `parse_boxes` 能還原每一個箱子的序號、ID（轉成大寫）、張數與等待人數 | 隨機產生 400 頁再比對 | 「未讀到箱子」誤判 |
| INV-S2 | 箱子列表為空時回傳 `[]`；登入頁或無法辨識的頁面一律報錯 | 固定案例 | 1.5.56「未讀到箱子」 |
| INV-S3 | `select_box` 只選序號大於基準、張數完全相符的新箱；等待人數最少者優先，人數不明的排最後，同分時選最新的箱 | 隨機 1200 組，與規格函式對照 | 選到舊箱或已抽過的箱 |
| INV-S4 | `entry_url` 不是報錯，就是回傳 `https://on-line.1kuji.com` 開頭、不含 `#` 的網址；相似網域、userinfo、其他 scheme 都會被拒絕 | 隨機 2000 組 | 貼錯網址 |
| INV-S5 | `list_url` 只保留 `pid` 與 `pno`；正規化兩次的結果相同 | 隨機 2000 組 | 舊箱快取沿用 |
| INV-S6 | 通過 `validate_config` 的設定一定是 1～1000 張、2.2 ≤ 最短 ≤ 最長 ≤ 300 秒，且「售完自動接續」為開啟；不合格的設定只會拋出 ValueError 或 TypeError（本機 API 只處理這兩種） | 隨機 1200 組 | T-025「只有本人能暫停監看」 |

## 常數一致性

| ID | 不變量 | 方法 |
|---|---|---|
| INV-C1 | `CLOUDFLARE_PAUSE_NOTE` 必須與 `notifications.CLOUDFLARE_NOTICE` 完全相同；自動重整那一次用的文字必須不同，才不會發出通知 | 直接比對 |
| INV-C2 | `manager.VERSION`、`ui_client.VERSION`、`native_ui.UI_VERSION` 三者相同（T-027 拆分後版本號分散在三個檔案） | 直接比對 |
| INV-C3 | 每個 ACTIVE 階段都有中文標籤；主視窗的 LIVE_PHASES 都包含在 ACTIVE 之內 | 集合比對 |

## 帳號狀態（account*.py）

| ID | 不變量 | 方法 | 守護的歷史問題 |
|---|---|---|---|
| INV-A1 | 只有在開啟中的箱子明細頁才允許 F5；其他網站、列表頁、訂單頁、已關閉或沒有頁面時一律不允許。沒有 Cloudflare 暫停時，只有 idle 與 waiting 允許 | 窮舉：10 個階段 × 6 種頁面 × 暫停與否 × 3 種任務狀態，共 360 組 | 1.5.59 Discord 重整 |
| INV-A1b | **反例**：在輪到頁不應該允許 F5，但這條目前不成立，見下節 | 情境測試 | — |
| INV-A2 | 離箱只在 idle、waiting、ready、uncertain，而且頁面開啟時受理；處理中再按一次不會產生第二個任務 | 窮舉：10 個階段 × 6 種頁面 | v1.5.40 離箱重複操作 |
| INV-A3 | 同時發出 2、3、6 個「開始」請求，`_start` 只會執行一次，其餘請求被拒絕 | 並行測試 | 1.5.56 帳號 A 同時跑 6 個監看 |

## 視窗

| ID | 不變量 | 方法 |
|---|---|---|
| INV-W1 | 「切回視窗」的行為與點工作列相同：只有在 Chrome 剛才是作用中視窗、而且沒有縮小時才縮小，其他情況都叫出 | 窮舉 4 種組合 |

## 已找到的反例

**INV-A1b：Cloudflare 暫停期間輪到時，Discord 仍可對輪到頁按「重整」。**

觸發順序：

1. 帳號排隊中（waiting）。
2. 出現 Cloudflare 驗證，`check_cloudflare` 把階段設為 `uncertain`，並啟動等待驗證通過的監看任務。
3. 網站的 WebSocket 仍送來 `YourTurn`，`socket_message` 允許 uncertain 階段，於是 `signal_ready` 把階段改成 `ready`，但沒有清除 `cloudflare_paused`。
4. `reload_allowed()` 判斷「暫停中而且監看任務還在跑」，回傳 True。結果 Discord 顯示「重整」，服務也會接受在輪到頁做 F5。網站禁止在輪到頁重新整理。

說明：

- 這是由程式碼推導出來的反例。實站上 WebSocket 會不會在驗證期間送出 YourTurn，還沒有驗證過。
- 可能的修正方式：在 `reload_allowed` 中，`phase == 'ready'` 一律不允許；或者 `signal_ready` 時一併結束 Cloudflare 暫停。這會改變行為，要等本人決定。
- 測試 `test_counterexample_reload_on_turn_after_cloudflare_pause` 目前斷言的是錯誤的現狀。修正後要把最後一行改為 `assertFalse`。
- **本人決定（2026-12-05）：不修。** 輪到頁有沒有重整按鈕不重要。程式維持原樣，測試保留，作為行為紀錄。

## 已刪除的未使用程式碼（2026-12-05，本人同意）

| 項目 | 行數 | 依據 |
|---|---|---|
| `Manager.browser_disconnected`（manager.py） | 18 | 全部程式與測試都沒有呼叫或註冊 |
| `InventoryMixin.log_inventory_response`（account_inventory.py） | 8 | 全部程式與測試都沒有呼叫 |
| `probe_queue_api.py`、`hold_research_browser.py`、`research_protocol.py` | 約 140 | 研究用工具，只在 HANDOFF 被提到，打包與執行都用不到 |
| `web/`（index.html、app.js、style.css） | — | **不建議刪**：`desktop.py --self-test` 會檢查這些檔案，本機 API 也提供這些頁面 |

前三項已刪除，共 167 行（包含 account_inventory.py 因此不再需要的 `import html`）；`web/` 保留。
