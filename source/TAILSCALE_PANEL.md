# Tailscale 手機面板

> T-030 試做，T-032（v1.5.64）正式採用並自動啟動；T-033（v1.5.65）起**與 Discord Bot 遙控並存**。
> 程式：`remote_panel.py`、`remote/`（頁面）；由通知程序 `notifications.py` 自動啟動，`desktop.py --remote-panel` 可單獨執行。測試：`test_remote_panel.py`。

## 1. 一句話

通知程序（背景服務啟動時一起啟動）內跑一個小網頁 `127.0.0.1:18767`，再用 Tailscale 的 `tailscale serve` 只發布到**你自己的 tailnet**。手機開 Tailscale，再用瀏覽器打開電腦的網址，就能看三個帳號的狀態、按按鈕，**還能看各帳號 Chrome 的即時畫面**；遇到 Cloudflare 驗證時，可以直接在畫面上點驗證框。

## 2. 架構

```
 iPhone（Tailscale App 已連線）── 瀏覽器開 https://<電腦名稱>.<tailnet>.ts.net/
        │  WireGuard 加密，只在你的 tailnet 內
        ▼
 tailscale serve（電腦上，HTTPS → http://127.0.0.1:18767）
        │  加上 Tailscale-User-Login 標頭（你的登入帳號）
        ▼
 手機面板 remote_panel.py（只聽 127.0.0.1:18767）
        │  ① 本機 API 127.0.0.1:18766（跟主視窗、Discord Bot 用同一套）
        │  ② 看畫面：本機 CDP 19231～19233，即時畫面（screencast）；Cloudflare 驗證頁才轉送你的點擊
        ▼
 背景服務／專用 Chrome A／B／C
```

- 面板不會修改背景服務，也不會重啟它；它只是另一個呼叫本機 API 的客戶端。送出的操作帶 `source: remote`，服務會再用 `REMOTE_ACTIONS` 檢查一次，並在事件紀錄寫「收到手機面板遙控」。
- 生命週期：通知程序啟動時開面板；讀不到 Tailscale 帳號或連接埠被占用時，每 60 秒重試。背景服務換版時，通知程序會結束，新版服務再把它（和面板）重新啟動。狀態寫在 `discord-status.json` 的 `panel_running`／`panel_url`／`panel_error`，Discord 設定視窗會顯示。
- 不對網際網路開放：`tailscale serve` 只對 tailnet 內的裝置提供服務（`tailscale funnel` 才會公開到網路，這裡不要用）。

## 3. 安全界線

- 只接受 Tailscale 標記為**這台電腦登入的同一個 Tailscale 帳號**的請求；其他帳號，或直接從本機開 18767 的請求（沒有 `Tailscale-User-Login` 標頭），一律回 403。
- 可以做的操作和 Discord 遙控完全一樣：查看、開始、停止、離箱、配率、重整。開啟、設定、改名、關服務都不行。
- 離箱要在 60 秒內再按一次確認，每個確認碼只能用一次。
- POST 請求必須帶 `X-Kuji-Remote: 1` 標頭，防止別的網頁誘導你的瀏覽器送出操作。
- 回傳給手機的資料會先精簡：不含完整網址、設定、事件紀錄或 token；服務的 token 只留在電腦上。
- 看畫面（T-034 起為即時畫面）：
  - 手機開 WebSocket `/api/live/<帳號>`，面板對該分頁用 Chrome 內建的 `Page.startScreencast`，畫面有變化時才送一張 JPEG（最大 800×1400、品質 50）。
  - 只送 screencast 指令，加上每 3 秒讀一次頁面文字判斷是不是驗證頁；不換頁、不改網頁內容。
  - 每個帳號同時只有一條即時畫面，新開的會取代舊的。播放 5 分鐘自動暫停；手機切到背景時，頁面會自己關掉串流，回到前景再接上，避免 Chrome 在長時間排隊中一直編碼畫面。
  - 舊的單張截圖 `/api/screen/<帳號>` 保留。
