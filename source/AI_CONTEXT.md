# Kuji Desk AI 接手摘要

## 2026-12-06 現況（優先於下方所有歷史段落）
- 來源 v1.5.63（v1.5.60 加上下列重構，以及 T-029 自動重排條件：指定賞歸零、前方人數上限、可調賞數查詢間隔），已合併到 main；GitHub 公開 Release 為 v1.5.63。換版與實站狀態以根目錄 HANDOFF.md 的最新紀錄為準，不要依本檔的歷史段落推測。
- T-027：manager.py 拆成 kuji_site.py、account.py 與 account_cloudflare／queue／inventory／requeue.py；Client 移到 ui_client.py。模組表見 ARCHITECTURE.md。
- T-028：INVARIANTS.md 加上 test_properties.py。已刪除未使用的 Manager.browser_disconnected、log_inventory_response 與三個研究工具。
- 升版要同時改三處：manager.VERSION、ui_client.VERSION、native_ui.UI_VERSION。
- 測試：venv Python 執行 `-m unittest discover -s . -p "test_*.py"`，共 171 項，要先取得本人同意。下方「近期未跑離線測試」等字句已過時。

## 2026-12-04 UI v1.5.47（服務46）：切回應從背景彈出
- 人類回報46切回仍不符預期；47移除只授予前景權限的ASFW_ANY，改在Tk主執行緒直接啟用已核對帳號的Chrome HWND，還原最小化並確認實際前景。不改服務。
- 4項離線回歸經本人同意全通過（0.006秒）。唯讀實機查找A/B/C各取得唯一且不同的HWND／PID，未執行真實置前。GUI47已套用；服務46及PID81996未變，三帳號opened。實機置前待本人驗收，見根目錄HANDOFF H-061。

## 2026-12-04 v1.5.46：C離箱遮擋
- 服務44的實站失敗：輪到提示蓋住舊lbExitQueue，後者is_visible仍為true，cancel_purchase因not has_exit被排除，點底下退出8秒逾時。C唯讀DOM已確認，前輪mock未涵蓋兩者並存。
- 46改ready優先並等待提示確認後購入入口出現。新增遮擋回歸與前輪6項最終7/7通過（0.260秒）。本人已同意本輪重啟；GUI／服務46已套用並接回三帳號，C實站離箱仍待本人驗收，見根目錄HANDOFF H-059。

## 2026-12-04 UI v1.5.45（服務1.5.44）：切回視窗應從背景彈出
- 人類補充要從其他應用後面將Chrome帶到前方，不只還原最小化。GUI的focus點擊補Windows AllowSetForegroundWindow暫時授權，再送既有focus API。只需換GUI，不再次重啟服務。
- 服務44已依本輪同意重啟並接回A/B/C；GUI45已切換、服務44已接回A/B/C，最終紀錄見根目錄HANDOFF H-057。無電腦操作技能或真實focus測試，實機驗收待本人。

## 2026-12-04 v1.5.44：輪到後使用網站取消入口離箱
- 同輪補上切回Chrome時還原最小化視窗，focus API不等待帳號lock。人類另核准2項離線回歸，最終2/2通過；首次API測試Host fixture少了18766被403拒絕，已修測試標頭，未放寬服務驗證。人類已同意完成後重啟，保留Chrome並接回原視窗。
- 人類提供完整流程並授權實作；唯讀核對A訂單頁的showDialog／cancelDialog／lbCancel與商品隱藏欄位。已依人類要求停止電腦操作，未替A取消。
- 手動離箱支援輪到提示、輪到詳情及CartAndShipping.aspx；訂單商品核對後取消，返回同商品正常列表才重新監看。移除原ready只能等待逾時的分支，不選籤／付款，不接受後續checkout頁。
- 本輪人類同意6項離線回歸，首次6/6通過。最新建置、驗證與是否已套用請看根目錄HANDOFF H-055起；未取得新重啟同意前仍保留服務1.5.43。

