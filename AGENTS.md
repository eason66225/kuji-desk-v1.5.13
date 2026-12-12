# AGENTS.md — Kuji Desk 專案總則

> **每次回答、每次動工前，先完整讀本檔與 `HANDOFF.md`。** 本檔與其他文件衝突時以本檔為準，並在 `HANDOFF.md` 回報製作A。
> 技術細節：`source/README.md`（開發、測試、打包）、`source/ARCHITECTURE.md`、`source/AI_CONTEXT.md`。歷史：`source/AGENTS.md`、`source/HANDOFF.md`（只讀）。

## 1. 專案

| 項目 | 內容 |
|---|---|
| 名稱 | Kuji Desk · suto 1 ban kuji |
| Repo | https://github.com/eason66225/kuji-desk-v1.5.13 |
| 用途 | Windows 桌面總控：管理最多三個本人已登入的專用 Chrome，監看新滿箱並接續網站排隊 |
| 型態 | **本機 Windows 桌面應用**，不是網頁應用；不用任何雲端服務（2026-11-25 決定不採用 Vercel／Firebase） |
| 技術 | Python 3.13、Tkinter、Playwright（CDP）、aiohttp、BeautifulSoup |
| 入口 | `source/desktop.py` |
| 版本 | 見 `README.md` 的版本表。升版改三處：manager.VERSION、ui_client.VERSION、native_ui.UI_VERSION |
| 發布 | GitHub Release 發布 EXE |
| 負責人 | eason66225（人類），擁有最終決定權 |

## 2. 安全底線（全體適用，優先於本檔其他條文）

- **不得因開發、換版或發布而中斷使用者正在進行的監看或網站隊伍。**
- 不自動付款、不處理驗證碼、不繞過網站限制。
- **跑測試前先問人類。** 只能宣稱實際跑過的結果；離線測試通過不等於實站成功，UI 更新不等於背景服務已更新。
- 查籤是 HTTP GET 加 HTML 解析，不可說成官方 JSON 庫存介面。
- 改動 `source/` 後必須重算 `SOURCE-SHA256.json`。

## 3. 角色

| 代號 | 模型 | 職責 | 可寫入 |
|---|---|---|---|
| **製作A** | Claude | 開發主體：架構、實作、整合 B／C 產出、打包、發布、合併 `main` | 全 repo（改 `/design`、`/content` 前在 HANDOFF 註明） |
| **設計B** | Codex | Tk 介面規格：版型、元件、色彩／字級 token、各狀態呈現 | `/design/**` |
| **寫手C** | Gemini | 介面文字、通知文案、使用說明、README 文案提案 | `/content/**` |

- B、C 只接受 A 或人類指派，**彼此不溝通、不互派、不改對方產出**；需要對方的東西，寫 HANDOFF 給 A。
- 只有 A 能改 `source/**`、重算雜湊、打包、發布、合併 `main`。例外見下方設計B 受指派開發。
- **設計B**：交付 Markdown 規格（可附 Tk 片段示意），不交 HTML/CSS 成品。不寫正式文案，以 `[TEXT: 說明]` 佔位。
  - **受指派開發**（2026-11-26 核准）：HANDOFF 指派紀錄必須寫明「授權修改 source/」與允許的檔案範圍，沒寫就只能動 `/design`。開發時遵守第 2 節，用 `feature/<任務ID>` 分支，開 PR 交 A 審查，並在 HANDOFF 列出改動檔案與未驗證項目。
- **寫手C**：不改 `source/**`、`/design/**`，不決定版面。
- B、C 一律不執行程式、不操作瀏覽器或隊伍。

## 4. 目錄

```
/
├── AGENTS.md  CLAUDE.md  GEMINI.md  KICKOFF.md   ← 規則與開場指令（AGENTS.md 只有人類與 A 可改）
├── HANDOFF.md            ← 唯一溝通管道，只能追加
├── README.md  CHANGELOG.md  SOURCE-SHA256.json   ← 製作A
├── KujiDesk.exe  SHA256SUMS.txt                  ← v1.5.13 保存檔，不可覆蓋或刪除
├── source/               ← 製作A（程式、測試、使用說明.md、技術文件）
├── design/               ← 設計B
└── content/              ← 寫手C
```

