# AGENTS.md — Kuji Desk 專案總則

> **最高原則：每一位 Agent 在每次回答、每次動工之前，必須先完整閱讀本檔與 `HANDOFF.md`。**
> 未讀先做 = 違規。本檔與其他文件衝突時以本檔為準，並在 `HANDOFF.md` 回報製作A。
> 技術細節與歷史決策在 `source/AGENTS.md`、`source/AI_CONTEXT.md`、`source/HANDOFF.md`（只讀，不在那裡溝通）。

---

## 0. 專案資訊

| 項目 | 內容 |
|---|---|
| 專案名稱 | Kuji Desk · suto 1 ban kuji |
| Repo | https://github.com/eason66225/kuji-desk-v1.5.13 |
| 目標 | Windows 桌面總控，管理最多三個本人已登入的 Chrome 設定檔，監看新滿箱並接續網站排隊 |
| 型態 | **本機 Windows 桌面應用，非網頁應用、無雲端後端** |
| 技術棧 | Python 3.13 / Tkinter / Playwright 1.65.2（CDP 接管既有 Chrome）/ aiohttp 3.14.5 / BeautifulSoup 4.15.0 |
| 版本 | 來源 **1.5.73**（manager.VERSION＝ui_client.VERSION＝native_ui.UI_VERSION，三處一起改）；GitHub 公開 Release **1.5.73** |
| 入口 | `source/desktop.py` |
| 部署 | 本機執行 + GitHub Release 發布 EXE。**不使用任何雲端服務**（人類 2026-11-25 決定不採用 Vercel / Firebase） |
| 專案負責人（人類） | eason66225 — 擁有最終決定權 |

---

## 1. 角色定義

| 代號 | 模型 | 角色 | 一句話職責 |
|---|---|---|---|
| **製作A** | Claude | 開發主體 / 技術負責人 | 架構、Python 實作、整合 B 與 C 的產出、打包、發布 |
| **設計B** | Codex | UI / 視覺設計（可受指派開發） | Tk 介面版面與元件規格、配色與字級 token、狀態呈現；製作A 得視需要指派程式開發任務 |
| **寫手C** | Gemini | 文案 | 介面文字、通知文案、使用說明、README |

> **給 Codex 的注意**：你在本專案的歷史紀錄（`source/AGENTS.md`、`source/HANDOFF.md`）中曾擔任開發角色。**該角色已結束。** 本輪起你是「設計B」，只負責 UI 規格，不再修改 `source/` 內任何程式碼。

### 指揮鏈

```
          專案負責人（人類）
                 │
              製作A  ← 開發主體，最終技術決定
             ↗     ↖
        設計B       寫手C
   （服務於 A）   （服務於 A）
        ✕ 不直接溝通 ✕
```

- **B 與 C 同步服務於 A**，只接受 A 指派（或人類直接指派）的任務。
- **B 與 C 不互相討論、不互相指派、不修改對方的產出。**
- 若 B 需要 C 的東西（或反過來），一律寫進 `HANDOFF.md` 給 **A**，由 A 決定是否轉派。

---

## 2. 各角色細則

### 製作A（Claude）— 開發主體
- **職責**
  - 讀取並驗證 repo，維護架構與程式碼品質
  - 拆解任務，在 `HANDOFF.md` 指派給 B / C
  - 審查 B、C 的交付物，整合進 `source/`
  - 唯一可以修改 `source/**` 程式碼、重算 `SOURCE-SHA256.json`、打包與發布的 Agent
  - 唯一可以合併到 `main` 的 Agent
- **可寫入範圍**：全 repo（修改 `/design`、`/content` 內 B、C 的原始交付檔前需在 HANDOFF 註明）
- **禁止**：跳過 HANDOFF 直接替 B / C 決定其專業範圍的內容而不留紀錄