## 2026-12-04 v1.5.43：B離箱持鎖根因
- B付款逾時恢復持有Account.lock呼叫enter_queue，舊版enter_queue直接await observe_queue，造成鎖直到整段排隊結束才釋放；手動requeue只受理卻無法進入執行。此次在共用enter_queue修正，提交後將監看交給Account.task並返回。
- 自動修復與售完／付款逾時恢復互斥；自動修復在lock內重查條件，避免返回列表時又啟動其他監看流程。
- 人類明確同意兩項離線回歸及本輪重啟。兩項最終均通過；首次鎖測試替身未模擬waiting已修正，未更動驗證目的。建置、實際套用與限制見根目錄HANDOFF H-050起。

## 2026-12-04 UI v1.5.42（服務維持1.5.40）
- 依人類要求隱藏商品／選箱網址，自動抓取邏輯保留；「修改帳號名稱」按鈕跨整列，不再右側空一格。設定區三個原勾選項上移補原網址位置。
- 只換GUI，不重啟服務或Chrome；語法／打包與套用結果見根目錄HANDOFF H-048起。

## 2026-12-04 UI v1.5.41（服務維持1.5.40）
- 依人類要求移除共用網址輸入與「重新連接專用 Chrome」按鈕。商品網址依A/B/C服務狀態各自顯示，開始時重讀最新狀態；不沿用舊儲存網址。首頁／登入／付款頁不能當成選定商品。
- 只換GUI即可套用；不重啟服務，不改網站分頁。開啟／登入與切回視窗保留。
- 分享輸出改以 UI_VERSION 命名，新版為 KujiDesk-share-v1.5.41。語法與打包結果見根目錄HANDOFF；自動化測試未執行。

## 2026-12-04 v1.5.40 離箱修正（待本人切換與測試）
- requeue 改單次背景任務，立即回覆受理；等待／執行時防重送，可停止。各步驟補紀錄，初始讀頁上限15秒。
- read_detail 不在返回列表後沿用舊順位，避免誤報仍有有效隊伍。
- 已有 v1.5.39 的 A/B 排隊與 C 監看，禁止自動重啟。新版使用同一 KujiDesk-T019 Runtime 保留專用登入；待本人確認可切換。
- 新增 test_requeue_background.py，未取得同意不執行。根目錄 HANDOFF H-042 起追蹤。

## 2026-12-04 T-019 測試版 v1.5.39（優先於下方歷史狀態）
- GitHub feature/T-019：參考 KEN Funbox 的 plain Chrome 登入方式。plain_chrome.py 直接啟動系統 Chrome，使用 Runtime/profiles-plain-chrome/A～C 與 19231～19233，再透過 CDP 連線。
- GUI 改「開啟／登入」，不再選取日常 Chrome 設定檔。登入由本人處理；視窗與隊伍分頁保留，不匯出 Cookie。
- 測試 Runtime 為 %LOCALAPPDATA%/KujiDesk-T019，桌面測試捷徑顯式傳 --runtime。原來源、原服務及原 Chrome 不切換；服務仍使用 18766，不能與舊服務並行。
- 實站、Cloudflare、三帳號隔離及五分頁流程待本人測試；新增 test_plain_chrome.py，未執行自動化測試。交付與建置結果以根目錄 HANDOFF.md 的 T-019 紀錄為準。
- 使用 PrintLab/Runtime/kuji-manager/venv/Scripts/python.exe 進行 py_compile 與 build_exe.py --share。

更新：2026-11-26。先讀本檔及 AGENTS.md；架構查 ARCHITECTURE.md，操作查 使用說明.md，歷史決策才讀 HANDOFF.md。

## 版本與套用狀態

| 範圍 | 版本／狀態 |
| --- | --- |
| 本機來源／最新分享 EXE | UI／服務 v1.5.37（已啟動） |
| 目前服務 | 2026-11-26 已換為 v1.5.37，loginOnly=true |
| 桌面 GUI | v1.5.37 已開啟，視窗標題已核對 |
| DC 通知程序 | 已獨立替換為 v1.5.36，已確認存活與連線心跳 |
| GitHub | 公開 main 與 Release 最新 v1.5.34；35／36 尚未同步 |

2026-11-26 使用者要求開新版本；實際發現舊服務1.5.11、所有帳號未開瀏覽器且沒有活動監看／隊伍任務，故換服務37並開新版GUI。設定與任務紀錄保留，未自動重送排隊；目前loginOnly，A/B/C closed，需本人連接Chrome再啟用控制台。重新讀帳號狀態，不依此處歷史狀態猜隊伍。