- **點 Cloudflare 驗證**（`POST /api/tap`）：
  - 只轉送**你本人在手機上點的那一下**，程式不會自己判斷或自動點擊，也不辨識、不解驗證題目。
  - 點擊前會重新讀取該分頁文字，**必須仍是 Cloudflare 驗證頁**才會點；不是就回 409，不會點任何東西。所以不能拿來點購買、付款或其他按鈕。
  - 每個帳號 1.5 秒內只接受一次點擊（429），避免連點。
  - 座標是截圖上的比例（0～1），換算成 Chrome 可見範圍的位置後送出一次移動與一次左鍵點擊。
- 輪到頁的操作與付款仍由你本人在電腦上處理。

## 4. 設定步驟（第一次）

你的電腦（suto）和 iPhone 都已經裝好 Tailscale，並登入同一個帳號。

1. **面板會自動啟動**：這台電腦裝好並登入 Tailscale 後，背景服務啟動時就會帶起面板，不用手動開。
   要單獨測試時，可以停掉通知程序後在 `source/` 執行 `remote_panel.py --runtime <Runtime 資料夾>`，打包版是 `KujiDesk.exe --remote-panel`。
2. **發布到 tailnet**（只需要做一次，Tailscale 會記住）：

   ```powershell
   & "C:\Program Files\Tailscale\tailscale.exe" serve --bg 18767
   ```

   第一次執行時，Tailscale 可能會要求你到管理後台開啟 HTTPS 憑證，照它給的連結開啟即可。
3. iPhone 打開 Tailscale App 並連線，再用 Safari 開 `tailscale serve status` 顯示的 `https://….ts.net/` 網址。
4. **安裝成 App（PWA）**：Safari 分享鈕 →「加入主畫面」。之後從主畫面圖示開啟會是全螢幕，沒有網址列。
   - 只快取頁面外殼（HTML、JS、CSS、圖示），所以電腦或 Tailscale 離線時，仍會打開面板並顯示「離線」，不會出現 Safari 錯誤頁。
   - 帳號狀態、操作、畫面與點擊**一律即時連到電腦**，不快取、不離線排隊、不重送。
   - 建議在 Tailscale App 開啟「隨選連線 VPN（On Demand）」，打開面板時會自動連線。

停止發布：`tailscale serve --https=443 off`。關掉發布或結束面板，背景服務和隊伍都不受影響。

## 5. 和 Discord Bot 遙控並存

| | Discord Bot | Tailscale 面板 |
|---|---|---|
| 手機要裝 | Discord | Tailscale |
| 通知 | 有（Webhook 通知與遙控卡片） | 沒有，通知靠 Discord |
| 操作 | 6 種按鈕 | 同樣 6 種按鈕 |
| 看 Chrome 畫面 | 不行 | 可以（即時畫面） |
| 點 Cloudflare 驗證 | 不行，要回電腦 | 可以（點畫面） |
| 依賴 | Discord 正常、Bot 權杖 | Tailscale 連線 |

兩者在同一個通知程序裡跑，共用同一份操作白名單；服務的事件紀錄會分別寫「收到 Discord 遙控」或「收到手機面板遙控」。

## 6. 怎麼點驗證

1. 收到 Discord「需要驗證」通知，或面板上的狀態顯示驗證時，按該帳號的「看畫面」。
2. 是驗證頁時，畫面會出現藍框和提示（最多 3 秒內判斷出來）。
3. 在畫面上點驗證框（Turnstile 的勾選框），結果會直接出現在即時畫面上。
4. 驗證框太小時，按「放大」（或點非驗證頁的畫面）開全螢幕檢視：兩指縮放（1～6 倍）、單指拖曳、點兩下放大或還原。驗證頁單點就是點擊，位置依放大後的畫面換算，一樣準確。

## 7. 尚未驗證

- Chrome 視窗縮小或在背景時，Chrome 可能不繪製，即時畫面會收不到任何畫面，手機會顯示提示。
- 即時畫面在手機上的實際延遲與流暢度，以及長時間開著時對電腦 CPU 的影響，都還沒實測。
- Cloudflare Turnstile 接受經 CDP 送出的點擊，目前只實測過一次（2026-12-08，帳號 A）；之後若一直要求重新驗證，仍要回電腦或用遠端桌面處理。
- 點擊位置在手機上的準確度（Chrome 縮放比例不是 100% 時）。
- 打包版（EXE）裡由通知程序自動啟動面板的流程，還沒有實際跑過。