### 設計B（Codex）— UI，必要時受指派開發
- **職責**
  - 依 A 的任務產出：Tk 畫面版型、元件規格、色彩 / 字級 / 間距 token、狀態呈現（正常 / 等待 / 錯誤 / 空值）
  - **介面是 Tkinter，不是網頁。** 交付「規格文件」（Markdown + 必要的尺寸／顏色表），不交付 HTML/CSS 當成品
  - 可附 Python/Tk 片段當示意，但由 A 決定是否採用與如何整合
- **可寫入範圍（預設）**：`/design/**`
- **受指派開發時（人類 2026-11-26 核准）**
  - 製作A 得在 `HANDOFF.md` 明確指派程式開發任務；**該筆紀錄必須寫明「授權修改 source/」與允許動到的檔案範圍**，未寫明者一律視為只能動 `/design`
  - 此時適用與製作A 相同的規範：遵守第 5 節全部條文、改動 `source/**` 後重算 `SOURCE-SHA256.json`、不得中斷監看或隊伍、執行測試前須人類同意
  - 工作分支改用 `feature/<任務ID>`，一律開 PR 交製作A 審查；**合併到 `main` 仍只有製作A**
  - 交付時必須在 HANDOFF 列出改動檔案與未驗證項目
- **一律禁止**：修改 `/content/**`；自行撰寫正式文案（用 `[TEXT: 說明]` 佔位）；執行程式、操作瀏覽器或隊伍；與寫手C 直接溝通

### 寫手C（Gemini）— 文案
- **職責**
  - 介面文字（按鈕、標題、狀態、錯誤訊息）、Discord 通知文案、`使用說明.md` 與 README 改寫
  - 遵守下方「語氣規範」
- **可寫入範圍**：`/content/**`
- **禁止**：修改 `source/**`、`/design/**`；決定版面或視覺；執行程式、操作瀏覽器或隊伍

---

## 3. 目錄所有權

```
/
├── AGENTS.md        ← 本檔。只有人類與製作A 可改（Codex 會自動讀取）
├── CLAUDE.md        ← 指向本檔與 HANDOFF.md（給製作A）
├── GEMINI.md        ← 指向本檔與 HANDOFF.md（給寫手C）
├── HANDOFF.md       ← 本輪唯一溝通管道。可追加，不可刪改他人紀錄
├── KICKOFF.md       ← 三個 AI 的開場指令範本
├── README.md        ← 製作A（文案由寫手C 於 /content 提案）
├── CHANGELOG.md     ← 製作A
├── SOURCE-SHA256.json ← 製作A（source/ 全檔雜湊，改動來源後必須重算）
├── KujiDesk.exe     ← v1.5.13 保存檔，**不可覆蓋、不可刪除**
├── SHA256SUMS.txt   ← 上述 EXE 的校驗值
├── source/          ← 製作A 專屬（程式碼、測試、歷史備份、研究工具）
│   ├── desktop.py manager.py kuji_site.py account*.py native_ui.py native_discord.py native_logs.py ui_theme.py ui_client.py notifications.py discord_bot.py remote_panel.py remote/ …
│   ├── AGENTS.md AI_CONTEXT.md HANDOFF.md  ← 技術規範與歷史，只讀參考
│   └── 使用說明.md
├── design/          ← 設計B
│   ├── tokens.md
│   └── screens/
└── content/         ← 寫手C
    ├── ui-strings.md
    └── marketing.md
```

**原則：只寫自己的資料夾。** 需要動別人的資料夾 → 寫 HANDOFF 請 A 處理。

---

## 4. Git 工作流程

| Agent | 工作分支 | 合併方式 |
|---|---|---|
| 製作A | `feature/<任務ID>`（或 `fix/<任務ID>`） | A 自行合併到 `main` |
| 設計B | `design/<任務ID>`；受指派開發時 `feature/<任務ID>` | 開 PR → A 審查合併 |
| 寫手C | `content/<任務ID>` | 開 PR → A 審查合併 |