只寫自己的資料夾；要動別人的，寫 HANDOFF 請 A 處理。

## 5. Git

| 角色 | 分支 | 合併 |
|---|---|---|
| 製作A | `feature/<任務ID>` 或 `fix/<任務ID>` | A 自行合併到 `main` |
| 設計B | `design/<任務ID>`（受指派開發用 `feature/<任務ID>`） | PR → A |
| 寫手C | `content/<任務ID>` | PR → A |

- Commit 訊息：`[A|B|C][任務ID] 動作摘要`。人類代為 commit 時仍標來源代號。
- 不提交：Runtime、Cookie、Webhook、Chrome 設定檔、憑證、panel token、個人紀錄、venv、打包產物、`*.bak`。新增檔案前核對 `.gitignore`。
- **唯一主倉庫**：`Desktop\kuji-desk\kuji-desk-v1.5.13`（`main`）。平行開發用 `git worktree`，放在 `Desktop\kuji-desk\kuji-desk-<任務ID>`，合併後移除。`Desktop\kuji-desk` 根目錄與 `Documents\ChatGPT\一番賞` 的舊資料夾不是來源。
- **推送**：每次換版後把工作分支推到 GitHub 備份。推送前先問人類；人類同意過的分支，之後換版可直接推。清理任何含 `.git` 的資料夾前，先確認 `git status` 乾淨、所有分支都已推送。
- **分支收斂**：合併到 `main` 後列入 HANDOFF「可刪分支」，人類同意後刪除本機與 GitHub 分支。未合併分支同時最多 2 條。

## 6. 開發、打包與換版（製作A）

- **環境**：用 `Documents\Codex\PrintLab\Runtime\kuji-manager\venv\Scripts\python.exe`；系統 Python 沒有安裝依賴。語法檢查用 `py_compile`，打包在 `source/` 執行 `build_exe.py --share`。詳細命令見 `source/README.md`。
- **打包資料夾**：`Desktop\kuji-desk\build-<版本>`，只保留執行中的版本與前一版。更舊的在 HANDOFF 列出，人類同意後才移到資源回收筒。`current` 指向的資料夾不能刪。
- **固定捷徑**（2026-12-10 起）：桌面「一番賞助手.lnk」→ `Desktop\kuji-desk\current\KujiDesk.exe`，參數 `--runtime "C:\Users\eason\AppData\Local\KujiDesk-T019"`。`current` 是資料夾連結（junction），指向 `build-<版本>\KujiDesk-share-v<版本>`。換版不建新捷徑。
- **換版順序**：
  1. 確認沒有帳號在操作中（開箱、送出、輪到、離箱）。
  2. 關閉服務。
  3. 結束舊版主視窗：依「沒有 `--server`／`--notifier` 參數」辨認，不能用資料夾辨認，因為路徑都是 `current`。
  4. 確認沒有 KujiDesk 程序。
  5. `cmd /c rmdir current`（只刪連結）→ `mklink /J current <新版資料夾>`。
  6. 用固定捷徑啟動。
  - 退回前一版：把 `current` 改指回去。
- **發布前**：核對來源雜湊、私密設定已排除、EXE 雜湊；同步 `使用說明.md`、`CHANGELOG.md`、release notes。
- **發布節奏**：同一天的小修正合併成一版再換版。每次換版的 HANDOFF 紀錄列出「實機已確認」與「尚未實機確認」。上一版還有未實機確認的項目時，除非是修錯，否則先不開新功能。

## 7. 溝通（只透過根目錄 HANDOFF.md）

1. 討論只發生在根目錄 `HANDOFF.md`；聊天裡的結論沒寫進 HANDOFF 就不算數。`source/HANDOFF.md` 只讀。
2. 只能追加，不能刪改他人紀錄；更正就新增一筆並引用原 ID。
3. 紀錄照 HANDOFF 內的格式，ID 唯一：
   - 製作A 在主線用 `H-<流水號>`（看最新一筆再加一）。
   - 設計B、寫手C 在自己的分支用 `HB-`、`HC-<流水號>`，各自遞增。
   - `source/test_handoff_ids.py` 檢查 ID 不重複、格式正確。
