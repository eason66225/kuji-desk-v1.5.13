# Kuji Desk · suto 1 ban kuji

Windows 桌面工具。用一個主視窗管理最多三個一番賞帳號（A／B／C），每個帳號各自有一個專用的 Chrome：

- 監看新的滿箱，找到後走網站原本的流程排隊。
- 顯示前方人數、剩餘籤數和各賞配率。
- 可以用 Discord 從手機遙控，也可以用 Tailscale 手機面板遙控、看畫面、點 Cloudflare 驗證；兩者並存。

驗證、購買確認和付款一律由你本人處理，程式不會代勞。

## 版本

| 範圍 | 版本 |
|---|---|
| 來源（`main`） | **v1.5.73**（Tailscale 手機面板 T-030／T-032，與 Discord 遙控並存 T-033；手機主控台 T-037／T-038；通知程式寫檔修正 T-031） |
| GitHub 公開 Release | [v1.5.73](https://github.com/eason66225/kuji-desk-v1.5.13/releases/tag/v1.5.73)（v1.5.35～v1.5.60、v1.5.62、v1.5.64～v1.5.72 只在本機打包，沒有個別發布） |
| 根目錄 `KujiDesk.exe` | v1.5.13 原始保存檔，不是最新版 |

各版改了什麼，請看 [CHANGELOG.md](CHANGELOG.md)。

## 文件

- [第一次使用教學](source/使用說明.md)
- [開發、測試與打包](source/README.md)
- [架構：程序、模組與資料流](source/ARCHITECTURE.md)
- [不變量與屬性測試](source/INVARIANTS.md)
- [Discord 手機遙控的連通方式](source/DISCORD_REMOTE.md)
- [Tailscale 手機面板](source/TAILSCALE_PANEL.md)
- [AI 接手須知與驗證範圍](source/AI_CONTEXT.md)
- [協作規則](AGENTS.md)、[交接紀錄](HANDOFF.md)

## 主要功能

- **專用 Chrome**：每個帳號用自己的 Chrome 設定檔（`Runtime/profiles-plain-chrome/A～C`），在本機 CDP 埠 19231～19233 執行。登入由你本人在那個視窗完成，程式不匯出 Cookie。
- **監看新箱**：在分頁內用同源 fetch 讀選箱列表的 HTML，不會整頁 F5，也不是官方的 JSON 庫存 API。依照你設定的最短／最長秒數隨機間隔，找序號比基準新、而且張數完全符合的箱子。
- **排隊與順位**：走網站原本的進箱流程。每 10 秒查一次前方人數，每 180 秒查一次籤數。遇到入場限制時，可以開五個分頁同時等待入場。
- **一直監看，直到你按停止**：重開或換版後，排隊中的帳號會自動接回原本的分頁；Chrome 連線中斷時，每 30 秒重試一次；售完後會自動找新箱。
- **離箱**：輪到後，走網站的「購入取消」回到列表，再接著監看。不選籤、不付款，結果不明的取消不會重送。
- **Cloudflare**：遇到驗證時，在選箱頁或排隊頁自動重新整理一次。通過就接著做；沒通過就暫停，並通知你本人處理。輪到頁和訂單頁一律不重新整理。
- **通知**：Discord Webhook 通知與本機彈窗。Cloudflare 驗證畫面持續超過 20 秒，才會發 DC 通知。
- **Discord 手機遙控**：每個帳號一張卡片，可以按查看、開始、停止、離箱、配率、重整。只接受你本人在指定頻道操作，家裡電腦不用對外開任何連接埠。
- **Tailscale 手機面板**（與 Discord 遙控並存）：手機開 Tailscale 後，用瀏覽器或加入主畫面的 App 打開，可以按查看、開始、停止、離箱、配率、重整，看各帳號 Chrome 的截圖，並在 Cloudflare 驗證頁點驗證框；開啟操作模式後可以遠端點擊、捲動與輸入。只限你自己的 tailnet 與 Tailscale 帳號，不對網際網路開放。

## 第一次使用

1. 安裝 Google Chrome。解壓分享包後，執行 `KujiDesk.exe`。
2. 在帳號卡片按「開啟」，會開出該帳號專用的 Chrome。在那個視窗登入一番賞。
3. 在那個 Chrome 打開要監看的商品或選箱頁，再回主視窗設定張數與監看間隔，然後按「開始」。
4. 要用 Discord 通知或遙控的話，在設定裡填 Webhook，或 Bot 權杖、頻道 ID 與你的使用者 ID。要用手機面板的話，電腦和手機都裝 Tailscale 並登入同一個帳號，步驟見 TAILSCALE_PANEL.md。

關掉主視窗，不代表離開網站的隊伍。完整注意事項請看使用說明。

## 來源與安全界線

- 最新程式碼都在 `source/`；`SOURCE-SHA256.json` 可以核對 `source/` 裡每個檔案的雜湊。
- 分享包和 GitHub 都不包含 Runtime、登入資料、Cookie、Webhook、Bot 權杖或個人執行紀錄。
- 離線測試全套 244/244 通過，這不等於實站驗證；已驗證和未驗證的範圍，請看 HANDOFF 最新紀錄。

## 舊版保存

根目錄的 `KujiDesk.exe` 是 **v1.5.13 原始保存檔**，`SHA256SUMS.txt` 是它的校驗值；對應的完整來源還沒找到。repo 名稱沿用舊名，新版執行檔請到 Releases 下載。