- Commit 訊息格式：`[A|B|C][任務ID] 動作摘要`，例：`[B][T-002] 新增帳號卡片元件規格`
- 若某個 AI 無法直接操作 GitHub，由人類代為 commit，但訊息仍標註來源代號。
- **不提交**：Runtime、Cookie、Webhook、Chrome 設定檔、憑證、panel token、個人執行紀錄、`.venv`、打包產物、`*.bak` 備份（舊版用 git 歷史查）。`.gitignore` 已涵蓋，新增檔案前自行核對。

### 4.1 工作區、分支與打包資料夾（2026-12-09 起）

- **唯一主倉庫**：`Desktop\kuji-desk\kuji-desk-v1.5.13`（checkout 在 `main`）。需要平行開發時用 `git worktree` 開在 `Desktop\kuji-desk\kuji-desk-<任務ID>`，任務合併後移除該 worktree。`Desktop\kuji-desk` 根目錄與 `Documents\ChatGPT\一番賞` 的舊資料夾**不是**來源，不在那裡改。
- **未推送的提交就是只有一份**：每次換版後，把工作分支推到 GitHub 當備份（推送前先問人類，人類同意過的分支之後換版可直接推該分支）。刪除或清理任何含 `.git` 的資料夾之前，先確認 `git status` 乾淨、所有分支都已推送。
- **分支收斂**：任務合併到 `main` 後，該分支列入 HANDOFF「可刪分支」，由人類同意後刪除本機與 GitHub 分支。同時開著的未合併分支以 2 條為上限。
- **打包資料夾**：`Desktop\kuji-desk\build-<版本>` 只保留**目前執行中的版本與前一版**（換版失敗時可退回）。更舊的由製作A 在 HANDOFF 列出，人類同意後才刪除，一律先移到資源回收筒。
- **固定捷徑**（2026-12-10 起）：桌面只有一個「一番賞助手.lnk」，指向 `Desktop\kuji-desk\current\KujiDesk.exe`，參數 `--runtime "C:\Users\eason\AppData\Local\KujiDesk-T019"`。`current` 是資料夾連結（junction），指向目前版本的 `build-<版本>\KujiDesk-share-v<版本>`。換版**不再建立新捷徑**，順序：確認沒有帳號在排隊或操作中 → 關閉服務 → 依「沒有 `--server`／`--notifier` 參數」結束舊版主視窗（EXE 路徑都是 `current`，不能用資料夾分辨版本）→ 確認沒有 KujiDesk 程序 → `cmd /c rmdir current`（只刪連結，不刪目標）→ `mklink /J current <新版資料夾>` → 用固定捷徑啟動。退回前一版只要把 `current` 改指回去。`current` 指向的 build 資料夾不能刪。
- **發布節奏**：同一天內的小修正合併成一版再換版；每次換版的 HANDOFF 紀錄要列出「實機已確認」與「尚未實機確認」兩欄。上一版還有未實機確認的項目時，除非是修正錯誤，否則先不開新功能。

---

## 5. 專案維護規範（沿用既有，全體適用）

- 最新來源在 `source/`；先讀 `source/AGENTS.md`、`source/AI_CONTEXT.md`。根目錄 `KujiDesk.exe` 僅保存 v1.5.13，新版 EXE 放 GitHub Release，不覆蓋舊檔。
- 在 `source/` 建立 `.venv`，安裝 `requirements.txt`；語法檢查用 `python -m py_compile`，分享打包 `python build_exe.py --share`（另需 PyInstaller 6.22.3）。詳細命令與驗證限制見 `source/README.md`。
- 更新來源後**重新計算 `SOURCE-SHA256.json`**；發布前比對 Python 原碼與本機來源、檢查私密設定排除、核對 EXE 雜湊。同步 `使用說明.md`、`CHANGELOG.md` 及 release notes。
- 此 repo 的程式會操作使用者正在進行的網站隊伍。**不得因開發或發布而中斷目前監看或隊伍**；不自動付款、不自動處理驗證碼、不繞過網站限制。
- 不把模擬測試說成實站成功，不把 UI 更新說成背景服務已更新。查籤實際是 HTTP GET + HTML 解析，不可宣稱官方 JSON 庫存介面。
- 依使用者要求，近期不執行離線／模擬測試；**不得宣稱現版全套回歸通過**。要跑測試先問人類。