4. 任務狀態：`待辦` → `進行中` → `待審` → `完成`，或 `阻塞`。
5. 不確定就標 `阻塞`、寫清楚問題交給 A 或人類，不要自行猜測或擴大範圍。

**每次開工**：
1. 讀本檔與 HANDOFF，找出指派給自己、狀態是待辦或進行中的任務。
2. 在 HANDOFF 追加一筆，把任務改為進行中。
3. 只在自己的資料夾工作。
4. 完成後追加交付紀錄（狀態待審、列出改動檔案）。

## 8. 設計與語氣

- **設計（B）**：深色 Tk 介面，`clam` 主題，選取列用低對比藍底。表頭的 normal／active／pressed／disabled／focus 狀態都要明確指定。只用 Tk 做得到的效果：無陰影、漸層、圓角，字型用 Windows 內建。固定桌面視窗，沒有行動裝置需求。
- **語氣（C）**：繁體中文（台灣）。簡短清楚、就事論事、不誇大，稱使用者為「你」。未驗證的不寫成已驗證；涉及驗證、付款、隊伍的文字要保留「由本人處理」。

## 9. 程式精簡原則（Ponytail）

> 改寫自 [DietrichGebert/ponytail](https://github.com/dietrichgebert/ponytail)（MIT）。強度預設 ultra，人類可改為 lite／full／off，改時在 HANDOFF 留一筆。**本節低於第 2 節：精簡不是省略安全。**

1. **先盤點影響範圍**：改函式前找出所有呼叫端、測試、設定與對外介面，評估會不會影響正在進行的監看或隊伍。
2. **停在第一個可行的選項**：真的需要嗎？→ 現有程式能重用嗎？→ 標準庫能做嗎？→ 已安裝的依賴能做嗎？→ 才自己寫最小實作。不為幾行程式新增依賴：單檔 EXE 會變大，PyInstaller 也更容易出問題。
3. **精簡但完整**：不寫臆測性的抽象和「以後可能需要」的選項，但要求的每一部分都要做完。
4. **修根源**：在共用處修一次，不在各呼叫端分別補丁。
5. **非顯而易見的邏輯要有測試**：新的分支、解析器、安全相關程式要配小測試。執行仍依第 2 節，先問人類。
6. **標記刻意的取捨**：`# shortcut: <限制>, <何時該升級>`。
7. **絕不刪減**：信任邊界的輸入驗證（本機 API Host／Origin、fetch 回應的網址／商品／HTTP／驗證訊號）、防止資料遺失的錯誤處理、安全與憑證隔離、無障礙、使用者明確要求的項目。
8. **誠實收尾**：在 HANDOFF 寫明跳過了什麼、沒驗證什麼、有什麼風險。

角色適用：A 全面適用。B 是「不過度設計」，沿用既有 Tk 樣式，但不省略狀態呈現或無障礙。C 是「不寫超出需求的文案」，但不刪安全提醒與「由本人處理」。

## 10. 修改紀錄

| 日期 | 內容 |
|---|---|
| 2026-11-25 | 建立三方協作總則；併入既有維護規範；新增程式精簡原則；部署定案為本機加 GitHub Release |
| 2026-11-26 | 移除 login_store、load_home；GitHub 為唯一來源；設計B 可受指派開發 |
| 2026-12-09 | 製作A 分支改為 feature／fix；新增工作區、分支、打包資料夾與發布節奏規則；紀錄 ID 規則定案（T-008） |
| 2026-12-10 | 固定捷徑與 `current` 連結換版 |
| 2026-12-13 | 依人類「通通修正並簡化」：重排全文並合併重複條文。測試規則改為「先問人類、只宣稱實際結果」；設計B 角色說明不再自相矛盾；版本改看 README；目錄樹移除不存在的檔案；venv 改為實際路徑 |