## v1.5.37 API 查詢恢復（已啟動，待本人連接Chrome）

查明接管 Chrome 後 api_wait_count 被改為回空 dict，query_inventory_api 只讀靜態 DOM。已改順位由頁內 POST SelectBoxDetail.aspx/GetLotteryBoxWaitCount，讀 d.your_waiting_no（字串或物件 d）；userId 從原頁記憶體取得，不輸出不複製 Cookie。庫存頁內 GET 當前箱頁並解析 HTML，來源標記 api。每10秒順位、每180秒庫存，手動更新庫存也查順位；查詢保留已登入分頁，不整頁刷新。30秒內最新順位優先於靜態DOM，切箱清除此優先狀態與舊庫存。失敗保留上次值，錯誤事件每類每分鐘最多一筆，驗證仍暫停。恢復查詢0籤時既有售完接續排程。

已用新 Account 方法對實站做唯讀驗證：順位10人、庫存75枚／12賞，DOM重讀不覆蓋最新順位，timeOrigin不變；更早原始接口驗證順位11人。語法檢查與v1.5.37分享打包成功。服務37已啟動；實際使用需重新連接Chrome，不能把先前唯讀測試等同本輪三帳號已接回。

## 最近修正

- v1.5.31 明確選擇 Chrome 設定檔名稱／目錄，避免 last_used 指向 A 造成 B 重複綁定。
- v1.5.34 Cloudflare DC 與本機非模態提示分開勾選，同次驗證各提示一次；彈窗需 GUI 開啟。作者只在本機停用「通過入場限制」通知，程式選項仍保留。
- v1.5.35 待套用：辨識倒數＋可見購入入口的 ready 頁；無退出入口時，離箱改等待網站釋放後返回同商品列表，可停止，不再直接 goto 後報讀不到箱子。完整流程未驗證。
- v1.5.36 已套用通知程序：一般 uncertain 同箱同 note 持續15秒才通知，恢復即取消；按帳號／商品／箱號去重，跨重排沿用。repeat_enabled 仍生效；Cloudflare、ready、售完不延遲。

## 開發入口與命令

- （2026-12-06 起）入口 desktop.py；主視窗 native_ui.py（Discord 設定 native_discord.py、執行紀錄 native_logs.py、顏色 ui_theme.py）＋ui_client.py；服務 manager.py；帳號流程 account*.py；網站常數與解析 kuji_site.py；DOM 解析 details.py；通知 notifications.py＋discord_bot.py；手機面板 remote_panel.py＋remote/（由通知程序帶起，T-033 起與 Discord Bot 並存）。完整資料流見 ARCHITECTURE.md，命令見 README.md。
- 本機使用 ../../Runtime/kuji-manager/venv/Scripts/python.exe；可攜來源依 README 建立 .venv。
- 語法：python -m py_compile manager.py native_ui.py native_discord.py native_logs.py ui_theme.py notifications.py details.py desktop.py build_exe.py
- 分享打包：python build_exe.py --share，最新輸出 ../KujiDesk-share-v1.5.37/KujiDesk.exe。
- 舊回歸入口：python -m unittest test_manager test_login_store test_notifications test_entry_tabs test_service_runtime。部分契約過時；依使用者要求近期未跑離線測試。
- 執行中版本以已認證 Client(runtime).alive() 核對，不輸出完整 state／設定或 token。

## 驗證範圍

已驗證：語法與 Windows 打包、既有 Chrome 多 profile 連接、頁內 fetch HTTP200／100箱且 timeOrigin 不變、同 profile window.open、v1.5.34 設定頁、Discord 實際測試 HTTP200、v1.5.36 通知程序存活且 connected=true。GitHub v1.5.34 已核對40份來源雜湊。

未驗證：其他電腦首次啟動、五分頁完整入場通過、新 Cloudflare DC／彈窗的實際挑戰觸發、35倒數釋放後自動接續、36刻意觸發異常穩定／復原／跨重排去重。不得將語法檢查或打包稱為實站成功。

## 下一步

取得本輪重啟授權才套用服務37（包含35離箱修正）；保留本人 Chrome，重新連線後確認實際離箱接續。通知36不需等待服務重啟。GitHub若再次更新，需同步來源、文件、來源雜湊與Release，勿覆蓋根目錄原始 v1.5.13 EXE。