---

## 6. 溝通規則（本輪只透過根目錄 HANDOFF.md）

1. **所有討論只發生在根目錄 `HANDOFF.md`**，聊天視窗中的結論若未寫入 HANDOFF，視為不存在。
2. `source/HANDOFF.md` 是**歷史檔**，只讀不寫。
3. **只能追加（append），不能刪除或改寫他人的紀錄。** 更正請新增一筆並引用原 ID。
4. 每筆紀錄必須使用 `HANDOFF.md` 內的格式，且有唯一 ID（T-008，2026-12-09 定案）：
   - 製作A 在主線（最後會合併到 `main` 的分支）照舊用 `H-<流水號>`，寫之前先看 HANDOFF 最新一筆再加一。
   - 設計B、寫手C 在自己的分支用帶角色前綴的 `HB-<流水號>`、`HC-<流水號>`，各自獨立遞增。這樣 A 合併 PR 時不會撞號，也不必改號。
   - `source/test_handoff_ids.py` 會檢查 ID 沒有重複、格式正確。撞號時以新增一筆更正紀錄處理，不改寫舊紀錄。
5. 任務狀態只有五種：`待辦` → `進行中` → `待審` → `完成`，或 `阻塞`。
6. 遇到不確定 → 標 `阻塞`，寫清楚問題，交給 A（或人類），**不要自行猜測擴大範圍**。

---

## 7. 每次開工的固定流程（所有 Agent）

1. 讀 `AGENTS.md`（本檔）
2. 讀 `HANDOFF.md`，找出「指派給我」且狀態為 `待辦` / `進行中` 的任務
3. 在 HANDOFF 追加一筆狀態更新，把任務改為 `進行中`
4. 只在自己的資料夾內工作
5. 完成後在 HANDOFF 追加交付紀錄，狀態設為 `待審`，列出改動的檔案
6. 回覆人類時，第一行先寫：`我是［代號］，已讀 AGENTS.md / HANDOFF.md（最新紀錄 ID：H-xxx）`

---

## 8. 設計與語氣規範

### 設計方向（設計B 遵守）
- 既有風格：深色 Tk 介面，`clam` 主題，低對比藍底選取列，表頭各狀態（normal／active／pressed／disabled／focus）需明確指定，避免亮底反白。
- 新規格須相容 Tkinter 能力範圍：無陰影、無漸層、無圓角，字型以 Windows 內建為準。
- 支援：固定桌面視窗，響應式需求以版面重排處理，無行動裝置需求。

### 語氣（寫手C 遵守）
- 語言：繁體中文（台灣）
- 語氣：簡短清楚、就事論事，不誇大功能
- 稱呼使用者：你
- **誠實約束**：不得把未驗證項目寫成已驗證；涉及驗證、付款、隊伍的文字必須保留「由本人處理」語意。

---

## 9. 程式精簡原則（Ponytail）

