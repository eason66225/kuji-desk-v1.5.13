# Tailscale 手機面板（T-030 實驗支線）

> 分支：`feature/T-030-tailscale`。這個分支只是試做，**還沒有合併到 main**，看你決定要不要採用。
> 程式：`remote_panel.py`、`remote/`（頁面）、`desktop.py --remote-panel`。測試：`test_remote_panel.py`。

## 1. 一句話

電腦上另外跑一個小網頁 `127.0.0.1:18767`，再用 Tailscale 的 `tailscale serve` 只發布到**你自己的 tailnet**。手機開 Tailscale，再用瀏覽器打開電腦的網址，就能看三個帳號的狀態、按按鈕，**還能看各帳號 Chrome 的畫面截圖**。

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
        │  ② 看畫面：本機 CDP 19231～19233，只做 Page.captureScreenshot
        ▼
 背景服務／專用 Chrome A／B／C
```

- 面板不會修改背景服務，也不會重啟它；它跟 Discord Bot 一樣，只是另一個呼叫本機 API 的客戶端。
- 不對網際網路開放：`tailscale serve` 只對 tailnet 內的裝置提供服務（`tailscale funnel` 才會公開到網路，這裡不要用）。

## 3. 安全界線

- 只接受 Tailscale 標記為**這台電腦登入的同一個 Tailscale 帳號**的請求；其他帳號，或直接從本機開 18767 的請求（沒有 `Tailscale-User-Login` 標頭），一律回 403。
- 可以做的操作和 Discord 遙控完全一樣：查看、開始、停止、離箱、配率、重整。開啟、設定、改名、關服務都不行。
- 離箱要在 60 秒內再按一次確認，每個確認碼只能用一次。
- POST 請求必須帶 `X-Kuji-Remote: 1` 標頭，防止別的網頁誘導你的瀏覽器送出操作。
- 回傳給手機的資料會先精簡：不含完整網址、設定、事件紀錄或 token；服務的 token 只留在電腦上。
- 看畫面是唯讀的：用本機 CDP 對該帳號的一番賞分頁截圖，不點擊、不換頁、不注入程式。
- 驗證、輪到頁的操作與付款仍由你本人處理。截圖只是方便你判斷要不要回電腦。

## 4. 設定步驟（第一次）

你的電腦（suto）和 iPhone 都已經裝好 Tailscale，並登入同一個帳號。

1. **啟動面板**（從來源，用 venv）：

   ```powershell
   & "$env:USERPROFILE\Documents\Codex\PrintLab\Runtime\kuji-manager\venv\Scripts\python.exe" remote_panel.py --runtime "$env:LOCALAPPDATA\KujiDesk-T019"
   ```

   在 `source/` 資料夾執行。如果用打包版，改成 `KujiDesk.exe --remote-panel --runtime "%LOCALAPPDATA%\KujiDesk-T019"`。
2. **發布到 tailnet**（只需要做一次，Tailscale 會記住）：

   ```powershell
   & "C:\Program Files\Tailscale\tailscale.exe" serve --bg 18767
   ```

   第一次執行時，Tailscale 可能會要求你到管理後台開啟 HTTPS 憑證，照它給的連結開啟即可。
3. iPhone 打開 Tailscale App 並連線，再用 Safari 開 `tailscale serve status` 顯示的 `https://….ts.net/` 網址，可以加入主畫面。

停止發布：`tailscale serve --https=443 off`。面板程式直接關掉就好，背景服務和隊伍都不受影響。

## 5. 和 Discord Bot 比較

| | Discord Bot（已上線） | Tailscale 面板（試做） |
|---|---|---|
| 手機要裝 | Discord | Tailscale（已裝） |
| 通知 | 有（卡片＋提醒） | 沒有，通知仍靠 Discord |
| 操作 | 6 種按鈕 | 同樣 6 種按鈕 |
| 看 Chrome 畫面 | 不行 | **可以（唯讀截圖）** |
| 依賴 | Discord 正常、Bot 權杖 | Tailscale 連線、面板程式要開著 |
| 對外開放 | 不開連接埠，主動連出 | 不開公開連接埠，只限 tailnet |

兩者可以同時用，不會互相衝突。

## 6. 尚未驗證

- `tailscale serve` 實際發布、iPhone 開啟與 HTTPS 憑證。
- Chrome 視窗縮小或在背景時能不能截到圖（Chrome 可能不繪製，截圖會逾時並顯示錯誤）。
- 面板目前不會自動啟動，要手動開；如果決定採用，再接到助手開關的生命週期裡。