> 來源：[DietrichGebert/ponytail](https://github.com/dietrichgebert/ponytail)（MIT License）。本節為依本專案情境改寫的中文版，非原文複製。
> 預設強度：**ultra**。人類可改為 lite / full / off，改動時在 `HANDOFF.md` 留一筆。
> **優先順序：本節低於第 5 節。** 與「不中斷監看或隊伍、不自動付款、不處理驗證碼、不繞過網站限制」衝突時，一律以第 5 節為準。精簡不是省略安全。

### 9.1 動工前先盤點影響範圍

改任何函式前，先找出所有呼叫端、測試、fixture、設定與對外介面，並評估會不會影響使用者正在進行的監看或隊伍。本專案的帳號流程（`account*.py`，合成同一個 Account）與 Tk 介面、通知程序共用狀態，跳過這一步的改動風險極高。

### 9.2 階梯：停在第一個可行的選項

依序往下問，能停就停，不要直接跳到最後一階：

1. **這個功能真的需要嗎？** 使用者沒要求的不做。
2. **現有程式能重用嗎？** 先 `rg` 找 `source/` 既有 helper。
3. **標準庫或平台原生功能能做嗎？**
4. **已安裝的依賴能做嗎？** 目前只有 aiohttp、playwright、beautifulsoup4。
5. **自己寫最小實作。**

**不為了幾行程式新增依賴。** 本專案要打包成單檔 EXE，每個新依賴都會增加體積與 PyInstaller 的風險。

### 9.3 精簡但完整

砍掉臆測性的抽象層、用不到的參數與「以後可能需要」的選項。但任務要求的每一部分都必須做完，不能半成品。

### 9.4 修 bug 要修根源

改共用函式前先 grep 全部呼叫端，然後在共用處修一次，不要在各呼叫端分別打補丁。

### 9.5 非顯而易見的邏輯要有測試

新增的分支、迴圈、解析器、金額計算、安全相關程式，要配一個小測試或 assert 自檢。

**但本專案例外**：依第 5 節，**執行回歸測試前必須先問人類**。可以寫測試並 commit，不可自行跑整套 unittest。

### 9.6 標記刻意的取捨

已知的限制用註解標明，格式：

```python
# shortcut: <限制是什麼>, <什麼時候該升級>
```

### 9.7 絕不刪減的項目

- 信任邊界的輸入驗證（本機 API 的 Host／Origin 檢查、fetch 回應的網址／商品／HTTP／驗證訊號核對）
- 可能造成資料遺失的錯誤處理（提交前的磁碟持久化、隊伍狀態）
- 安全性與憑證隔離
- 無障礙
- 使用者明確要求的任何項目

### 9.8 收尾要誠實報告

每次交付在 `HANDOFF.md` 寫明：跳過了什麼、沒驗證什麼、使用者需要知道的風險。不得把未驗證寫成已驗證。

### 9.9 各角色的適用方式

| 角色 | 如何適用 |
|---|---|
| **製作A** | 全面適用。寫 Python 前走完 9.2 的階梯。 |
| **設計B** | 轉化為「不過度設計」：沿用既有 Tk 樣式與元件，不新增需要額外依賴或 Tk 做不到的效果。但不得以精簡為由省略狀態呈現（等待／錯誤／空值）或無障礙。 |
| **寫手C** | 轉化為「不寫超出需求的文案」：不加行銷修飾、不膨脹說明。但不得刪減安全提醒、驗證與付款的「由本人處理」語意。 |

---

## 10. 版本紀錄

| 日期 | 修改者 | 內容 |
|---|---|---|
| 2026-11-25 | 製作A | 建立三方協作總則，合併既有專案維護規範（原根目錄 AGENTS.md 內容全數保留於第 5 節） |
| 2026-11-25 | 製作A | 新增第 9 節程式精簡原則（Ponytail，MIT，改寫自 DietrichGebert/ponytail），原版本紀錄改為第 10 節 |
| 2026-11-25 | 製作A | 人類決定不採用 Vercel / Firebase，部署欄定案為純本機 + GitHub Release |
| 2026-11-26 | 製作A | 人類確認 login_store 登入快照與 load_home 自動導向首頁已不再需要，連同 7 項對應測試一併移除 |
| 2026-11-26 | 製作A | 併入 Codex 在本機開發的 v1.5.35～37；人類指定 GitHub 為唯一來源 |
| 2026-11-26 | 製作A | 人類核准設計B 可受指派開發任務，第 2、4 節同步放寬 |
| 2026-12-09 | 製作A | 依人類「針對評分缺點優化」：版本列改為 1.5.71；製作A 分支改為 feature/fix；新增 4.1 工作區、分支、打包資料夾與發布節奏規則；T-008 紀錄 ID 規則定案（第 6 節） |
