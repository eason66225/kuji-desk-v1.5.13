# HANDOFF.md — 唯一溝通管道

> 開工前先讀 `AGENTS.md` 與本檔。
> **只能在檔案底部「紀錄」區追加**，不可刪改他人紀錄。看板區由製作A 維護。
> `source/HANDOFF.md` 是歷史檔，只讀不寫。

---

## 📋 任務看板（製作A 維護，反映最新狀態）

| 任務ID | 標題 | 負責 | 狀態 | 依賴 | 最後更新紀錄 |
|---|---|---|---|---|---|
| T-001 | 讀取並驗證 repo，回報架構 | 製作A | 完成 | — | H-002 |
| T-001b | Vercel / Firebase 用途確認 → 決定不採用 | 人類 | 完成 | T-001 | H-005 |
| T-001c | 合併協作檔與既有 AGENTS.md，修正 source 殘字 | 製作A | 完成 | T-001 | H-005 |
| T-002 | 審查 native_ui.py 現有 Tk 介面，產出 design/tokens.md 與畫面規格 | 設計B | 待審 | T-001c | H-009 |
| T-003 | 盤點介面文字與 DC 通知文案 | 寫手C | 完成 | T-001c | H-013 |
| T-003b | 改寫第一次使用教學（使用說明.md） | 寫手C | 完成 | T-003 | H-013 |
| T-006 | 套用 ui-strings.md 的建議到 source/，統一命名 | 製作A | 待審 | T-003 | H-014 |
| T-007 | 套用 design/T-002 的按鈕對比度修正 | 製作A | 待審 | T-002 | H-015 |
| T-004 | 跑實際測試並診斷 | 製作A | 待審（診斷完成，修復待決定） | T-006 | H-016 |
| T-004b | 修復 test_entry_tabs 的 CDP 替身 | 製作A | 待審（已完成，6/6 通過） | T-004 | H-017 |
| T-004d | 處理 6 項「測試目的已失效」的測試 | 製作A | 完成（3 項隨 T-010 刪除，其餘併入下列改寫） | T-004b | H-067 |
| T-010 | 移除 load_home 與 login_store 死程式碼 | 製作A | 待審 | T-004b | H-018 |
| T-004c | 釐清行為差異是測試過時或程式回歸 | 製作A | 完成（三項均為測試過時） | T-004 | H-036 |
| T-004d | 改寫 5 項過時測試 | 製作A | 待審（Windows 全套 115/115） | T-004c | H-067 |
| T-009 | 複核並調整綠／紅按鈕文字色 | 設計B | 完成 | T-007 | H-022 |
| T-013 | 套用 T-009 的停用配色到 native_ui.py | 製作A | 待審 | T-009 | H-022 |
| T-014 | 將 GitHub 來源同步回 work\\kuji-manager | 製作A | 完成 | T-011 | H-023 |
| T-015 | 建置 v1.5.38 EXE | 設計B | 完成 | T-017 | H-034 |
| T-017 | 修正版本號寫死三處的根因 | 製作A | 完成 | T-015 | H-034 |
| T-018 | 實機驗收 v1.5.38（啟動、介面、顏色） | 人類 | 完成（縮放層級待補） | T-015 | H-035 |
| T-016 | 將本機較新的 AI_CONTEXT.md、CODEX_PROGRESS.md 反向同步到 GitHub | 設計B | 完成 | T-014 | H-027 |
| T-008 | 紀錄 ID 改用角色前綴避免撞號 | 製作A | 完成（A 用 H-，B／C 用 HB-／HC-） | — | H-134 |
| T-004 | 更新過時測試契約，恢復可跑的回歸 | 製作A | 待審（Windows 全套 115/115） | T-001c | H-067 |
| T-005 | 併入 Ponytail 程式精簡原則為 AGENTS.md 第 9 節 | 製作A | 完成 | T-001c | H-005 |

| T-011 | 併入 Codex 的 v1.5.35～37，確立 GitHub 為唯一來源 | 製作A | 待審 | T-010 | H-019 |
| T-012 | 設計B 角色放寬為可受指派開發 | 製作A | 完成 | — | H-019 |
| T-025 | Discord Bot 手機遙控（重新查看／開始／停止／離箱） | 製作A | 進行中 | — | H-068 |
| T-026 | Discord 遙控訊息與設定對話框的介面規格 | 設計B | 待審 | T-025 | H-071 |
| T-027 | Discord Bot 手機遙控設定教學（給分享對象） | 寫手C | 待辦 | T-025 | H-077 |
| T-029 | 自動重排條件（指定賞歸零、前方人數上限、可調賞數查詢間隔） | 製作A | 完成（v1.5.63 已發布） | — | H-104 |

狀態：`待辦` / `進行中` / `待審` / `完成` / `阻塞`

---

## 🧾 紀錄格式（複製使用）

```markdown
### H-xxx ｜ YYYY-MM-DD HH:MM ｜ 寄件：[製作A|設計B|寫手C|人類] → 收件：[製作A|設計B|寫手C|人類]
- 類型：指派 / 狀態更新 / 交付 / 提問 / 回覆 / 阻塞 / 更正
- 任務：T-xxx
- 引用：H-xxx（回覆或更正時填）
- 內容：
  - …
- 改動檔案：
  - `path/to/file`
- 需要對方做什麼：
  - …
- 狀態：待辦 / 進行中 / 待審 / 完成 / 阻塞
```

規則提醒：
- 設計B、寫手C 的「收件」只能是 **製作A** 或 **人類**，不可互寄。
- ID 依序遞增，追加前先看最後一筆 ID。

---

## 📜 紀錄（只能往下追加）

### H-001 ｜ 2026-11-25 20:02 ｜ 寄件：人類 → 收件：製作A、設計B、寫手C
- 類型：指派
- 任務：T-001、T-002、T-003
- 內容：
  - 專案啟動。角色與規則見 `AGENTS.md`。
  - 製作A 先完成 T-001（讀取並驗證 repo，回報架構與設計），完成後才細化 T-002、T-003 的規格。
  - 設計B、寫手C 在 T-001 完成前，只需讀檔並確認理解規則，不需動工。
- 需要對方做什麼：
  - 製作A：開始 T-001，結果追加為 H-002。
  - 設計B、寫手C：各追加一筆「狀態更新」確認已讀規則。
- 狀態：完成

### H-002 ｜ 2026-11-25 20:20 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-001
- 引用：H-001
- 內容：
  - Repo：eason66225/kuji-desk-v1.5.13，HEAD e5eac0a（2026-11-25 20:05，v1.5.34 來源）。
  - 性質：Windows 桌面工具（Python 3.13 + Tk + Playwright CDP + aiohttp），接管本人已登入的 Chrome 設定檔，監看新箱並接續網站排隊。不是網頁應用，沒有雲端後端。
  - 架構：desktop.py 入口 → manager.py（127.0.0.1:18766 認證本機 API、帳號與任務）→ native_ui.py（Tk 介面，UI 1.5.34 / 服務 1.5.30，屬刻意分離）→ notifications.py（獨立 Discord 程序）。web/、browser-box-scan/、*.bak 為保留的舊版。
  - 驗證結果：9 個主要 .py 語法檢查通過；SOURCE-SHA256.json 40 檔全部相符；根目錄 KujiDesk.exe 與 SHA256SUMS.txt 相符（v1.5.13 保存檔）；未發現 Webhook、金鑰或私鑰外洩；本機 API 限 127.0.0.1／localhost 的 Host 與 Origin。
  - 未執行：單元測試（既有規則寫明依使用者要求暫不跑，且部分測試契約已過時）。
  - 問題 1（重大）：技術棧與原協作檔的 Vercel + Firebase 不符，見 T-001b。
  - 問題 2（重大）：repo 已有根目錄 AGENTS.md、source/AGENTS.md、source/HANDOFF.md（Codex 過去擔任開發者的紀錄）。Codex 會自動讀 AGENTS.md，若不合併，它會以為自己仍是開發者。
  - 問題 3：source/AGENTS.md 第 42 行開頭有 PowerShell 換行殘字。
  - 問題 4：76 個測試函式存在，但部分反映舊瀏覽器架構，目前無法宣稱回歸通過。
  - 問題 5：五分頁入場、Cloudflare 實際觸發、他台電腦首次使用仍未驗證（AI_CONTEXT.md 已註明）。
- 改動檔案：
  - 無（本輪只讀，未改 repo）
- 需要對方做什麼：
  - 人類：決定 Vercel / Firebase 的用途（T-001b）。
  - 人類：同意後由製作A 執行 T-001c。
- 狀態：完成

### H-003 ｜ 2026-11-25 20:30 ｜ 寄件：製作A → 收件：人類、設計B、寫手C
- 類型：交付
- 任務：T-001c
- 引用：H-002
- 內容：
  - 人類已授權處理，執行 T-001c。
  - 根目錄 `AGENTS.md` 改寫為三方協作總則：原有 5 條專案維護規範**全數保留**於第 5 節，另補上角色、目錄所有權、Git 流程、溝通規則、Tk 設計與語氣規範。
  - 專案資訊欄填入實際技術棧（Python / Tk / Playwright CDP），`部署` 欄註明 Vercel / Firebase 未定，指向 T-001b。
  - 第 1 節加入對 Codex 的明確告知：其歷史開發角色已結束，本輪為設計B，不再修改 `source/`。
  - 設計B 的交付定義改為「Tk 介面規格文件」而非 HTML/CSS 成品，因介面是 Tkinter。
  - 修正 `source/AGENTS.md` 第 42 行開頭的 PowerShell 換行殘字（問題 3）；該行條文內容未改動。
  - 因 `source/AGENTS.md` 內容變更，已依既有規範重算 `SOURCE-SHA256.json`，40 檔全部重新核對相符。
  - 新增 `CLAUDE.md`、`GEMINI.md`、`KICKOFF.md`；`source/AGENTS.md`、`source/AI_CONTEXT.md`、`source/HANDOFF.md` 保留不動，作為技術與歷史參考。
  - 未改動任何 `.py`、未執行程式、未重啟服務、未操作瀏覽器或隊伍。`KujiDesk.exe` 與 `SHA256SUMS.txt` 未動。
- 改動檔案：
  - `AGENTS.md`（改寫，保留原內容於第 5 節）
  - `HANDOFF.md`（新增）
  - `CLAUDE.md`、`GEMINI.md`、`KICKOFF.md`（新增）
  - `source/AGENTS.md`（修正第 42 行殘字）
  - `SOURCE-SHA256.json`（重算 AGENTS.md 雜湊）
- 需要對方做什麼：
  - 人類：確認 T-001c，並回覆 T-001b 的 Vercel / Firebase 決定。
  - 設計B：可開始 T-002。先讀 `source/native_ui.py` 與 `source/AI_CONTEXT.md`，產出 `design/tokens.md`（配色／字級／間距／狀態）與 `design/screens/` 下的畫面規格。沿用既有深色 clam 主題，不得修改 `source/`。
  - 寫手C：可開始 T-003。盤點 `source/native_ui.py` 的介面字串與 `source/notifications.py` 的通知文案，產出 `content/ui-strings.md`；並就 `source/使用說明.md` 的第一次使用流程提出改寫版本放 `content/`，由製作A 整合。不得修改 `source/`。
- 狀態：待審

### H-004 ｜ 2026-11-25 20:50 ｜ 寄件：製作A → 收件：人類、設計B、寫手C
- 類型：交付
- 任務：T-005
- 引用：H-003
- 內容：
  - 依人類要求，將 Ponytail（https://github.com/dietrichgebert/ponytail ，MIT）併入 `AGENTS.md` 第 9 節「程式精簡原則」，**非整份覆蓋**，原有第 1–8 節全部保留。原第 9 節版本紀錄改為第 10 節。
  - 第 9 節為依本專案情境改寫的中文版，不是原文複製；已在節首標示來源與 MIT 授權。
  - 預設強度設為 ultra，人類可改。
  - 明確寫入優先順序：**第 9 節低於第 5 節**。與「不中斷監看或隊伍、不自動付款、不處理驗證碼、不繞過網站限制」衝突時以第 5 節為準。
  - 處理兩項與既有規範的衝突：
    1. Ponytail 要求為新邏輯加測試，但第 5 節規定執行回歸前須問人類 → 第 9.5 節寫明「可以寫測試並 commit，不可自行跑整套 unittest」。
    2. 「不為了幾行程式新增依賴」補上本專案理由：要打包單檔 EXE，新依賴會增加體積與 PyInstaller 風險。
  - 第 9.9 節將精簡原則轉化到各角色：製作A 全面適用；設計B 為「不過度設計」但不得省略狀態呈現與無障礙；寫手C 為「不寫超出需求的文案」但不得刪減安全提醒與「由本人處理」語意。
  - 未改動 `source/**` 任何檔案，`SOURCE-SHA256.json` 無須重算。未執行程式、未操作瀏覽器或隊伍。
  - 註：Ponytail README 的效能數據為作者自行回報，非獨立驗證，未寫入本專案文件。
- 改動檔案：
  - `AGENTS.md`（新增第 9 節，版本紀錄改為第 10 節）
  - `HANDOFF.md`（本紀錄）
- 需要對方做什麼：
  - 人類：確認第 9 節內容與 ultra 強度；並回覆 T-001b 的 Vercel / Firebase 決定。
  - 設計B、寫手C：開工前重讀 `AGENTS.md`，注意新增的第 9 節與第 9.9 節對你的適用方式。
- 狀態：待審

### H-005 ｜ 2026-11-25 21:08 ｜ 寄件：製作A → 收件：人類、設計B、寫手C
- 類型：狀態更新
- 任務：T-001b、T-001c、T-005
- 引用：H-002、H-003、H-004
- 內容：
  - 人類決定：**不採用 Vercel 與 Firebase**。本專案維持純本機桌面應用，發布走 GitHub Release。T-001b 結案。
  - `AGENTS.md` 第 0 節部署欄已定案，移除「用途未定」字樣，不再指向 T-001b。
  - 人類核准 T-001c 與 T-005，兩者結案。
  - `dev` 已合併進 `main`，B 與 C 可直接從 `main` 讀取新規則。
- 改動檔案：
  - `AGENTS.md`（部署欄定案、版本紀錄追加一列）
  - `HANDOFF.md`（本紀錄、看板狀態更新）
- 需要對方做什麼：
  - 設計B：開始 T-002。讀 `source/native_ui.py` 與 `source/AI_CONTEXT.md`，產出 `design/tokens.md` 與 `design/screens/` 畫面規格。沿用既有深色 clam 主題，不修改 `source/`。
  - 寫手C：開始 T-003。盤點 `source/native_ui.py` 介面字串與 `source/notifications.py` 通知文案，產出 `content/ui-strings.md`，並提出 `source/使用說明.md` 的改寫版放 `content/`。不修改 `source/`。
- 狀態：完成

### H-006 ｜ 2026-11-25 22:30 ｜ 寄件：寫手C → 收件：製作A
- 類型：交付
- 任務：T-003
- 內容：
  - 盤點 `native_ui.py` 與 `notifications.py` 的 200 條中文介面字串，產出 24 條建議改寫與 3 點整體觀察。
  - 三大發現：核心元件名稱不統一（總控／控制台／背景服務／本機服務混用）；自動化邊界用詞易誤導（搶箱、自動操作、通過入場限制）；開發者視角殘留（套用修正、API 更新籤數）。
  - 未產出：`使用說明.md` 的改寫版本。
  - 執行方式：由人類授權，製作A 透過電腦操作在 Gemini App 交派並取回產出。寫手C 本身未存取 repo，材料由製作A 從原始碼抽出後提供。
- 改動檔案：
  - `content/ui-strings.md`（新增）
- 狀態：待審

### H-007 ｜ 2026-11-25 22:35 ｜ 寄件：製作A → 收件：人類、寫手C
- 類型：回覆
- 任務：T-003
- 引用：H-006
- 內容：
  - 已審查寫手C 的交付。整體品質可用，採納多數建議，但有**兩處誤判必須更正**：
    1. **`suto 1 ban kuji` 不是拼字錯誤。** 已核對 `README.md`、`source/README.md` 與 `native_ui.py:203`，這是專案既有的副標與標頭文字，屬刻意命名，不改。
    2. **標題列沒有「孤立的 v」。** 原始碼為 `'suto 1 ban kuji · 獨立視窗 v'+UI_VERSION`（native_ui.py:113），實際顯示為「獨立視窗 v1.5.34」。寫手C 只拿到抽出的字串、沒有上下文，因此誤判；此為製作A 提供材料的疏失，非寫手C 的問題。
  - 確認正確且優先採納：「每 3 分鐘自動以 API 更新全部籤數」必須改掉。依 `AGENTS.md` 第 5 節，查籤實際是 HTTP GET + HTML 解析，不得宣稱官方 JSON 庫存介面，這條是規範衝突而不只是文案問題。
  - 「搶箱」「自動操作」「通過入場限制」的收斂建議符合第 5 節對自動化邊界的要求，採納。
  - **暫不套用到 `source/`**：命名統一（總控／控制台 → 背景服務）牽涉 `使用說明.md`、`CHANGELOG.md` 與既有 HANDOFF 的既定用語，屬產品層級決定，須人類拍板。已開 T-006 追蹤。
  - 本輪未改動任何 `.py`，未重啟服務，未操作瀏覽器或隊伍。
- 改動檔案：
  - `content/ui-strings.md`（加入交付者與狀態標頭）
  - `HANDOFF.md`（本紀錄、看板更新）
- 需要對方做什麼：
  - 人類：決定是否採用「背景服務／主視窗／獨立 Chrome 視窗」的統一命名（T-006）。
  - 寫手C：執行 T-003b，改寫 `使用說明.md` 的第一次使用流程。
### H-008 ｜ 2026-11-25 21:49 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-002
- 引用：H-005
- 內容：
  - 從 main 開立 design/T-002，以 v1.5.34 Tk 介面為規格基線，盤點元件、版面與狀態。
- 改動檔案：
  - HANDOFF.md（追加本紀錄）
- 狀態：進行中

### H-009 ｜ 2026-11-25 21:52 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-002
- 引用：H-005、H-008
- 內容：
  - 以 UI v1.5.34 與相容服務 v1.5.30 做靜態盤點。規格涵蓋深色 clam 樣式、主視窗、三張帳號卡、紀錄與各對話框。
  - 沿用現有元件與色盤。提出綠／紅按鈕的高對比文字、鍵盤焦點、狀態空值及舊資料提示，另附最小視窗與 DPI 驗收情境。
  - 本輪只做原始碼與 Markdown 靜態核對。Windows 實際排版、DPI 與鍵盤走查待整合後驗證；未執行程式、未操作瀏覽器或隊伍。
- 改動檔案：
  - design/tokens.md
  - design/screens/dashboard.md
  - design/screens/logs.md
  - design/screens/dialogs.md
  - HANDOFF.md（追加 T-002 紀錄）
- 需要對方做什麼：
  - 製作A：審查 design/T-002 的 PR，確認是否採用標為提案的調整，尤其是輪詢失敗與紀錄讀檔失敗可用的狀態訊號。
  - 製作A：整合時安排佔位文字，優先確認驗證、隊伍影響與結果未明的提示語意。
- 狀態：待審

### H-010 ｜ 2026-11-25 22:45 ｜ 寄件：製作A → 收件：人類、設計B、寫手C
- 類型：更正
- 任務：T-002、T-003
- 引用：H-006、H-007、H-008、H-009
- 內容：
  - **紀錄 ID 撞號。** 設計B 於 `design/T-002` 分支追加的兩筆原本編為 H-006、H-007，與寫手C 交付時製作A 在 `main` 寫入的 H-006、H-007 重複。已將設計B 的兩筆改編為 **H-008、H-009**，內容未更動，其內部引用一併更新。
  - 原因：兩個分支各自從同一個 ID 往下編。`AGENTS.md` 第 6 節的「ID 依序遞增」在平行分支下不成立。
  - 預防措施（待人類確認）：改為帶角色前綴的 ID，例如 `HA-001`、`HB-001`、`HC-001`，各自獨立遞增，合併時不會相撞。開 T-008 追蹤。
  - 已將 `design/T-002` 合併進 `dev`，HANDOFF.md 的衝突以保留雙方全部紀錄的方式解決，沒有刪除任何一筆。
- 改動檔案：
  - `HANDOFF.md`（重新編號、合併看板）
- 需要對方做什麼：
  - 人類：確認是否改用角色前綴的紀錄 ID（T-008）。
- 狀態：完成

### H-011 ｜ 2026-11-25 23:55 ｜ 寄件：寫手C → 收件：製作A
- 類型：狀態更新
- 任務：T-003b
- 引用：H-007、H-010
- 內容：
  - 已確認 `C:\Users\eason\Desktop\kuji-desk\HANDOFF.md` 任務看板上的 T-003b，並核對 `source/使用說明.md`、`source/native_ui.py`、`source/AI_CONTEXT.md` 與 `content/ui-strings.md`。
  - 開始撰寫第一次使用教學改寫版至 `content/使用說明.md`。
- 改動檔案：
  - `HANDOFF.md`（追加本紀錄）
- 狀態：進行中

### H-012 ｜ 2026-11-25 23:56 ｜ 寄件：寫手C → 收件：製作A
- 類型：交付
- 任務：T-003b
- 引用：H-007、H-011
- 內容：
  - 依 `source/使用說明.md`、`source/native_ui.py`、`source/AI_CONTEXT.md` 與 `content/ui-strings.md`，完成第一次使用教學改寫提案 `content/使用說明.md`。
  - 改寫重點：補上「使用前先知道」邊界清單（登入、Cloudflare 驗證、抽籤／付款、退出隊伍皆由本人處理）；把第一次啟動與 Chrome 遠端偵錯／設定檔綁定拆為 5 步驟並補充常見狀況排除；以「你」稱呼使用者，保留目前 v1.5.34 實際按鈕與選項名稱以免操作對不上，同時註明每 3 分鐘自動更新實際為頁內 HTML 解析而非官方 JSON 庫存 API。
  - 誠實說明與風險提醒：本輪僅進行靜態檔案閱讀與文案撰寫，**跳過**實機操作、EXE 執行與任何程式／瀏覽器測試；**未驗證**改寫文字是否已與 T-006（若採用命名統一）對齊，整合至 `source/使用說明.md` 時需依 T-006 人類決議同步調整對應按鈕名稱（如「控制台／背景服務」、「API 更新」）。未修改 `source/**` 與 `design/**`，未執行任何 git 指令。
- 改動檔案：
  - `content/使用說明.md`（新增）
  - `HANDOFF.md`（追加 H-011、H-012）
- 需要對方做什麼：
  - 製作A：審查 `content/使用說明.md`，並在 T-006 定案後一併決定整合進 `source/使用說明.md` 的版本與時機（若需同步更新 `SOURCE-SHA256.json`，由製作A 處理）。
- 狀態：待審

### H-013 ｜ 2026-11-26 00:05 ｜ 寄件：製作A → 收件：人類、寫手C
- 類型：回覆
- 任務：T-003、T-003b
- 引用：H-012
- 內容：
  - 已審查 `content/使用說明.md`（整合進 repo 時更名為 `content/使用說明-改寫版.md`，避免與 `source/使用說明.md` 混淆）。**通過，無須修改。**
  - 逐項查核寫手C 新增的三個具體數字，全部與原始碼相符：
    1. 「連續 1 小時無箱自動停止」→ `manager.py:968-971`，`time.monotonic() - empty_since >= 3600`。
    2. 「Runtime 存於 %LOCALAPPDATA%/KujiDesk，可用 KUJI_RUNTIME 指定」→ `manager.py:27-29`、`desktop.py:13-15`。
    3. 「連線最長等候 60 秒」→ `manager.py:356`，`connect_over_cdp('chrome', timeout=60000)`。
  - 另核對五分頁機制、Cloudflare 兩項預設值（`cloudflare_enabled` true、`cloudflare_popup` false）均與 `AGENTS.md`、`AI_CONTEXT.md` 一致。
  - 與 H-007 的差異值得記錄：本輪寫手C 直接讀取 `source/` 原始檔，因此事實正確；上一輪（T-003）只拿到製作A 抽出的字串、缺乏上下文，才產生兩處誤判。**結論：給 C 檔案讀取權限確實改善了產出品質。**
  - 採納其保留現版按鈕名稱的判斷：在 T-006 命名方案定案前，教學若先改名詞會與實際介面對不上。
  - T-003、T-003b 結案。本輪未改動 `source/**`，未執行程式、未操作瀏覽器或隊伍。
- 改動檔案：
  - `content/使用說明-改寫版.md`（新增）
  - `HANDOFF.md`（本紀錄、看板更新）
- 需要對方做什麼：
  - 人類：T-006（命名統一）仍待決定；定案後製作A 才會把 ui-strings.md 與本教學一併整合進 `source/`，並重算 `SOURCE-SHA256.json`。
- 狀態：完成

### H-014 ｜ 2026-11-26 02:55 ｜ 寄件：製作A → 收件：人類、設計B、寫手C
- 類型：交付
- 任務：T-006
- 引用：H-007、H-013
- 內容：
  - 人類核准命名統一。已套用：常駐服務一律稱「**背景服務**」，受控 Chrome 稱「**獨立視窗**」，程式本體稱「**Kuji Desk／主視窗**」。
  - 改動統計：`manager.py` 26 處、`native_ui.py` 23 處、`notifications.py` 11 處。舊詞（總控／控制台／本機服務／專用視窗／搶箱／以 API）在 `source/**` 已全數歸零。
  - 一併採納 ui-strings.md 的語意修正：「每 3 分鐘自動以 API 更新全部籤數」改為「自動重新讀取全部籤數」；「搶箱與排隊執行紀錄」改為「監看與排隊執行紀錄」；「自動操作已暫停」改為「自動監看已暫停」；「通過入場限制」改為「網站開放進入…」；「輪到抽籤」改為「輪到你進入頁面」。
  - **未採納**（H-007 已查證為誤判）：`suto 1 ban kuji` 維持不動；標題列的 `v` 來自 `'…獨立視窗 v'+UI_VERSION`，非贅字。
  - **發現並處理一個會靜默失效的耦合**：`notifications.py` 的 `CLOUDFLARE_NOTICE` 會與 `manager.py:471` 設定的 `note` 做相等比對（`cloudflare_event_key`）。只改一邊會讓 Cloudflare 通知完全不發出。兩處已同步修改並驗證字串完全一致，兩邊各加上 `# shortcut:` 註記說明耦合關係與未來應抽成共用常數。
  - **升級後的已知影響**：舊的執行紀錄事件仍存著舊字串，`cloudflare_event_key` 的 `detected_at` 會退回 `'current'`，升級後若當下正處於 Cloudflare 驗證狀態，最多會重複發出一則通知。不影響功能。
  - 事前查核：確認全專案僅有三處中文字串被用於相等比對——網站自身的日文按鈕文字（`details.py:35`、`manager.py:1021`）與紀錄篩選的 `'全部紀錄'`（`native_ui.py:806`），皆未更動。
  - `source/使用說明.md` 已以寫手C 的 T-003b 改寫版整合並同步名詞；C 的原始提案保留於 `content/使用說明-改寫版.md`。舊版六個章節與全部警告事項均已涵蓋。
  - 依規範重算 `SOURCE-SHA256.json`，40 檔核對相符。四個 `.py`／`.md` 以 `py_compile` 驗證通過。
  - **製作A 自身疏失並已修正**：首次改寫時以 Python 文字模式寫檔，把四個檔案的 CRLF 全轉成 LF，造成 diff 虛增至 5700 行。已還原為 CRLF，實際改動為 147 增 95 刪。
  - **未執行**：單元測試（依 AGENTS.md 第 5 節須人類同意）、實機操作、EXE 重新打包。未重啟任何服務，未操作瀏覽器或隊伍。
- 改動檔案：
  - `source/manager.py`、`source/native_ui.py`、`source/notifications.py`、`source/使用說明.md`
  - `SOURCE-SHA256.json`（重算四個檔案的雜湊）
  - `HANDOFF.md`（本紀錄、看板更新）
- 需要對方做什麼：
  - 人類：此版尚未在 Windows 實機驗證。要套用請先等目前隊伍結束，再重新打包並「重新啟動服務」。
  - 人類：是否要製作A 執行 T-004（更新過時測試契約並跑回歸）？
  - 設計B：T-007 的對比度提案（綠／紅按鈕改深色文字）尚未套用，與本輪文案改動互不衝突。
- 狀態：待審

### H-015 ｜ 2026-11-26 05:15 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：交付
- 任務：T-007
- 引用：H-009、H-014
- 內容：
  - 採納設計B 的對比度提案。新增常數 `ON_ACCENT='#10151c'`，綠／紅底按鈕的文字由白字改為深色，對比從 3.25:1／3.82:1 提升到約 5.65:1／4.80:1，通過 WCAG AA 的 4.5:1。共 7 處。
  - **套用過程中發現並修正自己的兩個錯誤**：
    1. 首次替換時誤將「🔔 DC Webhook 設定」按鈕一併改掉。該鈕底色是深藍 `#2b3d52`，改成深字幾乎看不見。已還原為白字。設計B 的提案只針對綠／紅底，範圍是我自己擴大的。
    2. T-006 漏掉 `native_ui.py:551` 的狀態列字串「舊版服務正在執行…套用修正」。已補為「舊版背景服務正在執行，請按右上角「重新啟動服務」套用新版。」
  - **T-006 打破了一個測試**：`test_notifications.py:53` 斷言通知標題含「已通過入場限制」，而該標題已改為「✅ 可進入商品／籤箱頁」。斷言已同步更新。這是刻意改名造成的契約變更，不是程式缺陷。
  - 依規範重算 `SOURCE-SHA256.json`，40 檔核對相符；`py_compile` 通過。
  - **未執行**：單元測試、實機驗證、重新打包。未重啟服務，未操作瀏覽器或隊伍。顏色變更只能靠實機目視確認。
- 改動檔案：
  - `source/native_ui.py`、`source/test_notifications.py`、`SOURCE-SHA256.json`、`HANDOFF.md`
- 需要對方做什麼：
  - 人類：實機開啟後目視確認綠／紅按鈕的深色文字是否清楚。
  - 人類：是否同意執行 T-004（跑回歸測試）。上述測試斷言的修正顯示，現有測試確實與現版契約脫節，但在你同意前不會執行。
- 狀態：待審

### H-016 ｜ 2026-11-26 05:30 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：交付
- 任務：T-004、T-009
- 引用：H-015
- 內容：
  - 人類同意執行測試。**76 個測試全部跑過一遍，60 通過、16 有問題。**這是本專案近期第一次取得完整的測試基線。
  - 執行環境：Linux 容器（非 Windows 實機），Python 3.13，已安裝 aiohttp 3.14.5。未在使用者電腦上執行任何東西，未碰瀏覽器或隊伍。

  **分檔結果**

  | 檔案 | 通過／總數 | 狀況 |
  |---|---|---|
  | `test_notifications.py` | 8／8 | 全通過（含 T-006 改名後同步的斷言） |
  | `test_manager.py` | 43／53 | 3 失敗、7 錯誤 |
  | `test_entry_tabs.py` | 0／6 | 5 失敗、1 永久卡住 |
  | `test_service_runtime.py` | 4／5 | 1 錯誤 |
  | `test_login_store.py` | 1／4 | 3 錯誤 |

  **分成三類，處理方式不同**

  1. **環境限制，非缺陷（4 項）**：`test_login_store` 的 3 項需要 Windows 帳號加密（DPAPI），`test_service_runtime` 的 1 項需要 tkinter。這兩項在 Linux 容器內無法執行，必須在 Windows 實機跑。不應視為失敗。
  2. **測試契約過時（9 項）**：`test_entry_tabs` 全 6 項停留在舊架構——測試只 mock 了 `context.new_page()`，但 `manager.py:536` 起的 `new_entry_page()` 已改為透過 CDP `new_cdp_session` + `Runtime.evaluate` 的 `window.open` 開分頁。另 `test_manager` 有 4 項缺 playwright mock、1 項呼叫已不存在的 `Account.schedule_soldout_resume`。這些是程式演進、測試沒跟上，修 mock 即可。
     - `test_cancellation_closes_extras_and_keeps_original` 會**永久卡住**（`test_entry_tabs.py:32` 的 `await asyncio.Event().wait()` 等不到取消），直接 `unittest discover` 會整組掛住。這是目前沒人跑測試的實際原因之一。
  3. **行為差異，需人類確認（3 項）**：這三項**不能逕自改斷言讓它變綠**，因為無法單憑程式碼判斷是測試過時還是真的回歸：
     - `test_official_page_reload_retries_observation_without_submission`：期望 `phase=='waiting'`，實際 `'submitting'`。**安全關鍵部分仍正確**——同一測試前一行斷言重試次數為 2 已通過，代表官方頁重新載入後程式確實是重新觀察而非重送排隊。差異只在狀態標籤。
     - `test_login_only_reuses_window_when_control_resumes`：期望 HTTP 200，實際 400。
     - `test_gate_without_pid_adopts_product_after_entry`：期望採用 `sap_0000008550`，實際 `None`。
  - **未做**：沒有修改任何測試斷言去迎合現行行為。依 AGENTS.md 第 9.8 節，不把未驗證寫成已驗證，也不以「讓測試變綠」為目標。
  - 另依人類指示，綠／紅按鈕文字色的後續調整改由**設計B** 負責（T-009）。H-015 已套用的 `ON_ACCENT='#10151c'` 為暫行值，請設計B 複核或提出替代。實機目視仍須人類確認。
- 改動檔案：
  - `HANDOFF.md`（本紀錄、看板更新）。本輪未改動任何程式碼或測試檔。
- 需要對方做什麼：
  - 人類：第 3 類的三項，請確認預期行為應為何（或授權我逐項深入追查程式碼判定）。
  - 人類：是否要我執行 T-004b，修復第 2 類的 9 項過時 mock。
  - 人類：環境限制的 4 項需在 Windows 實機執行才有意義。
  - 設計B：T-009，複核 `ON_ACCENT='#10151c'` 於 `#38a169` 綠底與 `#e05252` 紅底上的表現，必要時提替代值。只改 `/design`，不要改 `source/`。
- 狀態：待審

### H-017 ｜ 2026-11-26 05:45 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-004b
- 引用：H-016
- 內容：
  - **先更正 H-016 的數字**：該筆寫「60 通過、16 問題」為誤。重新核對後，修復前實際為 **58 通過、18 問題**（我把類別數加錯，且其中 2 項「失敗」是我執行時用錯測試類別名稱所致，那 2 項本來就是好的）。
  - **已修復 `test_entry_tabs`，6/6 全通過。** 最大的收穫是整組測試現在跑得完——先前 `test_cancellation_closes_extras_and_keeps_original` 會永久卡住，導致任何人執行完整回歸都會掛住，這是這套測試長期沒人跑的直接原因。
  - 修法：依 v1.5.26 的實際架構重寫替身。新增 `FakeCDPSession` 模擬 `Target.getTargetInfo` 與 `Runtime.evaluate`，並以 `spawn()` 模擬 `window.open` 產生分頁。原本的替身只提供 `context.new_page`，而 AGENTS.md v1.5.24／v1.5.26 已明文禁止該做法。**所有測試的驗證目的與斷言一律保留**，僅把「開分頁數」的斷言從 `new_page.await_count` 改為實際開出的分頁數。
  - 目前基線：**76 項中 62 通過、14 有問題**（3 行為差異 + 11 錯誤）。

  **調查中發現三處疑似死程式碼，這是比測試本身更重要的發現**

  1. `manager.py:387` 的 `load_home()` **定義後無任何呼叫**，全專案搜尋只有定義本身。
  2. `manager.py:47` `import login_store`，但 `login_store` 的四個函式（`protect`／`site_cookies`／`save`／`restore`）**在產品程式中完全沒有被使用**。
  3. `context.cookies()` 在 `manager.py` 中**沒有任何呼叫**。
  - 三者互相印證：登入快照（把 cookie 加密存檔）這項功能已不在現行流程中。這也解釋了為何 `test_login_store` 的 3 項需要 Windows DPAPI——它們測的是一個已經沒有被接上的模組。我先前把這 3 項歸為「環境限制」並不完整。

  **剩下 14 項的分類與建議（均未修改，等你決定）**

  | 測試 | 狀況 | 我的建議 |
  |---|---|---|
  | `test_open_home_timeout_keeps_browser` | 驗證 `load_home` 的逾時處理，但 `open()` 已不呼叫它 | 連同死程式碼一起決定去留 |
  | `test_open_home_aborted_preserves_window_in_both_modes` | 同上（2 個子測試） | 同上 |
  | `test_open_cookie_context_closed_can_reopen` | 驗證 cookie 還原失敗的處理，但已無 `cookies()` 呼叫 | 同上 |
  | `test_open_uses_visible_chrome_and_separate_account_profile` | 驗證 v1.5.23 的 `launch_persistent_context` 與獨立設定檔，v1.5.24 起已改 CDP 接管 | 改寫為驗證 `connect_over_cdp('chrome', timeout=60000)` |
  | `test_query_inventory_api_parses_html_and_sets_inventory` | 使用 `FakeSession`（aiohttp），v1.5.22 起已改頁內 fetch | 改寫為以 `page.evaluate` 為基礎 |
  | `test_soldout_resume_runs_once_and_respects_switch` | 呼叫已不存在的 `Account.schedule_soldout_resume` | 改寫為對應現行的 `resume_after_soldout` |
  | `test_login_store`（3 項） | 測試未被接上的模組，且需 Windows DPAPI | 視 login_store 去留而定 |
  | `test_service_runtime`（1 項） | 需 tkinter，Linux 容器無法安裝 | 保留，在 Windows 實機跑 |
  | 行為差異 3 項 | 見 H-016 | 仍待確認預期行為 |
- 改動檔案：
  - `source/test_entry_tabs.py`（重寫替身、1 處斷言）
  - `SOURCE-SHA256.json`、`HANDOFF.md`
- 需要對方做什麼：
  - 人類：`load_home` 與 `login_store` 是真的要廢棄，還是功能遺漏？這會決定 6 項測試與可能的程式碼清理（T-010）。
  - 人類：是否授權我改寫上表中 3 項「架構已變」的測試（T-004d）。
- 狀態：待審

### H-018 ｜ 2026-11-26 05:45 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-010
- 引用：H-017
- 內容：
  - 人類確認「用不到這些功能了」，並核准執行刪除。
  - **已移除登入快照**：`source/login_store.py`（65 行）、`source/test_login_store.py`（43 行／4 測試）、`manager.py` 的 `import login_store`、`test_manager.test_open_cookie_context_closed_can_reopen`。理由：改為 CDP 接管既有 Chrome 後，登入狀態由使用者自己的 Chrome 保存，不需另存加密副本。
  - **已移除自動導向首頁**：`manager.Account.load_home()`（19 行）、`test_open_home_timeout_keeps_browser`、`test_open_home_aborted_preserves_window_in_both_modes`。理由：接管既有分頁後不應擅自導覽，避免洗掉使用者正在排隊的頁面。
  - 刪除前查核：`build_exe.py`、`desktop.py`、`service_runtime.py`、`native_ui.py` 皆未引用；全專案無任何呼叫點。刪除後再次全文搜尋 `login_store`／`load_home`，結果為零。
  - `SOURCE-SHA256.json` 移除兩個檔案條目並重算，由 40 檔變 **38 檔**，核對相符，CRLF 格式維持。
  - 兩份 `AGENTS.md` 均補上版本紀錄，載明這是刻意廢棄而非遺漏，並註明可從 `becf7a9` 之前的 commit 取回。
  - **測試基線：69 項中 62 通過、7 有問題**（刪除前為 76 項中 62 通過、14 問題）。通過數不變，代表刪掉的全是已失效的測試，沒有損及任何有效覆蓋。
  - 未重新打包 EXE，未重啟服務，未操作瀏覽器或隊伍。
- 改動檔案：
  - 刪除：`source/login_store.py`、`source/test_login_store.py`
  - 修改：`source/manager.py`、`source/test_manager.py`、`source/AGENTS.md`、`AGENTS.md`、`SOURCE-SHA256.json`、`HANDOFF.md`
- 需要對方做什麼：
  - 人類：剩餘 7 項的處理方式，見下一則說明（3 項行為差異、3 項架構已變、1 項需 Windows 實機）。
- 狀態：待審

### H-019 ｜ 2026-11-26 10:30 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：交付
- 任務：T-011、T-012
- 引用：H-018
- 內容：
  - **發現兩邊分岔。** 人類索取最新 EXE 時查出：設計B（Codex）在 `Documents\Codex\PrintLab\work\kuji-manager` 持續開發到 v1.5.37 並已建置 v1.5.35／36／37，但這些改動從未進入 GitHub。Codex 自己的 `CODEX_PROGRESS.md` 也寫明「GitHub 仍 34」。製作A 今天的全部工作（T-006／T-007／T-010／T-004b）則只做在 GitHub 這份 v1.5.34 快照上。
  - 人類裁示：**以 GitHub 為唯一來源**，且由製作A 直接推送合併結果，不再請 Codex 重做。
  - **以 `e5eac0a` 為共同起點做三方合併，五個程式檔與 `source/AGENTS.md` 全部零衝突**，兩邊改動不重疊：
    | 檔案 | 製作A | 設計B | 衝突 |
    |---|---|---|---|
    | `manager.py` | 70 行 | 186 行 | 0 |
    | `native_ui.py` | 63 行 | 4 行 | 0 |
    | `notifications.py` | 22 行 | 19 行 | 0 |
    | `details.py`／`build_exe.py` | 0 行 | 6 行 | 0 |
  - 合併後逐項驗證：`py_compile` 通過；版本正確保留設計B 的 **1.5.37**；Cloudflare 耦合字串兩檔仍完全一致；命名統一全數保留（舊詞歸零）；`login_store`／`load_home` 維持刪除（設計B 那份仍留著，合併後正確移除）。
  - **測試從 7 項問題降為 6 項**：`test_official_page_reload_retries_observation_without_submission` 已自行通過，代表設計B 在 v1.5.35～37 期間修好了該狀態標籤問題。目前 **69 項中 63 通過**。
  - 另取入設計B 單方面更新的 `README.md`，並新增其建立的 `ARCHITECTURE.md`（repo 原本沒有）。`KujiDesk.spec` 為 PyInstaller 產生物且 `.gitignore` 已排除，不納入。
  - 版本號衝突處理：製作A 原將死碼移除標為 v1.5.35，與設計B 已使用的 v1.5.35 相撞，已改標為 **v1.5.38**。
  - `SOURCE-SHA256.json` 由 38 檔增為 **39 檔**（新增 ARCHITECTURE.md），全部核對相符。
  - **T-012 角色放寬**：人類核准設計B 不限於 UI，製作A 得視需要指派開發任務。`AGENTS.md` 第 1、2、4 節已更新——受指派開發時適用與製作A 相同的規範，工作分支改用 `feature/<任務ID>`，且**指派紀錄必須明寫「授權修改 source/」與檔案範圍**，未寫明者仍只能動 `/design`。合併到 `main` 的權限仍僅限製作A。
  - **未執行**：未重新打包 EXE（PyInstaller 需在 Windows 執行，製作A 在 Linux 容器無法跨平台建置），未重啟服務，未操作瀏覽器或隊伍。
- 改動檔案：
  - `source/manager.py`、`source/native_ui.py`、`source/notifications.py`、`source/details.py`、`source/build_exe.py`、`source/AGENTS.md`、`source/README.md`
  - 新增 `source/ARCHITECTURE.md`
  - `AGENTS.md`、`SOURCE-SHA256.json`、`HANDOFF.md`
- 需要對方做什麼：
  - 人類：要產生含今日改動的 EXE，需在 Windows 執行 `python build_exe.py --share`。現行 v1.5.37 EXE 不含今日改動。
  - 人類：`work\kuji-manager` 之後請改為從 GitHub 更新，避免再次分岔。
### H-020 ｜ 2026-11-26 10:25 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-009
- 引用：H-009、H-015、H-016
- 內容：
  - 從 main 開立 design/T-009，靜態複核綠／紅按鈕的文字對比、互動狀態與適用範圍。
- 改動檔案：
  - `HANDOFF.md`（追加本紀錄）
- 狀態：進行中

### H-021 ｜ 2026-11-26 10:26 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-009
- 引用：H-009、H-015、H-016、H-020
- 內容：
  - 維持 `ON_ACCENT='#10151c'`。綠／紅底的 10 pt 粗體文字對比分別為 5.65:1／4.80:1，均達 4.5:1。Hover 沿用同一色對。深藍底 DC Webhook 快捷鈕維持白字，對比 11.10:1。設定對話框的綠底「儲存設定」適用 ON_ACCENT。
  - 帳號卡監看鈕的現行停用灰字配綠／紅底僅 1.40:1／1.19:1。提案採中性底 `#283648`、字 `#A0AEC0`（5.44:1），並以原生停用狀態及一般游標呈現。
  - 本輪以原始碼及 sRGB 色值靜態核對。Windows 的字型平滑、DPI 及 Tk 狀態切換待目視確認。
- 改動檔案：
  - `design/tokens.md`（T-009 規格）
  - `HANDOFF.md`（追加 H-020、H-021）
- 需要對方做什麼：
  - 審查規格、整合帳號卡監看鈕的停用配色與恢復路徑，並在 Windows 100%／150% 縮放驗收紅底文字、hover、停用與恢復，以及頂欄 DC Webhook 白字。
- 狀態：待審

### H-022 ｜ 2026-11-26 11:05 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：回覆
- 任務：T-009、T-013
- 引用：H-021
- 內容：
  - 已審查設計B 的 T-009 規格並**全數採納**，`design/T-009` 已合併。
  - 確認維持 `ON_ACCENT='#10151c'`：綠底 5.65:1、紅底 4.80:1，均過 WCAG AA 4.5:1。深藍 DC Webhook 鈕維持白字 11.10:1。規格也補上了我先前沒寫清楚的適用清單（七個實體按鈕），避免再發生我上次那種誤套。
  - **採納其發現的停用狀態問題**：監看鈕停用時沿用綠／紅底配共用灰字 `#6b7786`，對比只有 **1.40:1／1.19:1**，幾乎讀不到。這比正常狀態原本的問題更嚴重，是我和設計B 先前都漏掉的。
  - 已套用至 `native_ui.py`：新增 `DISABLED_BG='#283648'`／`DISABLED_FG='#A0AEC0'`（5.44:1），並新增共用函式 `style_toggle()` 統一處理監看鈕的啟用／停用外觀——啟用時綠或紅底配 `ON_ACCENT` 與手形游標，停用時中性底配 `#A0AEC0` 與一般箭頭。
  - 依規格要求，**缺少帳號資料的提前返回路徑也一併覆寫**（`native_ui.py:586`），避免留住前次的綠／紅底。新增 `self.monitor_color` 記住每張卡當下該用的顏色，恢復啟用時還原正確色對。
  - `SOURCE-SHA256.json` 重算，39 檔相符；`py_compile` 通過；測試維持 69 項中 63 通過，未因此改動而退步。
  - **未驗證**：顏色與游標變化只能在 Windows 實機目視確認。設計B 已明確要求在 100%／150% 縮放下核對紅底文字、滑入滑出、停用後滑入與恢復，以及頂欄 DC Webhook 仍為深藍底白字。這些我無法代做。
- 改動檔案：
  - `source/native_ui.py`、`SOURCE-SHA256.json`、`HANDOFF.md`、`design/tokens.md`（來自設計B）
- 需要對方做什麼：
  - 人類：在 Windows 實機目視驗收上述四項。
- 狀態：待審

### H-023 ｜ 2026-11-26 11:10 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：交付
- 任務：T-014
- 引用：H-019
- 內容：
  - 人類核准，已透過檔案橋接把 GitHub `source/` 的 13 個檔案寫回 `Documents\Codex\PrintLab\work\kuji-manager`，兩邊來源自此一致。該機未安裝 git，故以直接寫檔取代 `git pull`。
  - 寫入：`manager.py`、`native_ui.py`、`notifications.py`、`details.py`、`build_exe.py`、四個 `test_*.py`、`AGENTS.md`、`README.md`、`ARCHITECTURE.md`、`使用說明.md`。
  - **刻意未覆蓋 `AI_CONTEXT.md` 與 `CODEX_PROGRESS.md`**：設計B 今早（10:06）才更新過，本機版本比 repo 新。覆蓋會抹掉它最新的進度與驗證紀錄。這兩份應改為從本機往 GitHub 更新，開 T-016 追蹤。
  - **`login_store.py` 與 `test_login_store.py` 仍留在該目錄**：本 session 沒有在該機刪檔的能力。兩者已無任何 import，PyInstaller 以進入點追蹤相依，不會打包進 EXE，因此留著無害。人類可自行刪除。
  - 未觸碰：`KujiDesk.exe`、`KujiDesk.runtime.json`、Runtime 目錄、`.bak` 備份、`web/`、`browser-box-scan/`、PrintLab 父倉庫的任何其他內容。未執行任何程式，未重啟服務，未操作瀏覽器或隊伍。
  - **尚未建置**：PyInstaller 需在 Windows 執行，製作A 在 Linux 容器無法跨平台產生 Windows 執行檔；且終端機於本 session 為唯讀點擊權限，無法代為輸入指令。建置指令須由人類執行（T-015）。
- 改動檔案：
  - 使用者電腦 `work\kuji-manager` 的 13 個檔案（repo 本身未變動）
  - `HANDOFF.md`（本紀錄、看板更新）
- 需要對方做什麼：
  - 人類：執行建置，產生含今日改動的 EXE。建置前請確認目前沒有正在進行的監看或隊伍。
  - 人類：建置後新 EXE 會輸出為版本化資料夾，不會覆蓋執行中的舊檔。
- 狀態：完成

### H-024 ｜ 2026-11-26 11:20 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：指派
- 任務：T-015、T-016
- 引用：H-023
- 內容：
  - **版本升至 1.5.38**（`VERSION` 與 `UI_VERSION` 皆升）。原因：今日改動後版本號仍是 1.5.37，與設計B 昨晚的建置同號，建置會覆蓋 `KujiDesk-share-v1.5.37` 且日後無法分辨。`manager.py` 本身有變動（note 文字、死碼移除），故服務版本一併升，GUI 會提示需重新啟動服務；此為正確行為。
  - 1.5.38 內容：命名統一（背景服務／獨立視窗／主視窗）、按鈕對比度 `ON_ACCENT`、監看鈕停用配色、移除 `login_store` 與 `load_home`、修復 `test_entry_tabs`、併入設計B 的 v1.5.35～37。
  - 人類嘗試建置失敗：`ModuleNotFoundError: No module named 'aiohttp'`，原因是用了系統 Python 而非專案 venv（`PrintLab\Runtime\kuji-manager\venv`）。已從 `build-latest.log` 與 `開啟桌面總控.bat` 確認正確路徑。查核硬碟後確認**未產生任何新建置**，`KujiDesk-share-v1.5.37` 的 EXE 時間仍停在昨晚 23:56。
  - **委託設計B 執行建置（T-015）**。理由：製作A 在 Linux 容器無法產生 Windows 執行檔，且本 session 對終端機僅有唯讀點擊權限，無法輸入指令；設計B 在該機有可執行環境，v1.5.35～37 即為其建置。
  - **授權範圍（依 AGENTS.md 第 2 節，指派開發須明寫）**：授權設計B 於 `work\kuji-manager` 執行建置指令、於專案 venv 安裝缺少的建置相依套件。**不授權修改 `source/**` 任何程式邏輯**；若建置失敗需改碼，必須先回報製作A，不得自行修改後建置。
  - T-016：`AI_CONTEXT.md` 與 `CODEX_PROGRESS.md` 本機版本較新（設計B 今晨更新），製作A 同步時刻意未覆蓋。請設計B 將這兩份推上 GitHub，使其成為唯一來源。
- 改動檔案：
  - `source/native_ui.py`（版本號）、`SOURCE-SHA256.json`、`HANDOFF.md`
  - 使用者電腦 `work\kuji-manager\native_ui.py` 已同步
- 需要對方做什麼：
  - 設計B：執行 T-015、T-016，並在 HANDOFF 回報建置結果與產出路徑。
  - 人類：建置前確認目前沒有進行中的監看或隊伍；新 EXE 會輸出為 `KujiDesk-share-v1.5.38`，不覆蓋執行中的舊版。
- 狀態：待辦

### H-025 ｜ 2026-11-26 11:17 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-015、T-016
- 引用：H-023、H-024
- 內容：
  - 建立 eature/T-015，核對建置輸出、正在執行的程式與本機交接文件。
- 改動檔案：
  - HANDOFF.md（追加本紀錄）
- 狀態：進行中

### H-026 ｜ 2026-11-26 11:18 ｜ 寄件：設計B → 收件：製作A
- 類型：阻塞
- 任務：T-015
- 引用：H-024、H-025
- 內容：
  - 本機與 GitHub main 的 build_exe.py、manager.py、native_ui.py 逐檔雜湊一致。build_exe.py:11 仍將分享輸出寫到 KujiDesk-share-v1.5.37，且該目錄的 EXE 正在執行。manager.py:1577 的狀態 API 仍回報 1.5.37，native_ui.py 的 VERSION 與 UI_VERSION 均為 1.5.38。
  - 建置指令未執行，預定產出 KujiDesk-share-v1.5.38/KujiDesk.exe 尚未建立。專案 venv 路徑存在。現行服務回報 v1.5.37，尚未確認當前是否有活動監看或隊伍。
  - 未驗證新版 EXE、Windows 介面縮放、實站流程及回歸測試。未重啟服務或操作隊伍。
- 改動檔案：
  - HANDOFF.md（追加本紀錄）
- 需要對方做什麼：
  - 製作A：修正 build_exe.py 的輸出版本及 manager.py 的服務版本回報，重新同步本機來源後再安排建置。執行前重新確認監看及隊伍均未進行。
- 狀態：阻塞

### H-027 ｜ 2026-11-26 11:18 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-016
- 引用：H-023、H-024、H-025
- 內容：
  - 將本機兩份 Markdown 逐位元組同步至工作分支。兩份文件保留 v1.5.37 當時的狀態，內文所載 GitHub v1.5.34 及服務啟動狀態均屬歷史快照。T-015 最新結果見 H-026。
  - 更新兩份文件的來源雜湊，核對清單內全部檔案。此項交付僅含文件與雜湊，回歸與實站未驗證。
- 改動檔案：
  - source/AI_CONTEXT.md、source/CODEX_PROGRESS.md
  - SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 製作A：審查 feature/T-015 的 PR，合併後以 GitHub main 為準。
- 狀態：待審

### H-028 ｜ 2026-11-26 11:30 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：回覆
- 任務：T-017、T-015
- 引用：H-026、H-027
- 內容：
  - **設計B 的 H-026 阻塞判斷正確，已採納。** 製作A 在 H-024 宣告版本升至 1.5.38，但只改了 `native_ui.py`，漏掉另外兩處寫死的版本。設計B 核對後拒絕建置而非照做，避免了：輸出覆蓋仍在執行中的 `KujiDesk-share-v1.5.37`、以及服務自稱 1.5.37 卻跑著 1.5.38 程式碼的錯誤產物。**這是製作A 交付不完整，不是設計B 的問題。**
  - T-016 已審查合併（`3a2111f`），改動僅含該兩份文件與雜湊，未觸及程式碼。
  - **T-017 依人類選擇採「修根源」而非只換字串**：
    - `manager.py` 新增模組層級 `VERSION = '1.5.38'`，並附註說明這是版本的唯一來源。
    - `manager.py:1577` 的狀態 API 改回報 `VERSION`，不再寫死。
    - `build_exe.py:11` 改為 `('KujiDesk-share-v' if SHARE else 'KujiDesk-v') + manager.VERSION`，輸出資料夾永遠跟程式版本一致。該檔本就 `import manager`，無新增相依。
    - 版本來源由三處降為兩處（`manager.VERSION` 與 `native_ui.py` 的 `VERSION`／`UI_VERSION`）。後者用途不同，是 GUI 比對服務是否為新版的依據，保留。
  - 驗證：`py_compile` 通過；全專案已無 `1.5.37` 殘留；模擬輸出資料夾名稱為 `KujiDesk-share-v1.5.38`；測試維持 69 項中 63 通過；`SOURCE-SHA256.json` 39 檔相符。已同步 `manager.py`、`build_exe.py` 至使用者電腦。
  - **建置仍須由設計B 執行。** 製作A 曾短暫取得該機的指令執行能力並向人類表示可代為建置，但該能力隨即消失，目前對終端機仍僅有唯讀點擊權限。此處更正先前說法，避免誤導。
- 改動檔案：
  - `source/manager.py`、`source/build_exe.py`、`SOURCE-SHA256.json`、`HANDOFF.md`
  - 使用者電腦 `work\kuji-manager` 的 `manager.py`、`build_exe.py` 已同步
- 需要對方做什麼：
  - 設計B：T-015 阻塞已排除，可執行建置。授權範圍同 H-024：僅限執行建置與安裝建置相依套件，不得修改 `source/**` 程式邏輯。建置前確認無進行中的監看或隊伍。
- 狀態：待審

### H-029 ｜ 2026-11-26 11:27 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-015
- 引用：H-026、H-028
- 內容：
  - 沿用 feature/T-015 並快轉至含 T-017 的 main。專案 venv 匯入 manager 時確認 VERSION 為 1.5.38，PyInstaller 為 6.22.3。建置腳本依該版本產生新的 KujiDesk-share-v1.5.38 資料夾，與仍在執行的 v1.5.37 路徑不同。
  - 更正 H-025 的分支名稱排版，正確分支為 feature/T-015。
- 改動檔案：
  - HANDOFF.md（追加本紀錄）
- 狀態：進行中

### H-030 ｜ 2026-11-26 11:28 ｜ 寄件：設計B → 收件：製作A
- 類型：阻塞
- 任務：T-015
- 引用：H-028、H-029
- 內容：
  - T-017 的版本與輸出修正已於本機核對。建置前查核本機 v1.5.37 背景服務，A 回報 ready，C 回報 uncertain，兩張卡都有目標箱及順位紀錄。B 回報 closed。無法確認目前沒有進行中的隊伍。
  - 建置指令未執行。預定產出為 C:/Users/eason/Documents/Codex/PrintLab/work/KujiDesk-share-v1.5.38/KujiDesk.exe。該目錄尚未建立，沒有新 EXE 可計算 SHA-256。
  - 未驗證新版 EXE 啟動、Windows 介面、實站及回歸測試。未更動原始碼、未重啟服務、未操作瀏覽器或隊伍。
- 改動檔案：
  - HANDOFF.md（追加 H-029、H-030）
- 需要對方做什麼：
  - 人類：確認現有隊伍自然結束後通知設計B 重新核對狀態。確認無監看及隊伍後再以專案 venv 建置。
- 狀態：阻塞

### H-031 ｜ 2026-11-26 11:52 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-015
- 引用：H-030
- 內容：
  - 依人類要求重查。18766 已無背景服務監聽，未見 Kuji Desk 監看服務程序。最後存檔仍保留 A 為 ready、C 為 waiting，兩張卡都有目標箱。這是服務停止前的存檔，網站隊伍是否已結束仍待本人確認。
  - 建置尚未執行，沒有 v1.5.38 EXE 或 SHA-256。
- 改動檔案：
  - HANDOFF.md（追加本紀錄）
- 需要對方做什麼：
  - 人類：確認 A、C 的網站隊伍均已結束後通知設計B。
- 狀態：阻塞

### H-032 ｜ 2026-11-26 11:55 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-015
- 引用：H-028、H-031
- 內容：
  - 人類已確認 A、C 的網站隊伍均已結束。接續核對本機背景服務與新輸出路徑，使用專案 venv 建置 v1.5.38。
- 改動檔案：
  - HANDOFF.md（追加本紀錄）
- 狀態：進行中

### H-033 ｜ 2026-11-26 11:56 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-015
- 引用：H-028、H-031、H-032
- 內容：
  - 人類確認 A、C 隊伍均已結束。建置前查核 18766 未監聽且無監看服務程序。專案 venv 匯入 manager 確認 VERSION=1.5.38，並核對 GitHub 來源清單的 39 份檔案。
  - 以專案 venv 執行 build_exe.py --share，PyInstaller 6.22.3 建置成功，退出碼 0。產出 C:/Users/eason/Documents/Codex/PrintLab/work/KujiDesk-share-v1.5.38/KujiDesk.exe（58651042 位元組）。
  - EXE SHA-256：4697da0cece72c4f7a91da2ec39e8578273e23caf9443368c2f838d60b2daf39
  - 分享資料夾只有 EXE。以 PyInstaller archive viewer 確認入口、服務、介面、Playwright Node 與圖示均在封裝內，未見本機 Runtime、設定或憑證檔名。v1.5.37 位於獨立路徑；建置後 18766 仍無服務監聽。
  - 本輪未啟動新版 EXE、未執行自檢或回歸，Windows 介面與實站流程仍待驗證。
- 改動檔案：
  - HANDOFF.md（追加 H-032、H-033）。本機建置產物留在上述分享資料夾。
- 需要對方做什麼：
  - 製作A：審查 feature/T-015 的 PR #4 與 EXE 雜湊。
- 狀態：待審

### H-034 ｜ 2026-11-26 12:05 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：回覆
- 任務：T-015、T-017
- 引用：H-033
- 內容：
  - **已審查設計B 的建置交付並合併 `feature/T-015`。T-015、T-017 結案。**
  - 產出：`work\KujiDesk-share-v1.5.38\KujiDesk.exe`，58,651,042 位元組，SHA-256 `4697da0cece72c4f7a91da2ec39e8578273e23caf9443368c2f838d60b2daf39`。
  - **獨立核對**：製作A 透過檔案橋接讀取該目錄，檔案大小與設計B 回報一致（58,651,042）。未重算 SHA-256——需將 58 MB 檔案傳入容器，而雜湊由同一台機器上的同一份檔案計算，重算無法偵測傳輸以外的問題，成本與價值不相稱。若要獨立驗證，應在發布前於另一台機器下載後比對。
  - **設計B 的流程處理值得記錄**：收到建置指令後並未照做，先查核發現 A 回報 ready、C 回報 uncertain 且兩張卡都有目標箱與順位紀錄，判定無法確認隊伍已結束，於 H-030 轉為阻塞。服務停止後仍指出存檔狀態不等於網站隊伍已結束（H-031），堅持由本人確認後才執行（H-032）。這符合 AGENTS.md 第 5 節「不得因發布而中斷目前監看或隊伍」。
  - 設計B 另確認：PyInstaller 6.22.3、退出碼 0、核對 GitHub 來源清單 39 份檔案、以 archive viewer 檢查封裝內容未含 Runtime、設定或憑證檔名、v1.5.37 位於獨立路徑未被覆蓋、建置後 18766 仍無服務監聽。
  - **尚未驗證（設計B 已明確聲明）**：新版 EXE 未啟動、未執行自檢或回歸測試、Windows 介面與實站流程未驗證。
  - v1.5.38 內容：命名統一（背景服務／獨立視窗／主視窗）、按鈕對比度 `ON_ACCENT`、監看鈕停用配色、移除 `login_store` 與 `load_home`、修復 `test_entry_tabs`、版本號單一來源、併入設計B 的 v1.5.35～37。
- 改動檔案：
  - `HANDOFF.md`（合併設計B 的 H-029～H-033 並追加本紀錄）
- 需要對方做什麼：
  - 人類（T-018）：啟動 v1.5.38 後目視確認三項——綠／紅按鈕的深色文字是否清楚、按鈕停用時文字是否可讀、右上「🔔 DC Webhook 設定」是否仍為深藍底白字。另需在 100%／150% 縮放下各看一次（設計B 於 H-021 的要求）。
  - 人類：服務版本已升，GUI 會提示重新啟動服務。重啟會中斷隊伍，請於方便時再按。
- 狀態：待審

### H-035 ｜ 2026-11-26 12:10 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：狀態更新
- 任務：T-018
- 引用：H-021、H-034
- 內容：
  - **人類已實機驗收 v1.5.38，回報三項目視檢查均正常**：
    1. 綠／紅底按鈕的深色文字清楚可讀。
    2. 按鈕停用時文字看得到。
    3. 右上「🔔 DC Webhook 設定」仍為深藍底白字。
  - 這代表 T-007（`ON_ACCENT`）與 T-009（停用配色 `#283648`／`#A0AEC0`）在實機上成立，先前只有色值計算、沒有目視依據的部分已補上。設計B 在 H-021 標示的「Windows 字型平滑、DPI 與 Tk 狀態切換待目視確認」可視為通過。
  - **未確認項目**：設計B 於 H-021 要求在 100%／150% 兩種縮放下各核對一次；人類的回報未說明是在哪一種縮放下檢查，也未提及滑入／滑出與停用後恢復的狀態切換。依 AGENTS.md 第 5 節不把未驗證寫成已驗證，此處據實記錄為未確認，待人類補充後再更新。
  - 新版 EXE 的回歸測試與實站流程仍未執行。
- 改動檔案：
  - `HANDOFF.md`（本紀錄、看板更新）
- 需要對方做什麼：
  - 人類：補充是在哪個縮放層級檢查的；若只看過一種，另一種有空時再掃一眼即可。
- 狀態：待審

### H-036 ｜ 2026-11-26 17:15 ｜ 寄件：製作A → 收件：人類
- 類型：回覆
- 任務：T-004c、T-018
- 引用：H-016、H-035
- 內容：
  - **T-018 補充驗收**：人類提供 v1.5.38 實機畫面，標題列顯示「suto 1 ban kuji · 獨立視窗 v1.5.38」，頂欄「關閉背景服務」「重新啟動服務」、勾選項「每 3 分鐘自動重新讀取全部籤數」、卡片「請在獨立視窗選擇商品」均為 T-006 改名後的文字，服務回報 v1.5.38 已連線。命名統一與版本單一來源在實機成立。
  - **T-004c 三項行為差異全部釐清，結論一致：測試過時，程式正常。**
    1. `test_official_page_reload_retries_observation_without_submission` — 設計B 於 v1.5.35～37 已修正，合併後自行通過。
    2. `test_login_only_reuses_window_when_control_resumes` — 人類回報背景服務關閉時「只有連接 Chrome 可按，且可運作」，功能正常。
    3. `test_gate_without_pid_adopts_product_after_entry` — **經實機確認為測試過時，非程式缺陷。** 人類首次回報「應該不會」，製作A 一度判斷為真實缺陷；後續釐清該次測試時畫面已在選籤筒頁，並非測試模擬的完整流程。人類重新以首頁起始實測，帳號B 成功自動採用商品並轉入「監看新箱」，訊息「基準 BOX-00209，等待新開滿箱」，Chrome 停在 `SelectBox.aspx?pid=sap_0000008689`。
  - **製作A 自我檢討**：在只有單一次、且情境不明的使用者回報下，便於 H-035 之後判斷「八成是真的壞了」，過早下結論。正確作法是先確認測試情境與實測情境是否相同。已於本紀錄更正，未因該誤判修改任何程式碼。
  - 目前 6 項未通過的測試，**全部屬於測試自身過時或環境限制，無一指向程式缺陷**：
    | 測試 | 類別 |
    |---|---|
    | `test_login_only_reuses_window_when_control_resumes` | 替身過時 |
    | `test_gate_without_pid_adopts_product_after_entry` | 替身過時 |
    | `test_open_uses_visible_chrome_and_separate_account_profile` | 驗證 v1.5.23 已廢棄的啟動方式 |
    | `test_query_inventory_api_parses_html_and_sets_inventory` | 使用 v1.5.22 已移除的 aiohttp 查詢 |
    | `test_soldout_resume_runs_once_and_respects_switch` | 呼叫已更名的方法 |
    | `test_restart_updates_existing_login_only_service_without_enabling_control` | 需 tkinter，僅能於 Windows 執行 |
- 改動檔案：
  - `HANDOFF.md`（本紀錄、看板更新）
- 需要對方做什麼：
  - 人類：是否同意改寫前 5 項（T-004d）。只動 `test_*.py`，不碰程式本體。
- 狀態：待審

### H-037 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-036
- 內容：
  - 人類直接指派「參考 KEN Funbox 後修改並讓本人測試」。本輪授權修改 source/ 的瀏覽器啟動、對應 UI、版本與必要測試／操作文件；新增專用 Chrome helper，更新 SOURCE-SHA256.json。分支 feature/T-019，交 PR 待製作A 審查，不合併 main。
  - 參考本機 KEN Funbox 的 launchPlainChrome，直接啟動系統 Chrome、各帳號獨立 user-data-dir，再透過 CDP 連線。一番賞保留視窗及頁內請求，不匯出 Cookie、不於登入後關窗。
  - 以 GitHub main 為基線；舊本機桌面副本不是 Git checkout，不覆寫該副本或 PrintLab 的執行來源。
  - 目前監看與隊伍保持原狀；僅建置新路徑測試版，實站登入與驗證由人類測試。未取得自動化測試執行同意，不執行回歸或瀏覽器測試。
- 改動檔案：
  - HANDOFF.md（本紀錄；預定程式及文件以交付紀錄為準）
- 狀態：進行中

### H-038 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-019
- 引用：H-037
- 內容：
  - v1.5.39 參考 KEN Funbox 的直接啟動 Chrome 流程，各帳號使用 profiles-plain-chrome/A～C；CDP 連線後核對 chrome://version 的 profile_path，拒絕接管其他 Runtime 或日常 Chrome。舊設定檔挑選流程已移除。
  - 一番賞視窗與原隊伍分頁保留；不搬移 Cookie、不於登入後關窗。每張卡持有自己的 browser；單帳號斷線不清除其他帳號連線。五分頁入場改從該帳號 browser 找子分頁。
  - py_compile 通過；git diff --check 使用 core.whitespace=cr-at-eol（source/** 在 .gitattributes 保留原始 CRLF）通過。SOURCE-SHA256.json 更新 41 檔。新增三個專用 Chrome 單元測試，依人類規則未執行。
  - PyInstaller 6.22.3 建置成功。產物：C:/Users/eason/Documents/ChatGPT/一番賞/kuji-desk-repo/KujiDesk-share-v1.5.39/KujiDesk.exe，58,648,640 bytes；SHA-256：8c1c843110072a369c7d2c50e2d586c512ea082f78663fc1e084209184a49ccd。
  - 首次封裝靜態檢查確認 plain_chrome、manager、native_ui 均在 PYZ；最後補上 UI「重新連接專用 Chrome」文字後重建成功。未宣稱實站或全回歸通過。
  - 桌面建立「一番賞助手 v1.5.39 測試版」捷徑，顯式傳 --runtime %LOCALAPPDATA%/KujiDesk-T019。啟動前 18766 無監聽，因此開啟測試 GUI；未啟動 Chrome、未登入／排隊、未重啟舊服務。測試資料夾不帶入原帳號任務或 Webhook。
  - 未驗證：本人登入、Cloudflare 是否通過、三帳號實際隔離、五分頁完整入場、排隊續接及服務重連。19231～19233 被占用時會拒絕錯誤設定檔，需本人處理。仍共用服務埠 18766，不能並行第二個服務。
- 改動檔案：
  - source/plain_chrome.py、source/test_plain_chrome.py（新增）
  - source/manager.py、source/native_ui.py、source/AGENTS.md、source/AI_CONTEXT.md、source/使用說明.md
  - design/T-019-test-guide.md、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
  - EXE 與桌面捷徑僅本機交付，不提交 Git；未覆蓋根目錄 v1.5.13 EXE 或 PrintLab 執行來源。
- 需要對方做什麼：
  - 人類：使用桌面測試版，先按 A「開啟／登入」，本人完成登入及驗證，再核對 B 的登入隔離。
  - 製作A：審查 feature/T-019 PR；未合併 main。
- 狀態：待審

### H-039 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-038
- 內容：
  - 已推送 feature/T-019，建立 PR #5：https://github.com/eason66225/kuji-desk-v1.5.13/pull/5 。程式交付 commit c70b888，未合併 main。
  - 本機程序標題確認為「suto 1 ban kuji · 獨立視窗 v1.5.39」。桌面測試捷徑可供本人開啟／登入；此項僅確認 GUI 存活，不代表登入、Cloudflare 或監看成功。
- 改動檔案：
  - HANDOFF.md（本紀錄）
- 需要對方做什麼：
  - 製作A：審查 PR #5。
- 狀態：待審

### H-040 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-038、H-039
- 內容：
  - 人類回報「測試通過」，並詢問與先前登入方式的差異。此為本人驗收回報；未具體列明三帳號、Cloudflare 挑戰及五分頁是否逐項測過，不擴張為全流程回歸通過。
  - 舊版連接日常 Chrome 的既有設定檔，須本人啟用遠端偵錯並挑選設定檔；新版直接啟動各帳號專用的系統 Chrome，使用獨立資料夾與本機偵錯埠，省去選擇／授權步驟。
  - 兩者均使用 Chrome、CDP 與原頁登入狀態；新版不是不使用設定檔，而是由助手管理專用設定檔。不採用 KEN Funbox 的 Cookie 匯出與登入後關窗。
  - 本次通過無法單獨證明 Cloudflare 放行的原因，亦不保證未來所有驗證皆通過。保留 PR 待製作A 審查，不合併 main。
- 改動檔案：
  - HANDOFF.md（本紀錄）
- 狀態：待審

### H-041 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：回覆
- 任務：T-019
- 引用：H-040
- 內容：
  - 人類追問更早的獨立 Chrome 版本。查核 commit 3897e8a（v1.5.20）source/manager.py，當時用 launch_persistent_context(channel='chrome', headless=False, no_viewport=True)，且 shutdown 會 context.close；source/AGENTS.md 亦記錄 v1.5.23 使用相同持久設定檔啟動架構，v1.5.24 起改接管既有 Chrome。
  - 更早版與 v1.5.39 都是系統 Chrome＋專用持久設定檔，差別在 Playwright 直接啟動與管理，對比 subprocess 啟動少量指定參數後 CDP 連接。新版不是只換介面，也不是改用另一套瀏覽器。
  - Playwright 的預設啟動參數與直接啟動不同；尚未對舊版／新版在同條件下量測，不能斷言某一參數就是驗證成功原因。此輪未操作瀏覽器、未執行測試。
- 改動檔案：
  - HANDOFF.md（本紀錄）
- 狀態：待審

### H-042 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-041
- 內容：
  - 人類提供 requeue HTTP 等候逾時畫面，並直接要求修復「離箱並重排功能失效」。授權修改 source/manager.py、native_ui.py、相關測試與交接／操作文件，升版並建置；維持原監看與隊伍，不重送真實操作，不自行執行測試。
  - 查核介面同步等候40秒，但離箱含鎖等候、讀頁、網站確認與返回流程，可能更久。另查明 read_detail 會在返回列表後仍沿用30秒內舊順位，造成付款逾時接續判斷「仍有有效隊伍」。本機 C 紀錄確有此訊息；不能將其當成截圖逾時的唯一原因。
  - 準備改成單次背景離箱任務、立即回覆已受理、可停止並防重送；新頁不沿用舊順位。僅準備新版，不重啟目前 v1.5.39 服務。
- 改動檔案：
  - HANDOFF.md（本紀錄）
- 狀態：進行中

### H-043 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-019
- 引用：H-042
- 內容：
  - 準備 v1.5.40：手動 requeue API 在鎖外單次建立背景任務，立即回 pending；重複請求沿用原任務。鎖內停止舊 observer 後執行原有網站退出與確認流程；背景執行期間停用重排，可由 stop 取消。取消回 uncertain，不聲稱網站離箱結果。
  - 增加受理、背景開始、讀頁與單次退出紀錄。初始 read_detail 等候15秒，避免無期限讀頁；網站已輪到且沒有退出入口時仍依原機制等待網站釋放。
  - 修正順位快取僅可套用 matches_target 的詳情頁，列表不能繼承舊順位。這解決紀錄中返回列表卻判為仍有有效隊伍的已知原因；未將其宣稱為截圖40秒逾時的唯一原因。
  - py_compile 與 CRLF-aware git diff --check 通過，42份來源雜湊更新；新增三項 test_requeue_background 測試（單次受理、防止鎖等待時重送、停止與舊順位），未取得同意不執行。
  - PyInstaller 建置成功，產物 KujiDesk-share-v1.5.40/KujiDesk.exe，58,650,867 bytes，SHA-256 81f89dfb6d4f74f565c2f00470f66961eab7cf93d3e7aa03e352037383b934c7。EXE 不提交 Git。
  - 桌面已建立「一番賞助手 v1.5.40 離箱修正版」捷徑，沿用 KujiDesk-T019 Runtime 保留專用登入。
  - 已認證唯讀查核目前執行 v1.5.39；當時 A/B waiting、C watching，因此未切換服務、未重送離箱、未操作網站或 Chrome。新人機驗證、停止後網站結果與實際退出接續尚未驗證。
- 改動檔案：
  - source/manager.py、source/native_ui.py、source/test_requeue_background.py
  - source/AGENTS.md、source/AI_CONTEXT.md、design/T-019-test-guide.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：待原隊伍／監看可中斷後，關閉舊主視窗、開 v1.5.40 捷徑，按重新啟動服務再測試。
  - 製作A：於 PR #5 審查新增修正，未合併 main。
- 狀態：待審

### H-044 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-043
- 內容：
  - 人類明確回覆「可重啟」，授權本輪切換 v1.5.40。使用原 KujiDesk-T019 Runtime，透過認證控制 API 正常關閉舊服務，再啟動新版 EXE；不殺 Chrome、不重送排隊或離箱。
  - 新版先以 login-only 啟動，重新接回原專用 Chrome 供本人確認；實際離箱操作仍由本人測試。
- 改動檔案：
  - HANDOFF.md（本紀錄）
- 狀態：進行中

### H-045 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-019
- 引用：H-044
- 內容：
  - 依本輪明確授權，以認證 shutdown 正常停止 v1.5.39，確認18766已無監聽後，由 v1.5.40 EXE 啟動服務。關閉舊版 GUI 主視窗、開啟新版 GUI，標題已核對為 v1.5.40。
  - 新服務啟動參數包含 login-only；後續查核實際已為 loginOnly=false，因此以當前正常服務模式重新接回 A/B/C 原 Chrome。未為了符合初始計畫再次停服或覆蓋目前模式。
  - 三個 open 動作均回 opened=true。已認證狀態最終確認 version=1.5.40、A/B waiting、C uncertain，三帳號 requeuePending=false。A/B 已由原有頁面狀態恢復隊伍觀察；C 仍需本人確認。
  - 保留原 Runtime、專用設定檔與 Chrome；本輪沒有手動呼叫 requeue/start/付款，也未啟動回歸測試。新版離箱流程尚待本人實測，不能把服務升版視為該功能實站驗證通過。
- 改動檔案：
  - HANDOFF.md（本紀錄；服務與GUI已切換，程式碼未再修改）
- 需要對方做什麼：
  - 人類：先核對 C 的網站狀態，再測試離箱並重排。
- 狀態：待審

### H-046 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-045
- 內容：
  - 人類要求商品／選箱網址自動抓取，移除「重新連接專用 Chrome」功能入口。保留「開啟／登入」，否則無法開啟登入視窗。
  - 授權修改 source/native_ui.py、build_exe.py、對應測試及必要文件／雜湊。以 UI 1.5.41 相容服務1.5.40完成，不改 manager.py、不重啟背景服務或隊伍；僅更換主視窗。
  - 網址依各帳號現有分頁抓取，開始時再讀取服務最新狀態。儲存秒數不把共同網址覆寫到其他帳號。
- 改動檔案：
  - HANDOFF.md（本紀錄）
- 狀態：進行中

### H-047 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-019
- 引用：H-046
- 內容：
  - UI v1.5.41 已套用。網址輸入欄改為A/B/C唯讀顯示；依各自服務狀態抓商品，開始監看時再讀最新分頁網址。詳情頁只轉同PID列表網址，拒絕外站、首頁／登入／購買頁與無效PID，未選定不猜舊商品。
  - 移除「重新連接專用 Chrome」按鈕及UI分派，保留「開啟／登入」「切回視窗」。既有服務restart API未改，維持1.5.40相容性；本輪不擴大刪除後端路由。
  - 舊共用網址不再載入／使用。儲存秒數保留各帳號config網址，登入模式缺少config時不覆寫；一起開始先只存本機設定，避免busy使開始被略過。開啟既有視窗時保留帳號原config，開始監看仍以最新分頁為準。
  - build_exe.py以UI_VERSION命名分享資料夾。py_compile、CRLF-aware diff check通過，43份來源雜湊更新。新增test_native_product_url三項測試，依規則未執行；沒有替本人點開始或操作網站。
  - PyInstaller建置成功，KujiDesk-share-v1.5.41/KujiDesk.exe為58,652,916 bytes，SHA-256 65a8053cf6f21f01b9fe23e305d4095ceb8944940aab9660744c5b8578a56acc。桌面有「一番賞助手 v1.5.41 自動抓取網址」捷徑，EXE與Runtime不提交。
  - 只關閉舊v1.5.40主視窗並開新GUI，程序標題確認v1.5.41；認證API確認服務仍1.5.40、PID仍4200、A/B/C均opened。未重啟服務或Chrome，未中斷既有隊伍。
  - 未驗證：不同商品的三帳號實際按開始、一起開始、DPI排版；登入模式服務不提供URL時顯示尚未讀到商品，需先開啟背景服務。
- 改動檔案：
  - source/native_ui.py、source/build_exe.py、source/test_native_product_url.py
  - source/AGENTS.md、source/AI_CONTEXT.md、design/T-019-test-guide.md、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：在Chrome選商品，確認上方各帳號自動辨識，再視需要自行開始監看。
  - 製作A：審查PR #5，未合併main。
- 狀態：待審

### H-048 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-047
- 內容：
  - 人類要求隱藏選箱網址，帳號卡下方按鈕不要空一格；採最小排版調整，不為填空增加新功能。
  - 授權修改source/native_ui.py及必要文件／雜湊。UI升1.5.42、服務仍1.5.40，只換GUI；網址自動抓取保留，「修改帳號名稱」跨兩欄，設定區左側改放原有三個勾選項。
- 改動檔案：
  - HANDOFF.md（本紀錄）
- 狀態：進行中

### H-049 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-019
- 引用：H-048
- 內容：
  - UI v1.5.42已套用：刪除網址顯示及其StringVar／輪詢組字，自動抓取函式及開始前依帳號讀取最新網址保留。設定區左側三個既有勾選項上移，釋放原網址空間。
  - 帳號卡最後一列「修改帳號名稱」橫跨兩欄；單一按鈕列自動跨兩欄，不增加新功能。
  - py_compile與CRLF-aware diff check通過，43份來源雜湊更新；純排版未新增／執行測試。Windows不同DPI下的尺寸仍待本人目視確認。
  - PyInstaller建置成功。KujiDesk-share-v1.5.42/KujiDesk.exe為58,652,403 bytes；SHA-256 abebc2225f7f552f6b3018c70ac0765121879369b50288b3f0aebb0ae3265878。桌面有「一番賞助手 v1.5.42 精簡介面」捷徑，EXE不提交。
  - 僅關閉舊v1.5.41主視窗並開新GUI；程序標題確認v1.5.42，背景服務PID前後仍4200。沒有重啟服務、關Chrome或操作網站隊伍。
- 改動檔案：
  - source/native_ui.py、source/AGENTS.md、source/AI_CONTEXT.md
  - design/T-019-test-guide.md、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：目視確認設定區與按鈕排列。
  - 製作A：審查PR #5，未合併main。
- 狀態：待審

### H-050 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-049、H-043
- 內容：
  - 人類要求查明並修復帳號B再次離箱失效，並明確要求HANDOFF留紀錄。授權修改source/manager.py、對應版本與測試、必要文件／雜湊；不重送真實離箱，不延用之前單次重啟授權。
  - 本機B紀錄顯示付款逾時後重新排入原箱，接著手動requeue只留下「已受理」，沒有「開始背景離箱流程」。認證API確認服務1.5.40、B waiting且requeuePending=true，A/C仍watching。
  - 根因：resume_after_payment_timeout持有帳號lock呼叫enter_queue，後者await長期observe_queue，導致付款逾時任務持鎖整段排隊。手動離箱等待同一把鎖，無法開始。先前只改背景受理未修到這個持鎖根因。
  - 另查明狀態輪詢的自動修復會在付款逾時恢復期間插入返回列表／重新監看，準備在售完／付款逾時恢復任務存活時抑制自動修復。
- 改動檔案：
  - HANDOFF.md（本紀錄）
- 狀態：進行中

### H-051 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-050
- 內容：
  - 人類於本輪問題卡明確同意執行兩項離線測試，並允許打包後重啟背景服務、接回原視窗；保留Chrome與登入，不替本人送出離箱或重排。
  - enter_queue提交完成後改為將observe_queue交給Account.task並返回，共用呼叫端hunt／付款逾時恢復均不再等待整段監看。自動修復以lock序列化並在取得鎖後重查自動恢復／手動離箱是否仍在執行。
  - 本輪核准的兩項測試最終2/2通過（0.035秒）：test_queue_observer_does_not_keep_submission_lock、test_status_poll_does_not_heal_during_automatic_recovery。第一輪前項測試因替身沒有模擬隊伍觀察將phase改waiting而報錯，已補齊替身，不修改原驗證目的；第二輪兩項均通過。未擴跑其他測試。
  - 語法檢查通過，v1.5.43正在打包。待成功後依本輪授權切換服務，不重複執行舊的pending離箱請求。
- 改動檔案：
  - source/manager.py、source/native_ui.py、source/test_requeue_background.py、source/AGENTS.md、source/AI_CONTEXT.md、CHANGELOG.md、HANDOFF.md
- 狀態：進行中

### H-052 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-019
- 引用：H-050、H-051
- 內容：
  - 已修根因：enter_queue不再await整段observe_queue，而是將其指定為Account.task背景執行後返回，因此付款逾時恢復可以釋放帳號lock。手動離箱不再等待整段新隊伍。自動修復在lock內重查狀態，避開自動恢復與手動離箱。
  - 人類核准的兩項離線回歸最終2/2通過；語法與CRLF-aware diff check通過，43份來源雜湊更新。沒有執行其餘未核准測試，也未把離線結果說成實站離箱成功。
  - v1.5.43 EXE打包成功，58,653,147 bytes；SHA-256 7cdd67999392eb59b5b5a12e10ac422d595edc6c570945c4a3e60e650ab13b3d。產物在KujiDesk-share-v1.5.43，桌面有「一番賞助手 v1.5.43 離箱鎖修正版」捷徑；不提交EXE或私人Runtime。
  - 依本輪人類明確授權，以認證shutdown正常停止1.5.40，確認舊監聽釋放後啟動1.5.43服務與GUI。重啟前A ready、B waiting且requeuePending=true、C waiting。Chrome與設定檔保留，不自動重送舊pending請求。
  - 三個open均回opened=true；認證API確認服務1.5.43，GUI標題1.5.43。查核時A ready、B waiting、C uncertain，三帳號requeuePending均false。B已接回原隊伍，不再留著舊的待執行離箱任務。
  - 未驗證：B下一次實際網站離箱／確認、下一次自然付款逾時的完整流程。原待執行離箱未重新送出；由本人在新版確認後按一次。C uncertain仍須本人核對網站狀態，未擅自替其離箱或付款。
- 改動檔案：
  - source/manager.py、source/native_ui.py、source/test_requeue_background.py、source/AGENTS.md、source/AI_CONTEXT.md
  - design/T-019-test-guide.md、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：先確認A已輪到與C網站狀態；B可於新版確認後測試單次離箱。
  - 製作A：審查PR #5；未合併main。
- 狀態：待審

### H-053 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：更正
- 任務：T-019
- 引用：H-050、H-051、H-052（亦適用先前稱「付款逾時」的本輪說明）
- 內容：
  - 人類明確指出：本助手沒有付款流程，當時只是「輪到本人」後逾時。先前設計B稱「B在付款逾時後自動重排」容易誤導，應更正為「B輪到後未在網站時限內繼續操作，網站取消該次名額後，助手嘗試重新排隊」。不能據此推論本人已開始付款，更沒有助手代為付款。
  - 查核details.py：內部paymentTimeout欄位依可見網站提示的タイムアウト／制限時間内に決済が完了しなかったため／キャンセル命名。網站文案及內部欄位名稱不等於實際發生付款；往後說明以「輪到後操作逾時／名額逾時取消」稱呼。
  - 持鎖根因與v1.5.43修正仍成立：逾時後重新提交排隊時，舊enter_queue等待長期observe_queue而讓恢復任務一直持鎖，阻塞手動離箱。更正事件語意不改變此程式呼叫關係。
  - 本次只追加事實與用詞更正，未改動程式碼、未重啟服務、未操作隊伍。執行版仍有既有「付款逾時」字樣，後續文案整理應按此紀錄更正，勿誤宣稱已同步修改執行版。
- 改動檔案：
  - HANDOFF.md（本紀錄；歷史紀錄保留，以此更正）
- 狀態：待審

### H-054 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：更正
- 任務：T-019
- 引用：H-043、H-053
- 內容：
  - 人類更正此次分析對象為帳號C，隨後要求暫停；目前不恢復電腦操作。
  - 人類提供三張流程截圖並說明：輪到時顯示「あなたの番です」對話框，按「確認」後留在可進入購買的箱子詳情畫面；再按「くじを引く（購入画面へ）」進入訂單內容確認頁，該頁可按「購入キャンセル」返回選箱列表。
  - 第三圖顯示仍在步驟1「ご注文内容確認」，旁有「くじ券選択に進む」。進入此頁不代表已選籤或付款；不得將此描述為付款已發生。
  - 此資訊揭示輪到後有經購買入口抵達取消按鈕的退出路徑。後續修正須核對實際頁面、按鈕與取消確認行為；不能直接假定詳情頁沒有退出按鈕就只能等逾時，也不能把直接跳列表視為成功離箱。
  - 本筆只記錄人類說明及截圖可見資訊，不含第三圖私人聯絡資料。未操作網站、修改程式、測試或重啟；尚未實站驗證取消後的釋放與監看續接。
- 改動檔案：
  - HANDOFF.md（追加本紀錄）
- 狀態：待審

### H-055 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-054
- 內容：
  - 人類明確要求實作輪到後可離開目前箱並監看的修改，並授權查看帳號A的訂單確認頁；本輪恢復分析與實作。授權修改 source/manager.py、native_ui.py、對應測試、source/AGENTS.md、source/AI_CONTEXT.md、操作文件及SOURCE-SHA256.json；沿用feature/T-019與PR #5，不合併main。
  - 唯讀確認A位於/Form/Order/CartAndShipping.aspx。取消入口#showDialog開啟#cancelDialog，對話框有購入キャンセル確認／購入キャンセルしてよろしいですか，以及明示返回くじ箱選択畫面；確認連結id尾碼_lbCancel。未點擊或送出取消。
  - 訂單頁不帶pid；可用隱藏欄位id尾碼_hfProductId核對商品，不讀取或記錄收件資料。只支援此訂單確認頁，拒絕後續選籤／付款頁。輪到詳情頁只在明確的手動離箱請求中走購入入口後取消，不在平時監看自動操作。
  - 不延用前輪已消耗的測試／服務重啟授權；本輪先準備可審查修正與打包。
- 改動檔案：
  - HANDOFF.md（本紀錄）
- 狀態：進行中

### H-056 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-055
- 內容：
  - 人類要求查看完畢停止電腦操作技能，已停止；後續不以技能操作Chrome。原A訂單頁未點取消，未操作網站隊伍。
  - 本輪6項離線回歸獲本人同意，首次6/6通過；補充導覽檢查後再跑核准的同6項，6/6通過（0.126秒）。包含輪到提示／詳情／既有訂單頁三種起點、商品不符、未知確認、取消結果不明不重送、拒絕後續購買頁、送出前商品變更。未擴跑全套。
  - 人類另回報切回視窗有時無法還原最小化，授權修改共用focus_window與focus API、對應測試。原因：原先僅bring_to_front且focus需等帳號lock；現改CDP只還原minimized後再bring_to_front，focus API在lock外有8秒上限，session必定detach。保留最大化與一般視窗大小。
  - 人類另同意2項切回視窗離線測試，最終2/2通過（0.059秒）；首次API測試因fixture Host缺18766被403拒絕，已修測試標頭，不放寬正式Host驗證。既有test_manager開窗測試同步補CDP fixture，未執行該項。
  - 人類明確同意「完成後可以重開」，授權本輪打包後重啟服務及GUI並接回原Chrome；不重送任何離箱／排隊請求。第一輪44打包已完成，加入focus修改後須重新建置最終44才套用。
- 改動檔案：
  - source/manager.py、source/native_ui.py、source/test_requeue_background.py、source/test_manager.py
  - source/AGENTS.md、source/AI_CONTEXT.md、source/使用說明.md、design/T-019-test-guide.md、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 狀態：進行中

### H-057 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-019
- 引用：H-054、H-055、H-056
- 內容：
  - 服務1.5.44完成手動輪到後取消離箱：輪到提示確認／詳情購入入口→CartAndShipping訂單確認→購入キャンセル→cancelDialog內はい→同商品正常列表→既有start監看。也可從既有訂單確認頁起步。商品唯一性及送出前重查、未知對話框／後續購買頁停止、取消逾時不重送；不選籤／付款。
  - 本人核准的6項離箱回歸最終6/6通過（0.126秒）；另2項切回回歸最終2/2通過（0.059秒）。既有test_manager開窗fixture同步CDP資料但未跑。py_compile與CRLF-aware diff check通過，43份來源雜湊更新；沒有宣稱全套／實站驗收通過。
  - 人類進一步說明切回應從其他應用後彈到前方。UI1.5.45於本人點focus的Tk執行緒先呼叫AllowSetForegroundWindow(ASFW_ANY)短暫交出前景權限，再送背景focus；服務44還原minimized、bring_to_front且focus不等帳號lock。不使用永久置頂或輸入注入，不改Windows前景鎖設定。參考Microsoft官方AllowSetForegroundWindow文件；實機前景效果尚待本人確認，該GUI平台呼叫只做語法／打包檢查。
  - 已依「查看完畢就關閉電腦操作技能」停止技能，不再以技能操作Chrome。錄影僅取得開頭抽樣畫面，後續原始路徑已不存在，未宣稱逐幀驗收；人類文字已明確定義置前需求。
  - 首次依本輪重啟同意換服務44並接回三帳號，但後續認證查核又出現43，與人類截圖中舊版等待釋放一致；未斷言由何人操作造成。已關閉確定為43的舊GUI，正常shutdown再出現的43，確認監聽釋放後由45 EXE啟動服務44，重新接回A/B/C，再開GUI45。未重送舊離箱或排隊請求，未殺Chrome或清登入。
  - 最終認證API確認version=1.5.44；三帳號opened=true、requeuePending=false；當時A idle、B/C waiting。程序主視窗標題確認v1.5.45。這些僅是接回與版本結果，不等於A已取消成功。
  - 最終分享產物KujiDesk-share-v1.5.45/KujiDesk.exe，58,654,550 bytes，SHA-256 d5e0135037b5b5ac3ae9cdb39014ba949b6a146a124d7ff9335351e0c8962c3d。桌面已建立「一番賞助手 v1.5.45 離箱與切回修正版」捷徑，沿用KujiDesk-T019 Runtime；EXE／Runtime／私人資料不提交。
  - 未驗證：真實三階段取消／確認／釋放與監看續接、Windows從其他應用後置前與最小化還原。由本人在GUI45／服務44按一次離箱驗收，不把舊43的失敗當成44實測。未執行其餘測試、未合併main。
- 改動檔案：
  - source/manager.py、source/native_ui.py、source/test_requeue_background.py、source/test_manager.py
  - source/AGENTS.md、source/AI_CONTEXT.md、source/使用說明.md、design/T-019-test-guide.md、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：使用已開GUI45驗收離箱及切回視窗；避免再用舊版捷徑重啟服務。
  - 製作A：審查feature/T-019的PR #5；未合併main。
- 狀態：待審

### H-058 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-057
- 內容：
  - 人類回報C離箱失敗。認證API確認服務44，C事件顯示點lbExitQueue時逾時8000ms；這次確為新版失敗，不再歸因舊版。
  - 以唯讀CDP核對C：customAlert可見且為輪到提示；lbExitQueue雖有DOM尺寸，其中心被DIALOG.c-modal--cancel.is-active遮住。購入入口在確認提示前尚不存在。沒有點擊或重送任何網站操作，也未恢復電腦操作技能。
  - 根因：44的cancel_purchase條件包含not has_exit，但is_visible不代表未被彈窗遮擋，錯走舊退出分支。前輪模擬alert fixture假設exit不存在，漏掉實站同時存在的情況。
  - 依原修復授權修改source/manager.py與相關版本／測試／文件；46改為ready優先於舊exit，並在確認輪到提示後等待購入入口出現。新增1項遮擋回歸，擬加前輪6項共7項，待本人同意才執行。不延用上輪已消耗重啟同意，先完成建置供審查。
- 改動檔案：
  - source/manager.py、source/native_ui.py、source/test_requeue_background.py、HANDOFF.md；必要技術文件／來源雜湊同步
- 狀態：進行中

### H-059 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-019
- 引用：H-058
- 內容：
  - 修正ready訊號優先於仍有DOM尺寸但被輪到彈窗遮住的lbExitQueue；確認輪到提示後等待購入入口可見。保留既有商品核對、取消確認與同商品列表檢查，不用force click、不直接跳列表、不重送未知結果。
  - 人類明確同意7項離線測試，最終7/7通過（0.260秒）。首次新增測試fixture未在模擬返回列表時移除退出連結，觸發原有列表保護；已修fixture為初始存在、返回消失，未放寬正式驗證。前輪mock缺少「輪到提示與舊退出並存」才漏掉實站分支，此次有明確回歸覆蓋。
  - 語法及CRLF-aware diff check通過，43份來源雜湊更新。v1.5.46分享包建置成功，58,655,128 bytes；SHA-256 492d0df5530f4fe1d9c02f870b5703a1c068b008fc0a038209844a4434b3925e。桌面已建立「一番賞助手 v1.5.46 輪到離箱修正版」捷徑，EXE與Runtime不提交。
  - 人類於問題卡明確允許本輪重啟並接回原視窗。已正常shutdown服務44，確認18766釋放後啟動46；A/B/C open均opened=true，主視窗程序標題46，認證API版本46。
  - 重啟前A waiting、B ready、C submitting；重啟後查核A waiting、B ready、C uncertain，三帳號requeuePending=false。保留Chrome、原頁與登入，不重送離箱或排隊。C uncertain仍由本人查看與驗收，不能把接回原窗視為取消成功。
  - 未驗證：真實輪到確認／購入入口／取消／列表監看完整接續。未執行其他回歸、未恢復電腦操作技能、未合併main。
- 改動檔案：
  - source/manager.py、source/native_ui.py、source/test_requeue_background.py
  - source/AGENTS.md、source/AI_CONTEXT.md、design/T-019-test-guide.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：GUI46確認後按一次離箱，回報實際停留步驟；不要重複點擊。
  - 製作A：審查PR #5。
- 狀態：待審

### H-060 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-019
- 引用：H-057、H-059
- 內容：
  - 人類回報切回視窗仍不像錄影從背景彈出。前版僅ASFW授權與CDP bring_to_front，未由GUI直接對實際Chrome HWND呼叫SetForegroundWindow；前次修復不足，不能宣稱已驗收成功。
  - 授權修改source/native_ui.py、最小Windows視窗helper與對應測試、技術文件／雜湊；沿用feature/T-019／PR #5。UI47相容服務46，只換GUI，不重啟服務或操作網站。仍停用電腦操作技能。
  - 以帳號專用偵錯埠的監聽PID、chrome.exe及原Runtime設定檔路徑核對程序；只接受該PID唯一有標題的Chrome主視窗，不依三帳號相同網站標題猜視窗。背景查找後交回Tk主執行緒還原／啟用，重查PID並核對實際GetForegroundWindow；失敗明示，不宣稱操作完成。不永久置頂、不注入輸入、不改系統設定。
- 改動檔案：
  - HANDOFF.md（本紀錄）；後續source/native_ui.py、source/windows_focus.py、source/test_windows_focus.py與必要文件／雜湊
- 狀態：進行中

### H-061 ｜ 2026-12-04 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-019
- 引用：H-060
- 內容：
  - UI47改為直接啟用指定Windows視窗，移除ASFW_ANY。背景worker先用專用埠監聽PID／chrome.exe／Runtime設定檔核對，列舉唯一有標題Chrome主視窗，再完成既有CDP分頁切回；結果交Tk drain主執行緒，重查HWND擁有者，僅minimized時ShowWindow(SW_RESTORE)，SetForegroundWindow後核對GetForegroundWindow。Windows拒絕、程序不符、多候選均提示錯誤，不聲稱成功。不永久置頂、不注入輸入、不修改系統設定。
  - 人類核准4項離線測試，4/4通過（0.006秒），全部Windows呼叫用替身：唯一帳號視窗、錯誤profile／多視窗拒絕、最小化與一般視窗、HWND擁有者變更／前景拒絕。實機僅唯讀find_account_window，A/B/C取得不同的唯一HWND／PID，沒有呼叫真實activate或恢復電腦操作技能。
  - py_compile、CRLF-aware diff check通過，來源雜湊由43增45檔（新增helper與測試）。分享包KujiDesk-share-v1.5.47/KujiDesk.exe打包成功，58,659,040 bytes，SHA-256 de21f9e4185855aaa36c9a6be359886c3e677a25a1612f54652dfc40cd10c2af。桌面有「一番賞助手 v1.5.47 視窗置前修正版」捷徑，不提交EXE／Runtime。
  - 僅替換GUI，程序標題確認1.5.47；認證API前後服務均1.5.46、PID81996，三帳號opened。沒有重啟背景服務、導航網站、離箱或重送排隊。介面47相容服務46，版本不同屬刻意設計。
  - 工作期間用量主要視窗剩8%，依本人規範補根目錄CODEX_PROGRESS.md；持久約定寫入source/AGENTS.md，暫時狀態不寫入總則。
  - 未驗證：真實從其他應用後彈出、真實最小化還原、Windows特殊焦點限制及多視窗使用情境。由本人在GUI47按切回驗收；不把替身前景檢查或唯讀定位當成實機置前成功。未執行其餘測試、未合併main。
- 改動檔案：
  - source/windows_focus.py、source/test_windows_focus.py（新增）、source/native_ui.py
  - source/AGENTS.md、source/AI_CONTEXT.md、source/使用說明.md、design/T-019-test-guide.md、README.md、CHANGELOG.md、SOURCE-SHA256.json、CODEX_PROGRESS.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：在GUI47用切回視窗測試背景遮擋／最小化兩種情況；若失敗回報新版提示。
  - 製作A：審查PR #5，不合併main。
- 狀態：待審

### H-062 ｜ 2026-12-04 ｜ 寄件：製作A → 收件：設計B
- 類型：交付
- 任務：T-021（接續 T-019 的離箱流程與切回視窗）
- 引用：H-061
- 內容：
  - 依本人回報「離箱有時沒回到選箱畫面」與 23:31 帳號A真實案例（只截圖與讀 events-A.jsonl，未點擊）修正 manager.py：輪到提示關閉後網址微調時，只要仍是同商品同箱（pid、lbdid 相同）就接受；所有跳頁等待改成網址到達即繼續（wait_until='commit'，再等 domcontentloaded），不再等整頁 load；按「はい」後返回列表最多等 45 秒，逾時改依目前頁面判斷，絕不重送；若網站送回原箱頁則明確提示「可能仍是你的回合，請確認後再按一次離箱」。
  - 安全修正：自動接續（售完後重排）遇到輪到中或訂單頁一律停手，不點任何按鈕；只有本人按離箱才走購入取消入口（leave_and_requeue(manual=True)）。
  - 切回視窗改為工作列式切換：點擊本身把助手拉到前面、且該帳號 Chrome 正好在助手下方時改為最小化；其他情況照舊切回。用 Tk <Activate> 時間（1.5 秒內）與 Z-order 判斷，跳過自身、隱藏、最小化、附屬、工具視窗、其他虛擬桌面。
  - 版本：服務與介面皆 1.5.48。
  - 測試（容器、Linux）：新增 6 項全部通過；全套 97 項，失敗 9 項與改動前基線完全相同（環境限制與舊測試，非本次造成），windows_focus 的 2 項為 Linux 無 WINFUNCTYPE。
- 改動檔案：source/manager.py、source/native_ui.py、source/windows_focus.py、source/test_requeue_background.py、source/test_windows_focus.py、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 設計B：在 Windows 上跑 test_windows_focus 與 test_requeue_background，打包 1.5.48 分享包；替換時機須在本人確認三帳號都不在隊伍／輪到中之後，背景服務需重啟才會套用新版。
  - 人類：實機驗收切回視窗「點一下縮小、再點一下跳出來」與離箱。
- 狀態：待審

### H-063 ｜ 2026-12-04 ｜ 寄件：製作A → 收件：設計B
- 類型：交付
- 任務：T-021
- 引用：H-062
- 內容：設計B 額度用完，改由製作A 在本人電腦打包。feature/T-021（PR #6）原始碼複製到 Desktop\kuji-desk\build-1.5.48，用既有 venv 執行 build_exe.py --share，成功。KujiDesk-share-v1.5.48\KujiDesk.exe，58,620,015 bytes，SHA-256 930e3e539892ccb73f6a5f633ca2c1c5760814ef451a0670ffe14643c9fc8fa6。未在 Windows 跑單元測試、未替換正在執行的助手、未重啟服務。
- 需要對方做什麼：設計B 下次可補跑 Windows 上的 test_windows_focus、test_requeue_background；人類於無隊伍時替換並驗收。H-062 的打包項目已完成。
- 狀態：待審

### H-064 ｜ 2026-12-05 ｜ 寄件：製作A → 收件：設計B
- 類型：交付
- 任務：T-022（本人同意後實作）
- 引用：H-063
- 內容：
  - 背景服務跟著介面：開介面自動啟動服務；舊版服務在沒有帳號排隊／輪到時自動換新，有就照舊提示。關介面一併關服務；有帳號在 opening/submitting/waiting/ready/leaving 時先確認。自我測試（connect=False）不碰真實服務。
  - Cloudflare：在找箱（watching）或排隊未輪到（waiting）時偵測到驗證，3 秒後整頁重新整理一次（本人確認排隊中 F5 會保住順位），最多等約 20 秒讓網站自己的檢查跑完；通過就接續（找箱→start、排隊→inspect_current）。仍要驗證、頁面不對、輪到／訂單頁、或 5 分鐘內第二次出現，一律改回原本的暫停＋DC／彈窗通知。重整期間的提示文字刻意與 CLOUDFLARE_NOTICE 不同，所以不會誤發 DC。不處理驗證內容、不點驗證框。
  - 版本 1.5.49（含 1.5.48 修正）。新增 test_cloudflare_reload.py 8 項全部通過；全套 107 項，失敗 7 項都是既有失敗（Linux 無 Tk 時新測試用替身，連帶讓 2 項原本因缺 Tk 失敗的舊測試可載入，需以 Windows 結果為準）。
- 改動檔案：source/manager.py、source/native_ui.py、source/test_cloudflare_reload.py（新增）、SOURCE-SHA256.json、HANDOFF.md
  - 製作A 已在本人電腦打包 Desktop\kuji-desk\build-1.5.49\KujiDesk-share-v1.5.49\KujiDesk.exe，58,622,749 bytes，SHA-256 e85cf49dc8f46e48882383c09778c3a8c6a1929e8599103e944af9dc6a9a40c3；未替換正在執行的助手。
- 需要對方做什麼：設計B 下次在 Windows 補跑 test_cloudflare_reload、test_windows_focus、test_requeue_background。
- 狀態：待審

### H-065 ｜ 2026-12-05 ｜ 寄件：製作A → 收件：設計B
- 類型：交付
- 任務：T-023（本人同意後實作）
- 引用：H-064
- 內容：
  - 本人回報輪到畫面離箱要按兩次。events-A 顯示兩種原因：00:10 為 1.5.47 舊的「頁面已變更」（1.5.48 已修）；23:57 為按下時網頁正在重新載入，READ_DETAIL 讀 document.body 為 null 而報錯。
  - READ_DETAIL 在沒有 body 時回 loading，read_detail 將其視為讀取錯誤（其他呼叫者維持原本錯誤處理）。離箱改用 read_loaded_detail：先等 domcontentloaded，讀不到每秒重試、最多 5 次，畫面完整後才決定點哪個按鈕；一直載入就不點任何按鈕並提示。
  - 「輪到確認後已不是同一箱」錯誤附上前後網址的路徑與參數名稱及 pid／lbdid 是否相同，不記錄參數值。
  - 版本 1.5.50。新增 3 項測試通過；全套 110 項，失敗 7 項與基線相同。
  - 本人已在電腦執行 build.bat：Desktop\kuji-desk\build-1.5.50\KujiDesk-share-v1.5.50\KujiDesk.exe，58,621,859 bytes，SHA-256 ff76e1e2016bfdfea0cfd55f88a67defe757f10c3ad5cb3a1d6516a16aeb3d71。尚待本人在無隊伍時換上並驗收；驗收前不合併 main。
- 改動檔案：source/details.py、source/manager.py、source/native_ui.py、source/test_requeue_background.py、SOURCE-SHA256.json、HANDOFF.md
- 狀態：待審

### H-066 ｜ 2026-12-05 03:30 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：交付
- 任務：T-024（本人同意後實作）
- 引用：H-064、H-065
- 內容：
  - 依據：本人在 1.5.50 實測，製作A 只讀 events-*.jsonl、job-*.json 與 B 專用 Chrome 的頁面文字（CDP 唯讀，未點擊）。A 箱 1160 輪到後離箱一次成功；B 出現兩個問題：
    1. 02:45:22 已記錄輪到，02:45:34 按離箱時輪到提示與購入入口都未顯示、被遮住的舊 lbExitQueue 仍可見，程式走了排隊退出入口，網站送回原箱頁（H-062 的提示正確觸發，未重送）。
    2. 02:55 Cloudflare 自動重整後約 20 秒仍見驗證文字即暫停並通知；事後讀頁已無驗證文字與 challenge iframe，但助手一直停在暫停。無法分辨是網站檢查較慢或本人手動通過。
  - 修正 1：本人按離箱時若 phase 為 ready 且仍是同 pid／lbdid 的箱頁，一律不走 lbExitQueue；輪到訊號未出現就每秒重讀、最多 10 次，等到才走購入取消；等不到則不點任何按鈕並提示。自動接續（售完重排）在輪到時仍一律停手。
  - 修正 2：Cloudflare 重整後最多等約 60 秒才改為暫停＋通知；通知後另讀頁 5 分鐘（每 5 秒、只讀 body 文字、不點不重整），驗證消失就接續一次（排隊→inspect_current，找箱→start）。本人已自行動作（note 改變或解除暫停）即停止；接續失敗維持暫停且不再發第二則通知（cloudflare_event_key 不變）。5 分鐘內第二次出現仍不重整、直接通知，之後同樣讀頁。輪到與訂單頁不在此範圍。cloudflare_task 結束時只清除自己，避免覆蓋接續中新建的任務。
  - 版本 1.5.51。CLOUDFLARE_NOTICE 字串抽成 manager.CLOUDFLARE_PAUSE_NOTE，仍須與 notifications.py 一致（已標 shortcut）。
  - 測試（本人同意，Windows 本機 venv）：只跑 test_requeue_background 與 test_cloudflare_reload，33/33 通過（1.3 秒），含新增 5 項；改寫 1 項（5 分鐘內第二次：原斷言最後一則為通知，現因通知後會讀頁接續而改為「不重整、通知恰一次」）。未跑全套。
  - 打包：feature/T-021 工作樹複製到 Desktop\kuji-desk\build-1.5.51\source，46 檔雜湊與 SOURCE-SHA256.json 相符；用既有 venv 執行 build_exe.py --share 成功。KujiDesk-share-v1.5.51\KujiDesk.exe，58,624,439 bytes，SHA-256 97c7baef4004c64dc9c89afd8d5ccd5f591f54de3ab9a240d3ea2d6572a40040。
  - 現況：本機正在執行的是 1.5.50（服務 PID 38672，Runtime KujiDesk-T019），未替換、未重啟、未操作網站或隊伍。
  - 未驗證：實站的「輪到後馬上按離箱」與「Cloudflare 慢通過／通知後自行消失」兩種情境，需換上 1.5.51 後由本人驗收。
- 改動檔案：source/manager.py、source/native_ui.py、source/test_requeue_background.py、source/test_cloudflare_reload.py、SOURCE-SHA256.json、CHANGELOG.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：確認三帳號都沒有在排隊或輪到時，再換上 1.5.51 並驗收；驗收前不合併 main。
  - 設計B：下次可在 Windows 補跑全套回歸。
- 狀態：待審

### H-067 ｜ 2026-12-05 04:10 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：交付
- 任務：T-004、T-004d（本人同意「改寫並跑全套」）
- 引用：H-002（問題 4）、H-016、H-017、H-036、H-066
- 內容：
  - 首次在 Windows 本機 venv 跑全套：改寫前 115 項，5 項有問題，正是 H-036 列的 5 項過時測試；H-036 第 6 項（需 tkinter）在 Windows 已通過。
  - 只改 source/test_manager.py，程式本體未動；每項保留原驗證目的，只把替身換成現行架構：
    1. test_open_uses_visible_chrome_and_separate_account_profile → test_open_connects_own_account_chrome_without_navigating：改驗 open() 經 connect_account_chrome(playwright, runtime, 帳號) 接管、採用既有分頁且不導覽。帳號專用設定檔路徑與錯誤設定檔拒絕仍由 test_plain_chrome 覆蓋。
    2. test_query_inventory_api_parses_html_and_sets_inventory：由 aiohttp FakeSession 改為 page.evaluate(FETCH_BOX_HTML) 回傳 HTML；個人順位改由 api_wait_count 取得，不再從該 HTML 斷言。
    3. test_soldout_resume_runs_once_and_respects_switch：schedule_soldout_resume 已併入 query_inventory_api，改為查到 0 枚兩次只離箱一次、關閉開關後不再觸發。
    4. test_gate_without_pid_adopts_product_after_entry：入場限制改經 wait_entry_tabs（五分頁），替身改掛該函式，並斷言不走 wait_temporary_page。
    5. test_login_only_reuses_window_when_control_resumes：改以替身取代 connect_account_chrome；改驗不導覽既有分頁、登入模式不覆寫已存任務設定，其餘（各操作 400、resume 後可開始）不變。
  - 安全發現：第 1、5 項改寫前會呼叫真實 connect_account_chrome，會探測 19231～19233，未監聽時會啟動真實 Chrome。本輪基線執行時三埠都由本人 Chrome 占用，所以沒有啟動任何 Chrome，只在替身 playwright 上報錯；事後核對沒有新的 Chrome 程序，active-runtime.json 也沒被測試改動。改寫後全套已沒有測試會碰到真實 Chrome 連線。
  - 結果：Windows 全套 115/115 通過（4.7 秒）。這是本專案第一次全套回歸全數通過，但只代表離線替身測試通過，不代表實站流程已驗證。
  - SOURCE-SHA256.json 已重算（46 檔相符）。版本不變（1.5.51）。只改測試、不影響 EXE，所以不重新打包。
  - H-002 問題 5 仍待實站：五分頁入場要等網站實際限制入場才能驗證；其他電腦首次使用尚無任何紀錄；Cloudflare 今晚已在實站觸發多次。
- 改動檔案：source/test_manager.py、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定是否 commit 並推到 feature/T-021（PR #6）；審查 PR #6。
- 狀態：待審

### H-068 ｜ 2026-12-05 14:30 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：指派
- 任務：T-025（製作A）、T-026（設計B）
- 內容：
  - 本人要求可在手機操作助手，評估遠端桌面、家用 Wi-Fi 網頁面板、Tailscale、Discord Bot 四案後，本人決定「先試 Discord Bot，不行再改家用 Wi-Fi 面板」。
  - 限制（已告知本人）：手機只能遙控助手；輪到後的網站操作、Cloudflare 驗證、抽籤付款仍在電腦的 Chrome 由本人處理。
  - T-025（製作A）做法：通知程序（notifications.py）以 aiohttp 對 Discord Gateway 建立主動連線（不需公開網址、不新增套件），由 Bot 在指定頻道維護一則控制訊息，每帳號一列按鈕：重新查看、開始監看、停止、離箱（需再按一次確認）。按鈕只接受本人 Discord 使用者 ID 與指定頻道；動作經本機 API 執行，並在事件紀錄標記來自 Discord；manager.py 只接受這四種 Discord 來源操作。Host／Origin 檢查不變。Bot 權杖只存 Runtime 的 discord.json，不進 git、不打包。
  - 「不行」的判準：Gateway 在本人網路常斷線或重連失敗，或按鈕到執行延遲太長，就改做家用 Wi-Fi 面板（方案 B）。
  - T-026（設計B）：只寫 /design/T-026-discord-remote.md，不改 source/**，不寫正式文案（用 [TEXT: 說明] 佔位）。分支 design/T-026，開 PR 交製作A。內容見下方 prompt。製作A 實作先用暫定版面，收到規格後再對齊。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：在 Discord Developer Portal 自行建立應用程式與 Bot、取得 Bot 權杖、邀請 Bot 進伺服器（只需傳送訊息權限），並準備控制頻道 ID 與自己的使用者 ID。
  - 設計B：執行 T-026。
- 狀態：進行中

### H-069 ｜ 2026-12-05 16:00 ｜ 寄件：製作A → 收件：人類
- 類型：狀態更新
- 任務：T-025
- 內容：
  - 新增 source/discord_bot.py：通知程序內以 aiohttp 連 Discord Gateway v10（intents 0，主動連線、不需公開網址、不新增套件），維護一則控制訊息（每帳號一列四鈕＋「更新狀態」），按鈕啟用與否完全照主視窗的 canInspect／canStart／canStop／canRequeue。
  - 權限：只接受 bot_owner_id 本人且在 bot_channel_id 頻道的點擊，其他人收到僅自己可見的拒絕。離箱先回確認訊息，60 秒內一次性確認碼；取消、過期、重複使用都不送出。
  - 執行：經本機 API（127.0.0.1:18766、同一個 Bearer）送 action，附 source:'discord'；開始監看沿用帳號已存設定與主視窗相同的 detected_product_url 規則。
  - manager.py：source 為 discord 時只接受 inspect／start／stop／requeue，其他一律 400；接受時記事件「收到 Discord 遙控：…」。新增每 30 秒呼叫 spawn_notifier（已在跑時因鎖而不重複）。版本 1.5.52。
  - notifications.py：Webhook 處理不變；只開遙控時也輪詢 /api/state；發現服務版本與自身不同就自行結束（1.5.52 起才有；目前執行中的 1.5.43 舊通知程序沒有這段，換新服務時要停掉一次，否則它占著鎖、新的 Bot 不會啟動）。例外訊息一律不外露（避免帶出權杖）。
  - native_ui.py：Discord 設定視窗加「手機遙控（Discord Bot）」區（權杖遮蔽、頻道 ID、使用者 ID、狀態列），儲存改為合併既有鍵值。UI 1.5.52。
  - 新增 source/test_discord_bot.py（離線，假 Discord／假本機 API）。經本人同意後執行：新測試 13/13，Windows 全套 128/128 通過（約 4.7 秒）。輸出中的 RuntimeWarning 來自既有測試的替身，不是失敗。只代表離線通過。
  - SOURCE-SHA256.json 已重算（48 檔）。所有改動檔維持 CRLF。
  - 未驗證：實際 Discord 連線、手機按鈕延遲、Windows 上的 Gateway 斷線重連，都要本人建立 Bot 後實測。設計B 的 T-026 規格到後再對齊版面文字。
- 改動檔案：source/discord_bot.py（新）、source/test_discord_bot.py（新）、source/notifications.py、source/manager.py、source/native_ui.py、SOURCE-SHA256.json、CHANGELOG.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定 commit／推送、打包 1.5.52；換新服務時同意由製作A 停掉舊 1.5.43 通知程序（只停通知程序，不碰 Chrome 與服務）。
- 狀態：待審

### H-070 ｜ 2026-12-05 14:37 ｜ 寄件：設計B → 收件：製作A
- 類型：狀態更新
- 任務：T-026
- 引用：H-068、H-069
- 內容：
  - 依本人指派開始 Discord 手機遙控介面規格。從 feature/T-021 建立 design/T-026，靜態核對製作A 的本機暫定版。
- 改動檔案：
  - HANDOFF.md（追加本紀錄及更新 T-026 看板列）
- 狀態：進行中

### H-071 ｜ 2026-12-05 14:42 ｜ 寄件：設計B → 收件：製作A
- 類型：交付
- 任務：T-026
- 引用：H-068、H-069、H-070
- 內容：
  - 規格已提交至 design/T-026（e74b538），PR #7 的 base 是 feature/T-021。https://github.com/eason66225/kuji-desk-v1.5.13/pull/7
  - 規格涵蓋控制訊息與時間、按鈕可用性、60 秒一次性離箱確認、各類失敗回覆、Discord 連線／背景服務異常、設定視窗及窄螢幕限制。正式文案均保留佔位。
  - 只做規格及原始碼的靜態核對。未執行測試、打包、Discord 或 Tk 實機驗收。手機字體縮放與 Discord 重連顯示待實機確認。
- 改動檔案：
  - design/T-026-discord-remote.md（PR 唯一檔案）
  - HANDOFF.md（本機追加 H-070、H-071 及更新 T-026 看板列）
- 需要對方做什麼：
  - 製作A：審查 PR #7，整合時確認暫定版可區分 Gateway 已連線與訊息可用，並處理舊快照及一次性確認。請由製作A 協調文案佔位填寫。
- 狀態：待審

### H-072 ｜ 2026-12-05 14:50 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-025
- 內容：
  - 依本人指示，以 commit ae81a22 打包 1.5.52 分享版（build_exe.py --share，venv Python）。
  - 輸出：桌面 kuji-desk\build-1.5.52\KujiDesk-share-v1.5.52\KujiDesk.exe，58,641,662 bytes，SHA-256 71c67c437c48c54c7c630f50bf9bc727f36d6492b4197edc742e77be7af02833。
  - 核對：PYZ 內含 discord_bot 與 notifications，warn 檔沒有 discord_bot 缺漏。
  - 未換上、未啟動；沒有碰執行中的服務、通知程序、Chrome 或隊伍。
  - 套用（本人指示「Switch anyway」，A、C 排隊中仍換）：先關 1.5.51 主視窗，經 API 停服務，再停 1.5.51 通知程序（55576、82732）；三個 Chrome（19231～19233）與分頁都保留。新增桌面捷徑「一番賞助手 v1.5.52 手機遙控版」（--runtime KujiDesk-T019）並啟動。服務回報 1.5.52，新通知程序已接手。三帳號以「開啟」接管原分頁（不導覽）後，A、C 按重新查看：A 前方 9 人、C 前方 16 人，與換版前相同，隊伍未中斷。B 原為監看中，待本人按開始監看。舊 KujiDesk Runtime 的 1.5.36 通知程序未動。
  - 本人隨後建立 Bot 並在 1.5.52 實測：控制訊息正常出現（見 H-073）。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：B 按開始監看。
- 狀態：完成

### H-073 ｜ 2026-12-05 15:20 ｜ 寄件：製作A → 收件：人類、設計B
- 類型：狀態更新
- 任務：T-025、T-026
- 內容：
  - 本人實測 1.5.52：Bot 邀請成功，控制訊息正常出現；本人反映版面太亂，並要求加「查詢配率」按鈕與叫出遙控的指令。
  - 版面（本人選定）：每帳號一張 embed 卡片（主視窗同色），標題「代號 · 名稱」，內文階段、箱號／前方／剩餘、備註小字；按鈕改為「A 查看」等短標籤，只顯示可按的。名稱與備註跳脫 Markdown。設計B 規格（H-071）建議停用鈕保留灰色，本人選擇隱藏，以本人決定為準；其餘規格待整合。
  - 配率：按鈕在 canRefresh 或已有獎項資料時出現；canRefresh 時經本機 API 送 api_inventory（與主視窗重新讀取籤數相同、只讀 fetch、不點網站），manager 的 Discord 白名單加入 api_inventory。回覆僅自己可見：各賞剩餘／原始、機率＝剩餘÷總剩餘；讀不到時用上次資料並註明。
  - /遙控 指令（英文 remote，zh-TW 名稱「遙控」）：每次連線 READY 後以 PUT 註冊全域指令；只限本人在控制頻道，重新貼出控制訊息後刪除舊訊息。
  - 版本 1.5.53，SOURCE-SHA256.json 已重算，CRLF 維持。新增或改寫 4 項測試。首次執行 16/16 通過，但記錄到 /遙控 註冊任務的未處理例外（替身 session 無 request）；改為註冊失敗只回報狀態、不拋出，測試改驗 READY 後註冊一次。重跑：Discord 16/16、Windows 全套 131/131 通過，只代表離線通過。
  - 未驗證：Discord 實際呈現（embed 小字 -#、指令中文名稱）、/遙控 註冊是否需要重新邀請。
- 改動檔案：source/discord_bot.py、source/test_discord_bot.py、source/manager.py、source/native_ui.py、SOURCE-SHA256.json、CHANGELOG.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定 commit／推送、打包並換上 1.5.53。
- 狀態：待審

### H-074 ｜ 2026-12-05 15:10 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-025
- 內容：
  - 依本人指示，commit c994633 推送 feature/T-021 後打包 1.5.53 分享版（build_exe.py --share，venv Python）。
  - 輸出：桌面 kuji-desk\build-1.5.53\KujiDesk-share-v1.5.53\KujiDesk.exe，58,644,878 bytes，SHA-256 741c6d52f5e846d8f5ae1b0f62f32ef2746ceeb2668250db906d31dbad3ba308。
  - 核對：PYZ 內含 discord_bot，warn 檔無 discord_bot 缺漏。
  - 套用（本人指示「現在換」，A、C 排隊中、B 監看中）：關 1.5.52 主視窗、經 API 停服務，Chrome 三埠與分頁保留；新增桌面捷徑「一番賞助手 v1.5.53 手機遙控版」並啟動，服務回報 1.5.53。三帳號以「開啟」接管原分頁後，A、C 重新查看：A 前方 7 人、C 前方 14 人，與換版前相同；B 以已存設定與自動抓取網址開始監看（基準 BOX-01288）。
  - 版本自行結束首次實證：1.5.52 通知程序看到 1.5.53 服務後自行結束，未手動停止；1.5.53 通知程序由服務補啟動，discord-status 顯示 Bot 已連線。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：在手機實測卡片版面、配率、/遙控。
- 狀態：待審

### H-075 ｜ 2026-12-05 15:30 ｜ 寄件：製作A → 收件：人類
- 類型：狀態更新
- 任務：T-025
- 內容：
  - 依本人要求移除控制訊息標題的 🎛️；其餘表情（🔄 更新、📊 配率、⏳／✅／⚠️ 回覆）保留。版本 1.5.54，未打包、未換上（執行中仍為 1.5.53）。
  - 依本人要求新增 source/DISCORD_REMOTE.md，整理 Discord Bot 與家裡程式的連通方案：架構圖、選案理由、元件、各流程、安全邊界、設定、錯誤處理、驗證範圍與方案 B。
  - SOURCE-SHA256.json 已重算（49 檔，新增 DISCORD_REMOTE.md）。只改一個字串，測試未重跑（既有測試沒有比對該表情）。
- 改動檔案：source/discord_bot.py、source/manager.py、source/native_ui.py、source/DISCORD_REMOTE.md（新）、SOURCE-SHA256.json、CHANGELOG.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定 commit／打包 1.5.54 的時機。
- 狀態：待審

### H-076 ｜ 2026-12-05 15:40 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-025
- 內容：
  - 依本人指示，commit 321f8db 推送 feature/T-021 後打包 1.5.54 分享版（build_exe.py --share，venv Python）。
  - 輸出：桌面 kuji-desk\build-1.5.54\KujiDesk-share-v1.5.54\KujiDesk.exe，58,646,370 bytes，SHA-256 c107fea5bbe1c5f6e858216ebb154e6c8a3f6bbf05ec23556035949e2af1374a。
  - 核對：PYZ 內含 discord_bot，warn 檔無 discord_bot 缺漏。
  - 套用（本人指示「Switch now」，A、B 排隊中、C 監看中）：同 H-074 程序，Chrome 與分頁保留；新增捷徑「一番賞助手 v1.5.54 手機遙控版」並啟動，服務回報 1.5.54。A、B 重新查看：換版前皆前方 9 人，接續當下皆讀到 10 人，約一分鐘後 A 9 人、B 8 人，隊伍持續前進；C 以已存設定開始監看（基準 BOX-01296）。1.5.53 通知程序自行結束，1.5.54 通知程序接手，Bot 已連線。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：在手機確認標題已無 🎛️。
- 狀態：完成

### H-077 ｜ 2026-12-05 15:50 ｜ 寄件：製作A → 收件：人類、寫手C
- 類型：指派
- 任務：T-025（製作A）、T-027（寫手C）
- 內容：
  - 本人詢問分享給別人時是否要自己建 Bot。結論：是，每人一隻。共用權杖等於交出 Bot 控制權；同一權杖兩台電腦同時連線會搶同一個點擊，互相回「沒有權限」。分享包不含任何人的權杖或頻道設定（都在 Runtime）。
  - 本人同意兩項減輕負擔的做法：
    1. T-025（製作A，已完成程式、未打包）：Discord 設定的遙控區新增「🔗 產生邀請網址」。由權杖第一段解出 Bot ID（現行 Discord 應用程式的 Bot ID 即應用程式 ID），組出 `https://discord.com/oauth2/authorize?client_id=<ID>&scope=bot&permissions=3072`，複製到剪貼簿並開瀏覽器。權杖格式不對就提示，不送出任何請求。視窗高 950。版本 1.5.55。新增 1 項測試（結果見 H-078）。
    2. T-027（寫手C）：寫給分享對象的設定教學 /content/T-027-discord-bot-setup.md。內容見下方 prompt。
  - 教學需涵蓋本人實際卡住的點：OAuth2 頁的「公開用戶端」不用改；「需要 OAuth2 代碼授權」在 Bot 頁、要關閉；邀請網址要用電腦瀏覽器開；沒有「管理伺服器」權限時選單看不到伺服器。
- 改動檔案：source/discord_bot.py、source/native_ui.py、source/manager.py、source/test_discord_bot.py、SOURCE-SHA256.json、CHANGELOG.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行測試；決定 commit／打包 1.5.55；教學截圖由你提供或之後再補。
  - 寫手C：執行 T-027。
- 狀態：進行中

### H-078 ｜ 2026-12-05 16:05 ｜ 寄件：製作A → 收件：人類
- 類型：狀態更新
- 任務：T-025
- 內容：
  - 本人回報（1.5.54 實站）：輸入 /遙控 後頻道出現兩則控制訊息。
  - 根因：summon 先把 message_id 清空再 POST；POST 進行中，通知程序每秒一次的 update_status 看到 message_id 為空也 POST，結果新貼兩則，只追蹤其中一則，另一則成為孤兒。
  - 修正：DiscordBot 加 publish_lock；update_status 與 summon 全程持鎖，控制訊息同一時間只會有一個貼出或編輯。新增回歸測試（summon 與兩次 update_status 同時跑，只允許 1 次 POST、1 次 DELETE）。
  - 已出現的那則多餘訊息程式不會追蹤，需本人手動刪除（伺服器擁有者可刪 Bot 訊息）。
  - 併入 1.5.55（未打包）。SOURCE-SHA256.json 已重算。經本人同意執行：Discord 18/18（含 H-077 邀請網址與本則回歸）、Windows 全套 133/133 通過，只代表離線通過。
- 改動檔案：source/discord_bot.py、source/test_discord_bot.py、SOURCE-SHA256.json、CHANGELOG.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定 commit／打包並換上 1.5.55；手動刪除多出的那則控制訊息。
- 狀態：待審

### H-079 ｜ 2026-12-05 16:30 ｜ 寄件：製作A → 收件：人類、寫手C
- 類型：狀態更新
- 任務：T-025（後續）
- 內容：
  - 本人要求「預設都是開始監看，不自動暫停，暫停只有我手動」。列出自動停止來源後，本人勾選四項全部修改：
    1. 重開／換版：Account 新增 resume_mode（'watch'／'queue'），由日誌 phase 推得並寫入日誌 resume 欄。Manager.reattach_loop 每 30 秒檢查：帳號要接續、沒有分頁、Chrome 偵錯埠有在聽（plain_chrome.chrome_listening，只探測不啟動）才呼叫 Account.reattach：open（接管既有分頁、不導覽）→ inspect_current（只讀）→ 原本監看且回到 idle 才 start。stop、reset、任何成功的 open 清除 resume_mode。失敗同一原因只記一次事件。登入模式不接續。
    2. Chrome CDP 斷線：on_browser_disconnected 依當下 phase 記下 resume_mode，由上述迴圈接回。Chrome 被關掉不會自動開。
    3. Cloudflare：通知後的觀察不再限 60×5 秒，持續到驗證消失、本人操作或服務關閉；接續失敗在鎖外等 60 秒再試（不擋本人按鈕）。仍不點任何東西；輪到／訂單頁照舊不建立觀察。
    4. 售完：validate_config 的 autoResumeSoldOut 固定 True，manager 不再讀此設定，主視窗移除勾選項（其餘兩個勾選上移一列）。test_manager 原「respects_switch」改為「ignores_old_switch」。
  - 本人另要求移除主視窗上方「設定／工具」選單列：所有項目都已有按鈕（DC 設定、儲存、執行紀錄、開關服務、重啟服務），F5 綁定保留。
  - 新增 source/test_auto_resume.py（9 項）；更新 source/使用說明.md。SOURCE-SHA256.json 已重算（50 檔）。併入 1.5.55，未打包。
  - 經本人同意執行：test_auto_resume 9/9 通過；但全套第一次在 300 秒逾時卡住（已停止，無殘留程序）。原因：test_cloudflare_reload 的 detect() 會等 Cloudflare 觀察任務自己結束，觀察不再限時後，驗證一直不消失的測試就永遠等下去（程式行為符合本次需求，是測試假設過時）。改為 detect() 先讓任務跑到穩定、仍未結束就取消。重跑（每次限 120 秒）：Cloudflare＋自動接續 20/20、Windows 全套 142/142 通過（13 秒），只代表離線通過。
  - 仍會自動停止、本輪未改（需本人決定）：列表連續 1 小時讀不到任何箱子；列表內容無法辨識（「未讀到箱子…監看已停止」）。
- 改動檔案：source/manager.py、source/plain_chrome.py、source/native_ui.py、source/test_manager.py、source/test_cloudflare_reload.py、source/test_auto_resume.py（新）、source/使用說明.md、SOURCE-SHA256.json、CHANGELOG.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定上述兩項是否也改；決定 commit／打包 1.5.55。
  - 寫手C：content/ui-strings.md 與 content/使用說明-改寫版.md 的「箱子售完後自動找新箱」勾選項已移除，下次改寫時同步。
- 狀態：進行中

### H-080 ｜ 2026-12-05 16:20 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-025
- 內容：
  - 依本人指示，commit fdd1646 推送 feature/T-021 後打包 1.5.55 分享版（build_exe.py --share，venv Python）。
  - 輸出：桌面 kuji-desk\build-1.5.55\KujiDesk-share-v1.5.55\KujiDesk.exe，58,647,905 bytes，SHA-256 d9abb473d67e1f86ac70bcf143fbe77cbd7498d3242fe82862c53d4e2ca2fa8b。
  - 核對：PYZ 內含 discord_bot、plain_chrome，warn 檔無缺漏。
  - 套用（本人指示「Switch now」，A 排隊前方 31、B 排隊前方 10、C 監看）：關 1.5.54 主視窗、經 API 停服務，Chrome 三埠與分頁保留；舊日誌 A、B=waiting、C=watching。新增捷徑「一番賞助手 v1.5.55 自動接續版」並啟動，服務約 12 秒回報 1.5.55。
  - 自動接回首次實站驗證：製作A 未做任何開啟／重新查看／開始，服務起來約 2 秒內三帳號皆由 reattach_loop 接回（事件「已自動接回專用 Chrome 並接續…」）。B 接續前方 11→10；C 回到列表並重新監看（基準 BOX-01306）；A 第一次順位查詢未取得有效資料（暫顯示空白，事件「順位查詢暫未取得有效資料，保留上次數值」），隨後讀到 32→31 人，與換版前相同。1.5.54 通知程序自行結束，1.5.55 通知程序接手，Bot 已連線。
  - 仍未實站驗證：Chrome CDP 斷線後自動重連、Cloudflare 長時間等待後接續。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 無。本人決定「列表 1 小時無箱」與「列表無法辨識」兩種自動停止維持原樣（通常代表網站異常或登出，不改成重試）。
- 狀態：完成

### H-081 ｜ 2026-12-05 19:10 ｜ 寄件：製作A → 收件：人類
- 類型：修正
- 任務：T-025
- 內容：
  - 本人回報：帳號 A 無法從 Discord 接續排隊。查 events-A 與 /api/state：
    - 18:41:52 Discord 離箱，點網站退出入口逾時 8 秒（本輪未改）；18:42:40 網站仍回到選箱列表。
    - 同一秒內「已確認返回同商品選箱列表，自動重新監看」與「開始監看新 70 枚箱」各出現 6 次：多個殘留觀察流程各自呼叫 start()，而 start() 在設定 watching 前有 await，6 個都通過了階段檢查，產生 6 個 hunt。
    - 18:45:18 BOX-01344（70 枚）出現，3 個以上 hunt 同時開箱頁，出現 ERR_ABORTED、Execution context was destroyed，排隊按鈕一次都沒按到，A 停在 1344 箱頁、未入隊。
    - 18:49～18:50 Discord「開始」兩次失敗：Chrome 在箱頁，start() 對箱頁做 parse_boxes 讀不到箱子；主視窗有「返回選箱列表」，Discord 沒有。
  - 本人同意修改兩處（1.5.56）：
    - start() 改單一進行（self.starting）；同時第二次呼叫直接拒絕。reconcile_queue_page 在列表分支若不是目前的觀察任務（或已有 start 進行中）就直接結束，不清狀態、不再啟動。
    - start() 在箱頁且未在隊伍（無退出鈕、無順位、未輪到）時，先回設定的選箱列表再取基準；若原箱同商品且仍是滿箱，基準設為該箱前一號，讓監看可以排它。在隊伍中則拒絕，不離開。
  - 新增測試 4 項於 source/test_auto_resume.py（SingleStartTests）。經本人同意執行（venv Python，每次限 120 秒）：test_auto_resume 13/13、Windows 全套 146/146 通過（14 秒），只代表離線通過；輸出有 test_manager 假物件未 await 的 RuntimeWarning，非失敗。
  - SOURCE-SHA256.json 已重算。未 commit、未打包。目前 1.5.55 服務照常運作，未動任何帳號。
- 改動檔案：source/manager.py、source/native_ui.py（版本號）、source/test_auto_resume.py、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定 commit。BOX-01344 是否手動排由本人決定。
- 狀態：完成（打包與換版見 H-082）

### H-082 ｜ 2026-12-05 19:05 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-025
- 內容：
  - 依本人指示「打包並啟用」：未 commit，以工作區打包 1.5.56 分享版（build_exe.py --share，venv Python）。
  - 輸出：桌面 kuji-desk\build-1.5.56\KujiDesk-share-v1.5.56\KujiDesk.exe，58,650,726 bytes，SHA-256 fc53515886a9c01fb3de96a40084c345b386833bc48a7731888ee771f44cfd8d。PYZ 內含 manager、discord_bot、plain_chrome；warn 檔只有既有的平台性缺漏。
  - 換版前：A 待命（停在 BOX-01344 箱頁）、B 監看、C 排 BOX-01344 前方 12。
  - 1.5.55 主視窗關閉時跳出「正在排隊，確定關閉？」對話框，改經 API 停服務、再結束舊主視窗程序；Chrome 三埠保留。建立捷徑「一番賞助手 v1.5.56 單一監看修正版」並啟動，服務回報 1.5.56，舊通知程序自行結束，新 Bot 已連線。
  - **換版中斷了 B**：B 在 19:00:15 剛發現 BOX-01354 並在載入箱頁，停服務時被中止（未按排隊）。新服務自動接回後 B 停在 1354 箱頁、待命。製作A 立刻對 B 送「開始」：這正是 1.5.56 第 2 項修正的情況，實站結果——自動回列表、基準設為 BOX-01353，19:01:45 單次點擊排入 1354，前方 71 人。延誤約 90 秒。教訓：換版前應確認沒有帳號處於「發現新箱／開箱中」，B 在監看時應等待或先問本人。
  - C 自動接回，仍為 1344 前方 12。A 換版前為待命、無接續紀錄，所以沒有自動接回（顯示未開啟）；製作A 以「開啟」接回 A 的原分頁（不換頁），A 現為待命、停在 1344 箱頁。
  - 實站驗證：在未排隊箱頁按開始可回列表並排入原箱（B）。未實站驗證：多個觀察流程同時回列表時只啟動一個監看。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：決定 commit；A 是否開始監看由本人決定（1344 已非滿箱，A 開始後會等下一個新箱）。
- 狀態：完成

### H-083 ｜ 2026-12-05 19:40 ｜ 寄件：製作A → 收件：人類
- 類型：修正
- 任務：T-025
- 內容：
  - 本人回報兩件事：DC 收到 Cloudflare 驗證通知，但到 Chrome 已看不到驗證；「切回視窗」不會照「點一下出現、再點一下縮小」循環。
  - Cloudflare：今日紀錄從「要求真人驗證」到「畫面消失」為 10、20、22、70、226 秒；短的多半自己通過。通知程序改為同一次驗證持續 CLOUDFLARE_NOTIFY_SECONDS（本人指定 20 秒）才送 DC；中途消失不送；同一次仍只送一次。本機彈窗未改，仍立即。
  - 切回視窗：原邏輯要「這次點擊剛把助手帶到前面」且「Chrome 在助手正下方」才縮小，並排或中間夾視窗時永遠只叫出。改為主視窗記住此按鈕上次叫出的 Chrome 視窗：同一視窗且未縮小就縮小，其他情況（已縮小、尚未用按鈕叫出、Chrome 換了視窗）一律叫出。移除 windows_focus 的 window_below、should_minimize、is_cloaked 與主視窗的 activated_at。
  - 測試：test_notifications 新增 1 項（20 秒門檻）；test_windows_focus 改為 is_minimized 1 項與按鈕循環 2 項（移除舊 Z 順序 2 項）。本人指示「直接測試打包換版」：Windows 全套 148/148 通過（14 秒），只代表離線通過。
  - 版本 1.5.57；SOURCE-SHA256.json 已重算。1.5.56 的改動與本次一起尚未 commit。
- 改動檔案：source/notifications.py、source/windows_focus.py、source/native_ui.py、source/manager.py（版本號）、source/test_notifications.py、source/test_windows_focus.py、source/使用說明.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：實際按幾次「切回視窗」確認循環；下次遇到 Cloudflare 時確認 20 秒門檻是否合適。
- 狀態：完成（打包換版見 H-084）

### H-084 ｜ 2026-12-05 19:50 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-025
- 內容：
  - 依本人指示，未 commit，以工作區打包 1.5.57 分享版。輸出：桌面 kuji-desk\build-1.5.57\KujiDesk-share-v1.5.57\KujiDesk.exe，58,649,646 bytes，SHA-256 9e617738365f5a4330e4231cad6680615407ff88aa7abae6f71dc65ef45ea87a；PYZ 內含 manager、notifications、windows_focus、discord_bot。
  - 換版前先確認：A 排 BOX-01357 前方 21、B 排 1354 前方 58、C 排 1344 前方 8，沒有帳號在監看或開箱中（記取 H-082 中斷 B 的教訓）。
  - 經 API 停 1.5.56 服務、結束舊主視窗；Chrome 三埠保留。新增捷徑「一番賞助手 v1.5.57 視窗切換修正版」並啟動。服務回報 1.5.57，三帳號自動接回：A 前方 20、B 56、C 2，隊伍未中斷；新通知程序與 Bot 已連線。
  - 未實站驗證：「切回視窗」輪流循環、Cloudflare 20 秒門檻。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：實測切回視窗；決定 commit（1.5.56＋1.5.57）。
- 狀態：完成

### H-085 ｜ 2026-12-05 20:10 ｜ 寄件：製作A → 收件：人類
- 類型：修正
- 任務：T-025
- 內容：
  - 本人要求：Discord 新增「重整」按鈕；回報「切回視窗」仍要按兩次。
  - 重整：新增本機 API 動作 `reload`（只呼叫 refresh_inventory，即主視窗的 F5 整頁重新整理，不點網站按鈕），列入 Discord 白名單（事件「收到 Discord 遙控：重整頁面」）。按鈕只在 canRefresh 且頁面是箱頁時顯示；每列最多 5 顆。原「🔄 更新」不變，仍只重畫面板。
  - 切回視窗：1.5.57 的固定輪流在「叫出 Chrome → 點回助手（助手蓋住 Chrome）→ 再按」時會先縮小一個看不到的視窗，所以要按兩次。改為看實際可見性：Chrome 未縮小，且（點擊前一刻正在用 Chrome，或沒有任何視窗擋住它，包括助手）才縮小；否則叫出。主視窗每 200 ms 記錄最後一個非助手的前景視窗；遮擋判斷用 DWM 實際外框（貼邊並排不算重疊），略過工具視窗、透明、縮小、其他桌面與 Chrome 自身視窗。
  - 測試：test_discord_bot 新增 2 項；test_windows_focus 改為遮擋判斷、縮小判斷、按鈕 2 項。自動模式先擋下未經同意的執行；本人隨後指示「直接改完測試打包」：Discord＋視窗 29/29、Windows 全套 151/151 通過（14 秒），只代表離線通過。
  - 打包 1.5.58 分享版（未 commit）：桌面 kuji-desk\build-1.5.58\KujiDesk-share-v1.5.58\KujiDesk.exe，58,651,878 bytes，SHA-256 ef7c6af6b659959af0111e2dc80244b0b8ec302c57cc635ca7c4b7d20dd58706；PYZ 內含 manager、notifications、windows_focus、discord_bot。**尚未換版**，目前仍跑 1.5.57。
  - 版本 1.5.58；SOURCE-SHA256.json 已重算。未 commit、未打包。
- 改動檔案：source/discord_bot.py、source/manager.py、source/windows_focus.py、source/native_ui.py、source/test_discord_bot.py、source/test_windows_focus.py、source/DISCORD_REMOTE.md、source/使用說明.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定何時換版；換版後實測「切回視窗」與 Discord「重整」。
- 狀態：完成（換版見 H-086）

### H-086 ｜ 2026-12-05 20:25 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-025
- 內容：
  - 依本人指示「現在換」：換版前確認 A 排 BOX-01357 前方 4、B 排 1354 前方 4、C 排 1344 前方 7，無帳號在監看或開箱中。
  - 經 API 停 1.5.57 服務、結束舊主視窗；Chrome 三埠保留。新增捷徑「一番賞助手 v1.5.58 重整按鈕版」並啟動。服務回報 1.5.58，三帳號自動接回：A 前方 4、B 3、C 7，隊伍未中斷；新通知程序與 Bot 已連線。
  - 未實站驗證：Discord「重整」按鈕、「切回視窗」可見性判斷、Cloudflare 20 秒門檻。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：實測上述三項；決定 commit（1.5.56～1.5.58）。
- 狀態：完成

### H-087 ｜ 2026-12-05 20:45 ｜ 寄件：製作A → 收件：人類
- 類型：修正
- 任務：T-025
- 內容：
  - 本人提供兩段錄影：19:58:45（1.5.58，標題列 v1.5.58）按「切回視窗」只會把 Chrome 叫到前面、從不縮小；19:59:49 示範想要的效果：點工作列上的 Chrome 圖示，一下出現、一下縮小。
  - 根因：帳號已開啟後，卡片按鈕文字變成「切回視窗」，但動作仍是 `open`；act() 只在 `focus` 時走視窗切換，所以送到背景服務的 `open`（對已開啟帳號就是 CDP 置前）。1.5.47 起的切換判斷、1.5.57 與 1.5.58 的修改都沒有被執行到。之前回報「要按兩次」也是這個原因。
  - 修正（1.5.59）：已開啟帳號在 Windows 上按此鈕改走 `focus` 視窗切換，不再呼叫服務的 `open`。判斷改為與工作列相同：Chrome 是點擊前一刻的作用中視窗（主視窗每 200 ms 記錄最後一個非助手前景視窗，或助手剛被這次點擊叫到前面）且未縮小 → 縮小；其他一律叫出。移除 1.5.58 的遮擋判斷（covered、frame、is_cloaked）。
  - 已用現場視窗核對（只讀）：find_account_window 取得的 hwnd 與 GetForegroundWindow 同型別；Tk wm_frame 與前景視窗 hwnd 一致（另開 1 秒透明測試視窗確認）。
  - 測試：test_windows_focus 改為工作列判斷 1 項、按鈕 3 項（含「已開啟帳號按鈕不送 open」）。本人同意後執行：test_windows_focus 9/9、Windows 全套 151/151 通過（15 秒），只代表離線通過。版本 1.5.59；SOURCE-SHA256.json 已重算。未 commit。
  - 打包：桌面 kuji-desk\build-1.5.59\KujiDesk-share-v1.5.59\KujiDesk.exe，58,651,176 bytes，SHA-256 4e6464b10de21c48c6da7b6eb7aa5b8c674d4c108eb3b57bf5fce52add553e75。
  - **暫緩換版**：換版前檢查發現 B 在 20:04:06 進入 Cloudflare 真人驗證暫停，而且前方只剩 1 人（A 前方 4、C 前方 5）。此時重啟服務可能打斷 B 即將輪到的隊伍，所以沒有換版，仍跑 1.5.58。
- 改動檔案：source/windows_focus.py、source/native_ui.py、source/manager.py（版本號）、source/test_windows_focus.py、source/使用說明.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：處理 B 的 Cloudflare 驗證；B 輪到並處理完後告知，再換 1.5.59。
- 狀態：完成（換版見 H-089）

### H-088 ｜ 2026-12-05 21:00 ｜ 寄件：製作A → 收件：人類
- 類型：修正
- 任務：T-025
- 內容：
  - 本人以手機截圖詢問：A、B 在 Cloudflare 驗證時沒有「重整」按鈕；按鈕不要灰色。
  - 原因：重整沿用 canRefresh，而 canRefresh 在 cloudflare_paused 時為假，正好藏起來。灰色是 Discord 的 secondary 樣式（查看、停止、重整）。
  - 修改（併入尚未換上的 1.5.59，版本號不變）：
    - 新增 Account.reload_allowed() 與狀態欄位 canReload：Chrome 在箱頁，且（待命或排隊），或 Cloudflare 暫停而其等待任務仍在跑（代表暫停前是監看或排隊）。輪到（ready）、開箱、送出、離箱中一律否，因為網站禁止在輪到頁重新整理，原 check_cloudflare 也只對監看／排隊自動重整。
    - 服務端 `reload` 先核對 reload_allowed，不符回錯；重整後若仍是 Cloudflare 驗證，不當成錯誤，記事件「已重整頁面，Cloudflare 驗證仍在；通過後會自動接續」，原本的等待任務照常接續。
    - Discord 按鈕改用 canReload；顏色：查看／開始／重整綠、停止／配率／更新藍紫、離箱紅，不再有灰色。
  - 測試：test_discord_bot 重整測試改用 canReload，新增 Cloudflare 暫停仍顯示、無灰色、服務端拒絕與 Cloudflare 仍在的處理、reload_allowed 各階段。本人同意後執行：test_discord_bot 21/21、Windows 全套 152/152 通過（14 秒），只代表離線通過。SOURCE-SHA256.json 已重算。
  - 重新打包 1.5.59（覆蓋 H-087 的舊檔）：桌面 kuji-desk\build-1.5.59\KujiDesk-share-v1.5.59\KujiDesk.exe，58,651,907 bytes，SHA-256 6d75856889f44cccc07f7c8ad06d93349157e28d8494cc3c51f1fab9ec2fc591。尚未換版、尚未建立捷徑。
- 改動檔案：source/manager.py、source/discord_bot.py、source/test_discord_bot.py、source/DISCORD_REMOTE.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：三個帳號安全後告知換版。
- 狀態：完成（換版見 H-089）

### H-089 ｜ 2026-12-05 21:20 ｜ 寄件：製作A → 收件：人類
- 類型：交付
- 任務：T-025
- 內容：
  - 依本人「都好了，換版」：換版前檢查 A 待命、B 與 C 監看（基準 BOX-01378），無開箱、送出、離箱、輪到或離箱處理中。停服務改由腳本在送出前最後一刻再核對一次，有忙碌帳號就中止（本次為安全）。
  - 經 API 停 1.5.58、結束舊主視窗；Chrome 三埠保留。新增捷徑「一番賞助手 v1.5.59 切回視窗修正版」並啟動，服務回報 1.5.59，新通知程序與 Bot 已連線。
  - B、C 自動接回並繼續監看（基準 BOX-01378）。A 換版前為待命、無接續紀錄，未自動接回；製作A 以「開啟」接回 A 原分頁（不換頁），A 待命、停在箱頁。
  - 另見：換版前讀 Chrome 視窗標題時，C 的專用 Chrome 有不只一個主視窗，「切回視窗」對 C 會提示「未找到唯一的 Chrome 主視窗」。
  - 未實站驗證：「切回視窗」工作列式切換、Discord 重整（含 Cloudflare 暫停時）與按鈕新顏色、Cloudflare 20 秒門檻。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：實測上述項目；C 的 Chrome 請關掉多餘的視窗；決定 commit（1.5.56～1.5.59）。
- 狀態：完成

### H-090 ｜ 2026-12-05 21:40 ｜ 寄件：製作A → 收件：人類
- 類型：修正
- 任務：T-025
- 內容：
  - 本人以電腦版截圖回報：遙控卡片排版跑掉（三張卡片寬度不一）；希望遙控訊息一直在頻道最下方，不被新訊息洗上去。
  - 卡片寬度：Discord 嵌入卡片的寬度隨最長一行文字變化。改為每張卡片附同一張 400×1 全透明 PNG（程式內產生，`attachment://kd-width.png`），讓三張卡片寬度一致；每次 POST／PATCH 控制訊息時以 multipart 一起上傳（attachments 只留這一張）。若 Discord 回 400，拿掉圖片重試，面板照常更新。
  - 置底：update_status 每 10 秒 GET 一次頻道，比較 last_message_id 與控制訊息 ID（數字比較；已刪訊息或非數字一律不動）。有較新訊息就在 publish_lock 內貼新面板、刪舊面板（與 /遙控 共用 repost）。不需新增 Bot 權限或 Gateway intents。
  - 另：A 卡片排隊中顯示「箱號 —」，是因為服務接回分頁時只取得箱子 ID、未取得序號，本輪未改。
  - 測試：test_discord_bot 新增 5 項（等寬圖、上傳與退回、置底、已在最下方不動、multipart），兩處既有假 rest 加 files 參數。本人同意後執行：test_discord_bot 26/26、Windows 全套 157/157 通過（15 秒），只代表離線通過。版本 1.5.60；SOURCE-SHA256.json 已重算。未 commit。
  - 打包：桌面 kuji-desk\build-1.5.60\KujiDesk-share-v1.5.60\KujiDesk.exe，58,653,851 bytes，SHA-256 774c99a2588a1383fbce7fd6380750257e394f22b92f511e0d6b2842373ca7cf。
  - 換版：停服務前腳本最後核對 A、B、C 皆為排隊中（無開箱、輪到或離箱處理中），經 API 停 1.5.59、結束舊主視窗，Chrome 三埠保留；新增捷徑「一番賞助手 v1.5.60 遙控置底版」並啟動。服務回報 1.5.60，三帳號自動接回排隊：A 前方 1、B 前方 47（BOX-01379）、C 前方 33（BOX-01379）。通知程序 Bot 已連線、無錯誤，沿用同一則控制訊息。
  - 未實站驗證：Discord 是否接受同一附件被三張卡片引用、編輯時重傳附件的呈現、手機與電腦的實際寬度。
- 改動檔案：source/discord_bot.py、source/test_discord_bot.py、source/manager.py、source/native_ui.py（版本號）、source/DISCORD_REMOTE.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：在手機與電腦確認三張卡片是否等寬、面板是否會自動回到最下方；決定 commit（1.5.56～1.5.60）。
- 狀態：完成（待本人實看）

### H-091 ｜ 2026-12-05 22:30 ｜ 寄件：製作A → 收件：人類
- 類型：重構
- 任務：T-027（拆分瘦身）
- 內容：
  - 依本人「拆開並瘦身，在這之前確認 git 上有備份」：先 commit cee7b11（1.5.56～1.5.60）並推送 feature/T-021，之後才開始拆分。
  - 只搬位置、不改行為。用腳本逐字搬移原始碼，再用 AST 比對 113 個函式、類別與常數，結果和拆分前完全相同（唯一的改動是 parse_boxes 改寫成 kuji_site.parse_boxes，讓測試只需 patch 一個位置）。
  - manager.py 從 2071 行減為 329 行（Manager、本機 API、main）；新增 kuji_site.py（網址、常數、選箱解析，143 行）。Account 拆成 account.py（主體 547 行）加四組：account_cloudflare.py 149、account_queue.py 527、account_inventory.py 202、account_requeue.py 229，最後仍合成同一個 Account。
  - native_ui.py 的 Client 移到 ui_client.py（96 行）；native_ui.py 減為 859 行。VERSION 一併移到 ui_client.py，native_ui 從那裡匯入，所以之後升版要改 manager.py 的 VERSION、ui_client.py 的 VERSION、native_ui.py 的 UI_VERSION 三處。
  - 瘦身：刪除重複和不再使用的 import（manager.py 的 aiohttp 重複、subprocess、html、re 等；native_ui.py 改由 ui_client 使用的七個 import）。
  - manager.py 仍轉出舊名稱，所以 native_ui.py、desktop.py、build_exe.py 和研究工具的 import 不用改。
  - 測試：只修改 patch 的位置（manager.parse_boxes → kuji_site、manager.connect_account_chrome → account、manager.random／manager.time → account.random／account.time），共 11 處，測試內容不變。
  - 驗證：py_compile 全部通過；用 venv Python 匯入 manager、native_ui、ui_client、account，MRO 與舊名稱都正確。**離線全套測試尚未執行**（要先取得本人同意）。
  - 沒有打包、沒有換版；目前跑的 1.5.60 EXE 不受影響。source/ARCHITECTURE.md 的模組表已更新，SOURCE-SHA256.json 已重算（57 個檔案）。未 commit。
  - 這輪沒拆 NativeUI 本體（約 780 行）。
- 改動檔案：source/manager.py、source/native_ui.py、新增 source/kuji_site.py、source/account.py、source/account_cloudflare.py、source/account_queue.py、source/account_inventory.py、source/account_requeue.py、source/ui_client.py；source/test_entry_tabs.py、source/test_manager.py、source/test_requeue_background.py；source/ARCHITECTURE.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行離線全套測試；通過後決定是否 commit 推送。
- 狀態：待審

### H-092 ｜ 2026-12-05 22:45 ｜ 寄件：製作A → 收件：人類
- 類型：測試
- 任務：T-027（拆分瘦身）
- 內容：
  - 依本人「跑全套測試」，用 venv Python 執行離線全套（unittest discover，限時 120 秒）。
  - 第一次：157 項中 2 項失敗、1 項錯誤，原因相同：test_cloudflare_reload 與 test_auto_resume 直接讀 manager.CLOUDFLARE_RELOAD_CHECKS，而 H-091 的 manager.py 沒有轉出這個常數。這是轉出清單漏列，不是行為改變。
  - 修正：manager.py 補轉出 CLOUDFLARE_RELOAD_CHECKS 與 CLOUDFLARE_WATCH_SECONDS。另外檢查所有檔案裡 manager.X 的用法，已沒有缺少的名稱。
  - 第二次：Windows 全套 157/157 通過（14 秒），只代表離線通過，未做實站驗證。
  - SOURCE-SHA256.json 已重算。未 commit、未打包、未換版。
- 改動檔案：source/manager.py、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定是否 commit 推送 T-027。
- 狀態：待審

### H-093 ｜ 2026-12-05 23:20 ｜ 寄件：製作A → 收件：人類
- 類型：測試／分析
- 任務：T-028（屬性測試與不變量）
- 內容：
  - 依本人「先嘗試」（貼上的四項目標：快 100 倍、刪一半程式碼、錯誤轉屬性測試、證明不變量）。快 100 倍沒有指明對象，而且監看間隔是刻意配合網站限制，所以不做；刪一半不切實際，只列候選。主要完成後兩項。
  - 新增 source/INVARIANTS.md：列出 14 條不變量、檢查方式與各自守護的歷史問題。
  - 新增 source/test_properties.py：14 項測試，沒有新增依賴。窮舉的範圍是 reload_allowed 360 組、離箱 60 組、視窗 4 組；隨機的部分用固定種子，每項 400～2000 組。
  - **找到反例 INV-A1b**：排隊中出現 Cloudflare 暫停，接著網站 WebSocket 送來 YourTurn，此時 reload_allowed() 為 True，Discord 可以對輪到頁按重整。這是從程式碼推導出來的，實站是否會發生還沒驗證。測試目前斷言的是錯誤的現狀；修正方式要等本人決定，程式行為未改。
  - 可刪除候選約 166 行（約占主程式 4%）：Manager.browser_disconnected、log_inventory_response、三個研究工具。尚未刪除。
  - **新測試尚未執行**（要先取得本人同意）。SOURCE-SHA256.json 已重算（59 個檔案）。未 commit。
- 改動檔案：新增 source/INVARIANTS.md、source/test_properties.py；SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行 test_properties 與全套測試；決定 INV-A1b 的修正方式與候選是否刪除。
- 狀態：待審

### H-094 ｜ 2026-12-05 23:35 ｜ 寄件：製作A → 收件：人類
- 類型：測試
- 任務：T-028
- 內容：
  - 依本人「跑測試」，用 venv Python 執行（限時 120 秒）。
  - test_properties 14/14 通過（0.6 秒）。其中反例測試通過，表示 INV-A1b 的錯誤路徑在離線環境中重現成功：Cloudflare 暫停中收到 YourTurn 後，reload_allowed() 為 True。
  - Windows 全套 171/171 通過（14 秒），包含 T-027 拆分後的程式。只代表離線通過，未做實站驗證。
  - 未 commit。程式行為未改。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：決定 INV-A1b 的修正方式、可刪除候選是否刪除，以及是否 commit 推送 T-027 與 T-028。
- 狀態：待審

### H-095 ｜ 2026-12-05 23:45 ｜ 寄件：製作A → 收件：人類
- 類型：決定紀錄
- 任務：T-028
- 內容：
  - 本人原本選「ready 一律不允許重整」，隨即改口「有無重新整理無關緊要」。因此 INV-A1b 不修，程式未改。
  - source/INVARIANTS.md 補上這項決定；反例測試保留，作為行為紀錄。SOURCE-SHA256.json 已重算。
- 改動檔案：source/INVARIANTS.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定可刪除候選是否刪除、是否 commit 推送 T-027 與 T-028。
- 狀態：完成

### H-096 ｜ 2026-12-06 00:00 ｜ 寄件：製作A → 收件：人類
- 類型：瘦身
- 任務：T-028
- 內容：
  - 依本人「刪」，刪除 H-093 列出的候選，共 167 行：
    - manager.py 的 Manager.browser_disconnected（沒有被呼叫，也沒有被註冊）。Account.on_browser_disconnected 是另一個函式，仍在使用，保留。
    - account_inventory.py 的 log_inventory_response，以及因此不再需要的 import html。
    - 研究工具 probe_queue_api.py、hold_research_browser.py、research_protocol.py（git rm）。
  - 刪除前搜尋整個 repo，除了 HANDOFF 的歷史紀錄外沒有其他引用。web/ 保留。
  - 驗證：py_compile 通過；用 venv Python 匯入 manager、native_ui、desktop、account 正常。**刪除後的全套測試尚未執行**（要先取得本人同意）。
  - INVARIANTS.md、CHANGELOG.md 已更新；SOURCE-SHA256.json 已重算（56 個檔案）。未 commit。
- 改動檔案：source/manager.py、source/account_inventory.py、刪除 source/probe_queue_api.py、source/hold_research_browser.py、source/research_protocol.py；source/INVARIANTS.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行全套測試；決定是否 commit 推送。
- 狀態：待審

### H-097 ｜ 2026-12-06 00:20 ｜ 寄件：製作A → 收件：人類
- 類型：測試＋文件
- 任務：T-028／文件整理
- 內容：
  - 依本人「跑全套測試」：H-096 刪除後，Windows 全套 171/171 通過（14 秒），只代表離線通過。
  - 依本人「更新 git 的 readme 與全部架構」：
    - 根目錄 README.md 重寫：移除 T-019／1.5.43～1.5.47 的過時段落；改為目前版本表（來源 1.5.60、公開 Release 1.5.34）、文件索引、現行功能（專用 Chrome、Discord 遙控、Cloudflare 自動重整一次、離箱購入取消）、首次使用與安全界線。
    - source/README.md 重寫：環境、四種入口、檢查與測試命令（171 項）、打包、升版三處、保留檔說明。
    - source/ARCHITECTURE.md 重寫：程序圖加入通知程序、Discord 與專用 Chrome；模組表依 T-027 分為進入點、主視窗、服務、通知四組；移除已不存在的 login_store.py；帳號與瀏覽器、查箱、離箱、Cloudflare、通知、Discord、本機資料各節依 1.5.60 更新，並註明已知例外 INV-A1b。
    - source/AI_CONTEXT.md：最上方新增 2026-12-06 現況段落，並更新開發入口那一行；歷史段落保留不改。
    - AGENTS.md：更新版本列、目錄樹的 source 檔案、9.1 節對 manager.py 1600 行的描述。
  - 文件內容依 CHANGELOG、HANDOFF 與目前程式核對（輪詢 10／180 秒、CDP 埠、啟動腳本用途）；實站行為沒有重新驗證。
  - SOURCE-SHA256.json 已重算。未 commit。
- 改動檔案：README.md、AGENTS.md、source/README.md、source/ARCHITECTURE.md、source/AI_CONTEXT.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：檢視文件；決定是否 commit 推送（含 H-096 的刪除）。
- 狀態：待審

### H-098 ｜ 2026-12-06 00:50 ｜ 寄件：製作A → 收件：人類
- 類型：交付＋換版
- 任務：T-027／T-028
- 內容：
  - 依本人「可以換版讓我測試功能」，升版為 1.5.61，三處都已修改：manager.VERSION、ui_client.VERSION、native_ui.UI_VERSION。CHANGELOG 的「未發布」改為 v1.5.61；README、ARCHITECTURE、AGENTS、AI_CONTEXT 的版本也一併更新。SOURCE-SHA256.json 已重算。
  - 打包：把 source 複製到桌面 kuji-desk\build-1.5.61\source，56 個檔案的雜湊都與 SOURCE-SHA256.json 相符；用 venv 執行 build_exe.py --share。產出 kuji-desk\build-1.5.61\KujiDesk-share-v1.5.61\KujiDesk.exe，58,664,871 bytes，SHA-256 0ea3c72b38b3aa3c45c56f3db19b2dc4127647d0ef8950ca9ebcc83352823e4a。--self-test 結果為 ok=true（Playwright 驅動、web 資源、Tk、Discord 設定視窗）。
  - 換版前第一次唯讀檢查：A 正在離箱（leaving），所以沒有換。打包完成後再查：A、B 監看中，C 排隊中、前方 11 人，沒有開箱、送出、輪到或離箱中的帳號。
  - 換版：腳本在停服務前最後一刻再核對一次，結果安全，於是經 API shutdown 停掉 1.5.60；結束舊主視窗（PID 14812 整個程序樹）；Chrome 的 19231～19233 三個埠保留。新增捷徑「一番賞助手 v1.5.61 結構整理版」（--runtime KujiDesk-T019）並啟動。
  - 結果：服務回報 1.5.61。三個帳號自動接回：A、B 監看中，C 排隊中、前方 11 人，和換版前一致。舊的通知程序自行結束；新的 1.5.61 通知程序約 30 秒內由服務補上，Bot 已連線（bot_connected=true）。
  - 另一個舊 Runtime（KujiDesk）的 1.5.36 通知程序（PID 16700、60056）不屬於本次換版，沒有動它。
  - 未實站驗證：拆分後各流程在實站上的實際行為，包括找到新箱後排隊、離箱、Cloudflare、配率、Discord 各按鈕。
  - 1.5.61 的升版改動尚未 commit。
- 改動檔案：source/manager.py、source/ui_client.py、source/native_ui.py、CHANGELOG.md、README.md、AGENTS.md、source/ARCHITECTURE.md、source/AI_CONTEXT.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：實測 1.5.61；有問題直接回報。決定是否 commit 推送升版。
- 狀態：完成（待本人實測）

### H-099 ｜ 2026-12-06 01:20 ｜ 寄件：製作A → 收件：人類
- 類型：發布
- 任務：T-028
- 內容：
  - 依本人「合併並發布」：
    - 先把 README、AGENTS.md、AI_CONTEXT 的公開版本改為 v1.5.61（只改文件），commit d0396c8。
    - main 從 e1ee908 快轉合併到 d0396c8，與 feature/T-021 相同，共 32 個 commit。
    - 推送 annotated tag v1.5.61。
  - Release：內建瀏覽器沒有登入 GitHub，依本人「用 git 憑證發布」，以 git credential fill 取得 git 已存的憑證，只在單次腳本內使用，沒有顯示、沒有存檔。透過 GitHub API 建立 Release「v1.5.61 結構整理版」並設為 latest，發布說明取自 build-1.5.61\release-notes-v1.5.61.md。附件 KujiDesk-v1.5.61.zip，58,159,675 bytes。
  - 核對：匿名下載附件，SHA-256 9eb3c7a896241f3661b3c6a676e3b08d01ca89ed6792077922844ec3003ef1ea，與本機相符；releases/latest 指向 v1.5.61。zip 內 KujiDesk.exe 的 SHA-256 為 0ea3c72b…823e4a（同 H-098）。
  - 注意：tag 指向的 d0396c8 比打包所用的來源多一個純文件 commit，程式碼完全相同。
  - Release：https://github.com/eason66225/kuji-desk-v1.5.13/releases/tag/v1.5.61
- 改動檔案：README.md、AGENTS.md、source/AI_CONTEXT.md、SOURCE-SHA256.json（d0396c8）、HANDOFF.md
- 需要對方做什麼：
  - 人類：在 GitHub 確認 Release 頁面；實測 1.5.61。
- 狀態：完成

### H-100 ｜ 2026-12-07 ｜ 寄件：製作A → 收件：人類
- 類型：新功能
- 任務：T-029
- 內容：
  - 依本人「選擇某些賞被抽走就自動重排（例如A賞數量為0就重新排隊）以及前方等待人數>多少人就重新排隊」。本人決定：全帳號共用、輸入賞名、賞數查詢間隔不寫死，由介面調整（最少 30 秒）。
  - 設定（kuji_site.validate_requeue_rules，併入 validate_config）：requeuePrizes（「A,b、ラストワン」正規化為 A賞、B賞、ラストワン賞，不認得的名稱拒收）、requeueAhead（0–99999，空白＝不用）、inventorySeconds（30–1800，預設 180）。舊設定沒有這些欄位時用預設值，等於不啟用。
  - 觸發：
    - 賞：query_inventory_api 取得本箱最新庫存後，指定賞中有任一剩 0 就觸發；沒有列在庫存裡的賞不算。整箱 0 籤時仍由原本的售完流程處理。
    - 人數：api_wait_count 取得個人順位後，前方人數 > 上限就觸發。只用網站順位介面的值，不用頁面文字。
  - 執行（account_requeue.request_auto_requeue／run_auto_requeue）：只在 phase=waiting、而且是目前監看的同一箱時觸發；同一箱只觸發一次（auto_requeue_attempt，clear_queue_state 時清除）。沿用售完接續的 soldout_task 欄位，所以停止、關閉、自我修復都照原本方式處理。取得 lock 後會再確認一次狀態；如果此時已輪到或已離箱，就取消，不點任何按鈕。實際離箱用 leave_and_requeue(manual=False)，輪到或訂單頁一律拒絕。離箱後只挑比基準新的滿箱，不會回到剛離開的箱。
  - 查詢間隔：排隊中背景查庫存（_api_poll_loop）與主視窗定時「更新全部籤數」都改用 inventorySeconds；排隊順位仍每 10 秒查一次。勾選項文字改為「依查詢間隔自動重新讀取全部籤數」。
  - 介面：監看設定區第 5 列新增三個輸入欄；儲存時驗證，賞名會顯示為正規化後的結果，並存入 ui-settings.json。
  - 測試：新增 source/test_auto_requeue_rules.py，共 12 項。本人同意後執行：test_auto_requeue_rules 12/12、Windows 全套 183/183 通過（19 秒），只代表離線通過。
  - 版本 1.5.62（三處）；CHANGELOG、ARCHITECTURE 已更新；SOURCE-SHA256.json 已重算。未 commit、未打包、未換版。
  - 未實站驗證：網站庫存 HTML 的賞名格式（目前以開頭的「A賞」等名稱比對）、離箱後重新找箱的實際流程。
- 改動檔案：source/kuji_site.py、source/account.py、source/account_requeue.py、source/account_inventory.py、source/account_queue.py、source/native_ui.py、source/manager.py、source/ui_client.py、新增 source/test_auto_requeue_rules.py；source/ARCHITECTURE.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定是否打包換版。
- 狀態：完成（見 H-101）

### H-101 ｜ 2026-12-07 18:30 ｜ 寄件：製作A → 收件：人類
- 類型：交付＋換版
- 任務：T-029
- 內容：
  - 依本人「打包換版」。打包：把 source 複製到桌面 kuji-desk\build-1.5.62\source，57 個檔案的雜湊都與 SOURCE-SHA256.json 相符；用 venv 執行 build_exe.py --share。產出 kuji-desk\build-1.5.62\KujiDesk-share-v1.5.62\KujiDesk.exe，58,670,061 bytes，SHA-256 d7d2402cb65566ef7279a48e2d4b2a1a577ec99e82daa83fa1b31d13280862de。--self-test 結果為 ok=true。
  - 換版前檢查：A、B、C 都在排隊中，前方分別是 41、18、53 人；沒有開箱、送出、輪到或離箱中的帳號。safe_shutdown 判定安全後，經 API 停掉 1.5.61，並結束舊主視窗（PID 41500 整個程序樹）。Chrome 三個埠保留。新增捷徑「一番賞助手 v1.5.62 自動重排版」並啟動。
  - 結果：服務回報 1.5.62，三個帳號自動接回原本的隊伍：A 前方 41（BOX-01713）、B 前方 17（BOX-01712）、C 前方 53（BOX-01714）。C 接回時遇到 Cloudflare，自動重整一次後接續成功。新的通知程序由服務補上，Bot 已連線、沒有錯誤，沿用同一則控制訊息。
  - 目前三個帳號的自動重排設定都是空的（requeuePrizes=[]、requeueAhead=None、inventorySeconds=180），在主視窗填好並按「儲存秒數／監看設定」後才會生效。
  - 未實站驗證：賞歸零或前方人數超過上限時的實際自動離箱與重新找箱。
  - 未 commit。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：在主視窗設定條件並實測；決定是否 commit 推送。
- 狀態：完成（待本人實測）

### H-102 ｜ 2026-12-07 18:45 ｜ 寄件：製作A → 收件：人類
- 類型：實測紀錄＋介面調整
- 任務：T-029
- 內容：
  - 本人設定 D賞、前方上限 40、查詢間隔 60 秒。依服務事件紀錄，兩種條件都已在實站自動觸發：
    - C：前方 50 人超過 40，點網站退出入口一次，約 4 秒確認回到列表，之後重新監看（基準 01714）。
    - B：D賞已抽完，同樣離箱並重新監看。
    - A：前方 37 人，沒有觸發，繼續排隊。
  - 觀察：A 在 2 秒內出現三次「已查詢最新籤數」。原因是排隊中的背景查詢和主視窗的定時讀取各自查一次，本輪未改。
  - 介面：依本人截圖「這可以上移嗎」，把三個自動重排輸入欄從設定區最下面一列，移到左側兩個勾選項下方的空位（row 2–3、column 0），設定區少一列。只改 native_ui.py 一行版面設定。py_compile 通過；新版面還沒實際看過、沒有打包。SOURCE-SHA256.json 已重算。未 commit。
- 改動檔案：source/native_ui.py、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定是否打包換版，套用新版面。
- 狀態：完成（見 H-103）

### H-103 ｜ 2026-12-07 18:50 ｜ 寄件：製作A → 收件：人類
- 類型：交付＋換版
- 任務：T-029
- 內容：
  - 依本人「打包換版」，套用 H-102 的版面調整，版本升為 1.5.63（三處都改）。CHANGELOG 已更新，SOURCE-SHA256.json 已重算。
  - 打包：57 個檔案的雜湊相符。產出 kuji-desk\build-1.5.63\KujiDesk-share-v1.5.63\KujiDesk.exe，58,669,908 bytes，SHA-256 3752ea2ab64a7733775b4f02d2f7432e6d6ee5db2d114534c0af715213b9b5d4。--self-test 結果為 ok=true。
  - 換版：A 在排隊（前方 37 人），B、C 在監看等新箱；safe_shutdown 判定安全後停掉 1.5.62，並結束舊主視窗（PID 40460 整個程序樹）。新增捷徑「一番賞助手 v1.5.63 重排版面版」並啟動。
  - 結果：服務回報 1.5.63。A 接回排隊，前方 36 人（BOX-01713）；B、C 繼續監看（基準 01714）。新通知程序 Bot 已連線、沒有錯誤。重排設定沿用 D賞、40、60。
  - 新版面還沒經本人確認。未 commit。
- 改動檔案：source/manager.py、source/ui_client.py、source/native_ui.py（版本號）、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：確認版面；決定是否 commit 推送（1.5.62～1.5.63）。
- 狀態：完成（待本人實看）

### H-104 ｜ 2026-12-07 22:15 ｜ 寄件：製作A → 收件：人類
- 類型：發布
- 任務：T-029
- 內容：
  - 依本人「發布 GitHub Release」：
    - README、AGENTS.md、AI_CONTEXT、ARCHITECTURE 的版本改為 v1.5.63（只改文件），commit 3aea9d5。
    - main 從 679dede 快轉合併到 3aea9d5，與 feature/T-021 相同。推送 annotated tag v1.5.63。
  - Release：本機沒有 gh。沿用 H-099 的方式，以 git credential fill 取得 git 已存的憑證，只在單次腳本內使用，沒有顯示、沒有存檔。透過 GitHub API 建立 Release「v1.5.63 自動重排版」並設為 latest，發布說明取自 build-1.5.63\release-notes-v1.5.63.md。附件 KujiDesk-v1.5.63.zip（內含 KujiDesk.exe），58,163,993 bytes。
  - 核對：匿名下載附件，SHA-256 a4d47a518ebfbdc3120d9fca2bbaf126c452277d34b0a9d7a507bf8c8ddf9ff1，與本機相符；releases/latest 指向 v1.5.63。zip 內 KujiDesk.exe 的 SHA-256 為 3752ea2a…13b9b5d4（同 H-103）。
  - 注意：tag 指向的 3aea9d5 比打包用的來源多一個純文件 commit，程式碼完全相同。
  - Release：https://github.com/eason66225/kuji-desk-v1.5.13/releases/tag/v1.5.63
- 改動檔案：README.md、AGENTS.md、source/AI_CONTEXT.md、source/ARCHITECTURE.md、SOURCE-SHA256.json（3aea9d5）、HANDOFF.md
- 需要對方做什麼：
  - 人類：在 GitHub 確認 Release 頁面。
- 狀態：完成

### H-105 ｜ 2026-12-08 10:30 ｜ 寄件：製作A → 收件：人類
- 類型：實驗支線
- 任務：T-030（Tailscale 手機面板，試做）
- 內容：
  - 依本人「可以用一個支線做看看 tailscale，我再決定要使用哪個」：從 main（8551e09）開出分支 feature/T-030-tailscale。
  - 現況核對：這台電腦（suto）已安裝 Tailscale 1.106.4 並登入，本人的 iPhone 也在同一個 tailnet。
  - 新增 remote_panel.py：獨立程序，只聽 127.0.0.1:18767，用 tailscale serve 發布到本人的 tailnet。
    - 只接受與本機同一個 Tailscale 帳號的請求（依 Tailscale-User-Login 判斷）。
    - 操作與 Discord 遙控相同：查看、開始、停止、離箱（60 秒內按第二次確認，確認碼只能用一次）、配率、重整。
    - POST 必須帶 X-Kuji-Remote 標頭；回傳給手機的狀態會精簡，不含網址、設定、事件或 token。
    - 新功能「看畫面」：透過本機 CDP 對帳號分頁做唯讀截圖（Page.captureScreenshot），不點擊、不換頁。
  - 新增 remote/（手機版頁面）；desktop.py 新增 --remote-panel；build_exe.py 打包 remote/。**背景服務與主視窗都沒有修改**。
  - 新增 test_remote_panel.py（11 項）與 TAILSCALE_PANEL.md（架構、安全界線、設定步驟、與 Discord 比較）。
  - 驗證：py_compile 與匯入檢查通過。**測試尚未執行、面板尚未啟動、tailscale serve 尚未設定**，三項都要先取得本人同意。SOURCE-SHA256.json 已重算。
- 改動檔案：新增 source/remote_panel.py、source/remote/index.html、source/remote/app.js、source/remote/style.css、source/test_remote_panel.py、source/TAILSCALE_PANEL.md；修改 source/desktop.py、source/build_exe.py、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行測試，並實際試用：啟動面板，再執行 tailscale serve --bg 18767，用 iPhone 開啟。決定採用 Tailscale 面板、Discord，或兩者並用。
- 狀態：待審

### H-106 ｜ 2026-12-08 11:20 ｜ 寄件：製作A → 收件：人類
- 類型：實驗支線
- 任務：T-030（Tailscale 手機面板：點 Cloudflare 驗證）
- 內容：
  - 依本人「我想要有一個畫面可以讓我按 cloudflare 的驗證」：手機面板的截圖在 Cloudflare 驗證頁可以直接點。
  - remote_panel.py：原本的 capture() 改成 Tab（短暫的本機 CDP 連線）。新增 POST /api/tap {id, x, y}，x、y 是截圖上的 0～1 比例。
  - 安全界線：
    - 只轉送本人在手機上的點擊，程式不自動點、不辨識或解驗證題目。
    - 點擊前重新讀取分頁文字（requires_cloudflare_verification），不是驗證頁就回 409、不點。
    - 每帳號 1.5 秒一次（429）。仍要同一個 Tailscale 帳號，並帶 X-Kuji-Remote 標頭。
  - 截圖回應加上 X-Kuji-Challenge 標頭。手機頁在驗證頁顯示藍框與提示，每 4 秒自動更新截圖，點擊後約 1.5 秒重新截圖。
  - 測試新增 5 項（只點驗證頁、輸入檢查與標頭、頻率限制、座標換算、讀頁文字），共 16 項。TAILSCALE_PANEL.md 已補說明與風險。
  - 驗證：py_compile 與 JS 語法檢查通過。**測試尚未執行；Turnstile 是否接受 CDP 點擊尚未實測**，可能被判定不是真人操作。
- 改動檔案：source/remote_panel.py、source/remote/app.js、source/remote/index.html、source/remote/style.css、source/test_remote_panel.py、source/TAILSCALE_PANEL.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行測試；啟動面板並設定 tailscale serve，下次遇到驗證時用 iPhone 實際點點看。
- 狀態：待審

### H-107 ｜ 2026-12-08 11:35 ｜ 寄件：製作A → 收件：人類
- 類型：測試結果
- 任務：T-030
- 內容：
  - 依本人「跑測試」執行 test_remote_panel.py（venv Python 3.13）：第一次 15/16 通過。失敗的是測試本身的資料問題：假服務只有帳號 A，測試卻點 B，所以取不到網址；功能程式沒有錯。
  - 修正：改點 A，點之前先清掉頻率限制。重跑 **16/16 通過**。
  - 未執行全套測試。Turnstile 是否接受 CDP 點擊，仍需實機驗證。
- 改動檔案：source/test_remote_panel.py、SOURCE-SHA256.json、HANDOFF.md
- 狀態：待審

### H-108 ｜ 2026-12-08 11:50 ｜ 寄件：製作A → 收件：人類
- 類型：試用設定
- 任務：T-030
- 內容：
  - 依本人「啟動試用」：從 source/ 用 venv 啟動 remote_panel.py（--runtime %LOCALAPPDATA%\KujiDesk-T019），聽 127.0.0.1:18767，只允許這台電腦登入的 Tailscale 帳號。
  - 本人在 Tailscale 後台開啟 Serve 後，執行 tailscale serve --bg 18767，發布為 https://suto.tail5cafde.ts.net/（只限 tailnet）。這是持久設定，用 tailscale serve --https=443 off 關閉。
  - 從本機經 tailnet 網址檢查：頁面 200（HTTPS 與身分檢查正常）；/api/state 回 502，因為背景服務 18766 當時沒有在執行。未替本人啟動 Kuji Desk。
  - 面板是 Claude 工作階段的背景程序，這個工作階段結束後可能會停止；要長期使用，需另外接到助手開關的生命週期。
  - 尚未驗證：iPhone 實際開啟，以及 Turnstile 是否接受點擊。
- 改動檔案：HANDOFF.md
- 狀態：待審

### H-109 ｜ 2026-12-08 19:05 ｜ 寄件：製作A → 收件：人類
- 類型：實機驗證
- 任務：T-030
- 內容：
  - 本人在 Kuji Desk 主視窗重新啟動背景服務（之前約 11:20 停止，這段期間沒有監看）。之後透過 tailnet 網址，狀態與 A、B、C 截圖都正常。
  - 帳號 A 的分頁停在 Cloudflare 驗證頁（X-Kuji-Challenge: 1）。本人在 iPhone 上點截圖的驗證框，**本人回報已通過**。這是第一次實測確認 Turnstile 接受經 CDP 轉送的點擊。
  - 另外發現（與 T-030 無關，未處理）：desktop.log 有 discord-status.json 寫入時「存取被拒」(WinError 5)，以及 DiscordBot.summon/perform coroutine never awaited 的警告。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：決定是否採用 Tailscale 面板（合併到 main，並接上自動啟動），或繼續只用 Discord。
- 狀態：待審

### H-110 ｜ 2026-12-08 19:15 ｜ 寄件：製作A → 收件：人類
- 類型：介面調整
- 任務：T-030
- 內容：
  - 依本人「看畫面的按鈕可以改成開關畫面」：截圖顯示時，按鈕變成「關畫面」，再按一次就收起截圖，並停止這個帳號的自動更新。
  - 背景自動更新（驗證頁每 4 秒、點擊後 1.5 秒）改成靜默，也不會重新打開已經關掉的畫面。
  - 面板每次都從磁碟讀頁面檔，所以執行中的面板不用重啟，手機重新整理就會生效。
  - 驗證：JS 語法檢查通過，已確認 tailnet 網址提供的是新版 app.js。手機上的實際操作尚未確認。
- 改動檔案：source/remote/app.js、SOURCE-SHA256.json、HANDOFF.md
- 狀態：待審

### H-111 ｜ 2026-12-08 19:40 ｜ 寄件：製作A → 收件：人類
- 類型：錯誤修正
- 任務：T-031（通知程式因狀態檔被鎖而整個結束）
- 內容：
  - 原因（desktop.log）：背景服務停止後，通知程式寫 discord-status.json 時，原子換名遇到 PermissionError（WinError 5，檔案正被其他程式開著）。這個錯誤沒被攔下，整個通知程式（webhook 通知與 Discord Bot）跟著結束。當時還沒執行的 DiscordBot.summon/perform 因此出現 "never awaited" 警告，它們沒有送出任何操作。
  - 修正：
    - save_json：換名遇到 PermissionError 時，等 0.05、0.1、0.2、0.4 秒重試，最後仍失敗才丟出錯誤。主視窗存設定也會受惠，失敗時照舊回報。
    - Notifier.persist：狀態檔、通知紀錄（ledger）、Bot 控制訊息 ID 改為盡力寫入。寫不進去只記一行 log，記憶體中的資料照常使用，下次寫入時補上，不再讓通知程式結束。
  - 分支 fix/T-031-notifier-save 從 main（8551e09）開出，用另一個 git worktree（kuji-desk-T031）製作，避免影響 T-030 支線上正在執行的手機面板。
  - 新增測試 3 項（短暫鎖住會重試成功、一直鎖住仍丟出、狀態與紀錄寫入失敗不會中斷）。只做了 py_compile，**測試尚未執行**。
  - HANDOFF 編號接續 T-030 支線的 H-110。合併時兩邊的 HANDOFF 都會有新增，需要手動合併。
- 改動檔案：source/notifications.py、source/test_notifications.py、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行測試。
- 狀態：待審

### H-112 ｜ 2026-12-08 19:55 ｜ 寄件：製作A → 收件：人類
- 類型：功能（實驗支線）
- 任務：T-030（手機面板 PWA 化）
- 內容：
  - 依本人「可以往 Progressive Web App 方向優化嗎」：
    - 新增 manifest.webmanifest：全螢幕（standalone）、深色主題、zh-Hant。
    - 從 logo.png 產生圖示：180（apple-touch-icon）、192、512、maskable 512，放在深色底上，避免 iOS 把透明角補成黑色。
    - 新增 sw.js：只快取頁面外殼，網路優先，離線時才用快取。/api/* 一律走網路，不快取、不重送。
    - index.html 加上 iOS PWA meta；style.css 支援瀏海與 Home 列安全區。app.js 註冊 service worker，離線時顯示紅字「離線」，網路恢復就自動更新。
    - remote_panel.py 加入以上檔案的路由；圖片回應不帶 charset。仍然只允許本人的 Tailscale 帳號。
  - 測試新增 1 項（PWA 檔案只給本人、型別正確、manifest 圖示都有路由、快取清單不含 API）。只做了 py_compile 與 JS/JSON 語法檢查，**測試尚未執行**。
  - 推播通知（iOS 16.4+ 的 Web Push）沒有做：需要 VAPID 金鑰與新的相依套件，通知暫時照舊走 Discord。
- 改動檔案：source/remote_panel.py、source/remote/（新增 manifest.webmanifest、sw.js、4 個 icon，修改 index.html、app.js、style.css）、source/test_remote_panel.py、source/TAILSCALE_PANEL.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後重啟手機面板（不影響背景服務與監看），再用 Safari「加入主畫面」試用；同意後執行測試。
- 狀態：待審

### H-113 ｜ 2026-12-08 20:05 ｜ 寄件：製作A → 收件：人類
- 類型：測試結果與重啟
- 任務：T-030
- 內容：
  - 依本人「重啟並測試」：test_remote_panel.py **17/17 通過**。
  - 只停掉舊的手機面板程序（確認過命令列是 remote_panel.py），再啟動新版。背景服務與監看都沒有動。
  - 經 tailnet 網址檢查：/、manifest.webmanifest、sw.js、icon-180、icon-512、/api/state 都是 200，型別正確。
  - 尚未驗證：iPhone「加入主畫面」後的全螢幕顯示與離線畫面。

### H-114 ｜ 2026-12-08 20:05 ｜ 寄件：製作A → 收件：人類
- 類型：測試結果
- 任務：T-031
- 內容：
  - 依本人「重啟並測試」：test_notifications.py **12/12 通過**（含新增 3 項），test_discord_bot.py **26/26 通過**。
  - 全套測試未執行。修正尚未換版，執行中的通知程式仍是舊版。
- 改動檔案：HANDOFF.md
- 狀態：待審

### H-115 ｜ 2026-12-08 20:40 ｜ 寄件：製作A → 收件：人類
- 類型：功能與合併
- 任務：T-032（手機面板正式採用並自動啟動，移除 Discord Bot 遙控）
- 內容：
  - 依本人「照順序做」：
    1. 在 main（本機）先合併 fix/T-031-notifier-save（快轉），再合併 feature/T-030-tailscale（23dd24d）。HANDOFF 衝突是兩邊各自新增紀錄，已依 ID 排序合併。尚未推送。
    2. 從 main 開 feature/T-032-panel-autostart，在 worktree kuji-desk-T031 製作。
  - 自動啟動：通知程序原本跑 Discord Bot 的工作，改成跑手機面板（Notifier.panel → remote_panel.start）。
    - 讀不到 Tailscale 帳號或連接埠被占用時，每 60 秒重試。
    - 狀態寫入 discord-status.json（panel_running／panel_url／panel_error）。
    - poll 在沒開 Webhook 時也會讀服務版本，換版後通知程序和面板一起結束、再重新啟動。
    - spawn_notifier：有 discord.json，或已安裝 Tailscale，就會啟動通知程序。
  - 移除 Discord Bot：刪除 discord_bot.py、test_discord_bot.py、DISCORD_REMOTE.md。
    - 設定視窗的 Bot 區塊改成手機面板狀態，儲存時刪掉舊的 bot_* 欄位（含 Bot 權杖）。
    - manager.DISCORD_ACTIONS 改名為 REMOTE_ACTIONS；面板送出的操作帶 source=remote，服務會再檢查一次，並寫事件「收到手機面板遙控」。
  - 版本：1.5.64（manager、ui_client、native_ui 三處）。CHANGELOG、README、source/README、ARCHITECTURE、AI_CONTEXT、AGENTS 目錄樹、TAILSCALE_PANEL.md 已同步更新。
  - 測試：新增或改寫面板嵌入（啟動／停止、連接埠被占用時清理）、通知程序帶起面板（重試、停止）、啟動條件、Bot 模組已移除等測試。只做了 py_compile，**測試尚未執行**。
  - 目前狀況：使用者正在用的仍是 1.5.63 服務，加上本工作階段手動啟動的面板（T-030 版），沒有換版，也沒有中斷監看。
- 改動檔案：source/notifications.py、source/remote_panel.py、source/manager.py、source/native_ui.py、source/ui_client.py、source/test_notifications.py、source/test_remote_panel.py；刪除 source/discord_bot.py、source/test_discord_bot.py、source/DISCORD_REMOTE.md；文件：README.md、CHANGELOG.md、AGENTS.md、source/README.md、source/ARCHITECTURE.md、source/AI_CONTEXT.md、source/TAILSCALE_PANEL.md；SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行全套測試，再決定何時換版。換版後要關掉手動啟動的面板，交給自動啟動接手。另外，建議到 Discord Developer Portal 重設或刪除舊 Bot 的權杖。
- 狀態：待審

### H-116 ｜ 2026-12-08 20:55 ｜ 寄件：製作A → 收件：人類
- 類型：測試結果
- 任務：T-032
- 內容：
  - 依本人「跑全套測試」：在 feature/T-032-panel-autostart（43d7c6e）執行 unittest discover，**182/182 通過**（venv Python 3.13，約 17 秒）。
  - 輸出中的雜訊不是失敗：
    - test_notifications 刻意模擬檔案被鎖，印出 "could not save"。
    - test_remote_panel 模擬確認碼過期，把時間調得很大，asyncio 回報 "took 999999… seconds"。
    - account_queue 的 mock RuntimeWarning 是既有測試原本就有的。
  - README 的測試數字改為 182/182。
  - 這是離線測試，不等於實站驗證。打包版裡由通知程序自動啟動面板的流程，還沒有實際跑過。
- 改動檔案：README.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定是否換版到 1.5.64。換版時要先關掉手動啟動的面板。
- 狀態：待審

### H-117 ｜ 2026-12-08 21:15 ｜ 寄件：製作A → 收件：人類
- 類型：交付＋換版
- 任務：T-032
- 內容：
  - 依本人「換版」。
  - 打包：用 git archive 匯出 7097dc1 的 source 到 kuji-deskuild-1.5.64\source，66 個檔案雜湊都與 SOURCE-SHA256.json 相符；用 venv 執行 build_exe.py --share。
    - 產出 build-1.5.64\KujiDesk-share-v1.5.64\KujiDesk.exe，58,934,047 bytes，SHA-256 f062259a4171090077d37fe99427c5cc0edc25f1daef74d2fd2aea9d2bbae981。
    - --self-test 結果為 ok=true（含設定視窗）。
  - 換版前檢查：A、B 在監看等新箱，C 因 Cloudflare 驗證暫停；沒有排隊中、輪到、送出或離箱中的帳號。
  - 換版：
    1. 先停掉本工作階段手動啟動的面板（PID 47732 整個程序樹）。
    2. 經 API control shutdown 停掉 1.5.63 服務（0.5 秒內停止）。
    3. 結束舊主視窗（PID 47972 整個程序樹）。Chrome 三個埠保留。
    4. 新增捷徑「一番賞助手 v1.5.64 手機面板版」並啟動。
  - 結果：
    - 38 秒內服務（18766）與面板（18767）都開始監聽；服務回報 1.5.64。
    - 舊通知程序偵測到版本不同，自行結束；新服務帶起 1.5.64 通知程序。
    - discord-status.json：panel_running=true、panel_url=https://suto.tail5cafde.ts.net/、panel_error=null。**打包版自動啟動面板已實際確認**。
    - A、B、C 都在監看等新箱（基準 BOX-01796）。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：在 iPhone 用面板確認操作正常；決定是否推送 main 並發布 v1.5.64。
- 狀態：完成（待本人實測）

### H-118 ｜ 2026-12-08 21:40 ｜ 寄件：製作A → 收件：人類
- 類型：功能
- 任務：T-033（Discord Bot 遙控加回，與 Tailscale 手機面板並存）
- 內容：
  - 依本人「我想把上一版的 dc 遙控器加回來，兩者並存」：從 feature/T-032-panel-autostart 開 feature/T-033-discord-and-panel。
  - 從 23dd24d 還原 discord_bot.py、test_discord_bot.py、DISCORD_REMOTE.md，內容未改。
  - notifications.py：通知程序同時跑 DiscordBot.run 與手機面板，結束時兩個都取消。還原 bot_signature 與 poll 內的 bot.update_status；沒開 Webhook、但 Bot 開著時，poll 照舊每秒讀狀態。
  - manager.py：REMOTE_ACTIONS 為唯一白名單，DISCORD_ACTIONS 指向同一份。source 是 discord 或 remote 時都會檢查，事件分別寫「收到 Discord 遙控：…」或「收到手機面板遙控：…」。
  - native_ui.py：設定視窗恢復 Bot 區塊（權杖、頻道、使用者 ID、邀請網址、狀態），下方保留手機面板狀態；儲存時恢復保存 bot_* 欄位。視窗高度 950 改為 1010。**新版面尚未實際看過**。
  - 已確認 Runtime 的 discord.json 仍保有 bot_* 欄位（只檢查欄位名稱，未讀取值），1.5.64 期間沒有被刪。
  - 版本 1.5.65。CHANGELOG、README、source/README、ARCHITECTURE、AI_CONTEXT、AGENTS 目錄樹、TAILSCALE_PANEL.md 已同步。
  - 測試：test_notifications 的「Bot 已移除」改為「Bot 與面板並存」；test_remote_panel 加檢查兩份白名單相同。只做了 py_compile，**測試尚未執行**。
  - 上一輪 Vercel／Firebase 雲端 PWA 的設計，本人尚未決定，未動工，也沒有指派給 Codex。
- 改動檔案：source/discord_bot.py、source/test_discord_bot.py、source/DISCORD_REMOTE.md（還原）、source/notifications.py、source/manager.py、source/native_ui.py、source/ui_client.py、source/test_notifications.py、source/test_remote_panel.py、source/TAILSCALE_PANEL.md、source/README.md、source/ARCHITECTURE.md、source/AI_CONTEXT.md、README.md、CHANGELOG.md、AGENTS.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行測試，再決定是否換版到 1.5.65。
- 狀態：待審

### H-119 ｜ 2026-12-08 22:00 ｜ 寄件：製作A → 收件：人類
- 類型：功能
- 任務：T-034（手機面板即時畫面）
- 內容：
  - 依本人「TAIL 遠端查看的畫面我想用成即時響應」，在 feature/T-033-discord-and-panel 上接著做（仍是未發布的 1.5.65）。
  - remote_panel.py：
    - 新增 WebSocket `/api/live/{id}`。Tab.stream 對該分頁執行 Page.startScreencast（JPEG、品質 50、最大 800×1400）。每張畫面先送 screencastFrameAck，再轉給手機；每 3 秒讀一次頁面文字，送出 {challenge}。結束時送 Page.stopScreencast。
    - 每個帳號同時只有一條串流，新的取代舊的；5 分鐘自動結束。
    - guard 對 WebSocket 回應不再補標頭；CSP 加上 `connect-src 'self' wss://<host>`。
  - remote/app.js：看畫面改用即時串流，同一個 img 元素持續更新，不會因為每 5 秒的狀態重整而閃爍。驗證頁一樣是藍框才能點，點擊仍走 /api/tap（伺服器會重新確認是驗證頁）。手機切到背景時關掉串流，回前景再接上。舊的定時截圖已移除，/api/screen 保留。
  - 測試新增 4 項：串流要本人才能連、錯誤回報、新串流取代舊串流、每張畫面都有 ack 並轉送、驗證判斷、最後送出 stop、只用 screencast 相關指令、時間到會自動結束。只做了 py_compile 與 JS 語法檢查，**測試尚未執行**。
  - 未實測：手機上的延遲與流暢度、Chrome 縮小時的行為、長時間串流對 CPU 的影響、Tailscale serve 轉送 WebSocket 是否正常。
- 改動檔案：source/remote_panel.py、source/remote/app.js、source/test_remote_panel.py、source/TAILSCALE_PANEL.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行全套測試，再換版到 1.5.65 實測。
- 狀態：待審

### H-120 ｜ 2026-12-08 22:30 ｜ 寄件：製作A → 收件：人類
- 類型：交付＋換版
- 任務：T-033／T-034
- 內容：
  - 依本人「測試後換版」：
    - 全套測試第一次 211/212，失敗的是新測試 test_bot_and_panel_run_side_by_side 本身的時序問題（假 poll 立刻結束，Bot 和面板的工作還沒開始就被取消）。修正後 **212/212 通過**（5b1d053）。README 測試數字已更新。
    - 打包：git archive 匯出 5b1d053 的 source 到 build-1.5.65，69 個檔案雜湊相符。產出 KujiDesk-share-v1.5.65\KujiDesk.exe，58,961,339 bytes，SHA-256 05fb0152d19046b64d337bf90c09a4b169d41b9d021ab7e78e6fcb9aeb5cf99f。--self-test 為 ok=true。
  - 換版時機：
    - 換版前 B 在排隊、前方 2 人，C 前方 5 人。製作A 先暫停換版，並監看到 B、C 處理完才換。
    - 監看中（B 前方 1、C 前方 4），本人改說「直接換版」，依本人指示當下換版。
  - 換版：經 API shutdown 停掉 1.5.64（0.5 秒），結束舊主視窗（PID 38816 整個程序樹）。新增捷徑「一番賞助手 v1.5.65 雙遙控即時畫面版」並啟動。
  - 結果：
    - 服務 1.5.65。舊通知程序偵測到新版後結束，新服務約 30 秒內補上新的通知程序。
    - discord-status：connected、panel_running、bot_connected 都是 true，沒有錯誤。
    - 經 tailnet 開即時畫面 /api/live/A：收到 JPEG 畫面（約 45 KB）與 challenge=false，**tailscale serve 轉送 WebSocket 正常**。
  - B、C 的隊伍：
    - 20:35:44 兩個都自動接回原本的隊伍（B 前方 0、C 前方 3）。
    - 20:35:47 接回後的第一次查籤：剩 60 枚（20:34:57 時是 64），**本人設定的「D賞抽完就重排」條件成立**，兩個都點網站退出入口離箱。
    - 20:35:50 重新監看新 70 枚箱（基準 01802）。
    - 判斷：D賞是在換版前後被其他人抽完。舊服務下一次定時查籤時也會觸發同一條規則，換版只讓查詢時間提前。不過 B 當時已經前方 0 人，離箱是依本人的重排設定執行的。
  - 未實測：手機上看即時畫面的實際體驗、在即時畫面上點驗證、Discord 控制訊息是否沿用同一則（Bot 顯示已連線）。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：
  - 人類：在 iPhone 試即時畫面與 Discord 遙控；決定是否推送 main 並發布。
- 狀態：完成（待本人實測）

### H-121 ｜ 2026-12-08 22:50 ｜ 寄件：製作A → 收件：人類
- 類型：功能
- 任務：T-035（即時畫面可放大操作）
- 內容：
  - 依本人「iPhone 上的畫面可以讓我放大來操作畫面」：
    - remote/index.html 新增全螢幕檢視（#viewer），上方有「還原」「關閉」。
    - remote/app.js 用 Pointer Events 做兩指縮放（1～6 倍，以兩指中點為中心）、單指拖曳（限制在畫面內）、點兩下在 1 倍與 2.5 倍之間切換。Safari 本身的頁面縮放在檢視器開著時會擋掉。
    - 驗證頁單點會呼叫原本的 tap()，座標用放大後圖片的 getBoundingClientRect 換算，伺服器端驗證頁檢查不變。不是驗證頁時不送任何點擊（範圍與 T-030 相同）。
    - 即時畫面的 img 會移進檢視器，影格持續更新。每 5 秒的卡片重整不會把它搬回卡片。
  - Python 程式沒有改，只改 remote/ 三個檔案與版本號；版本 1.5.66。
  - 驗證：只做了 JS 語法檢查。**放大、拖曳與點擊位置都還沒在 iPhone 上實測**；手勢沒有自動化測試。
  - 頁面檔打包在 EXE 裡，要換版到 1.5.66 手機才看得到。
- 改動檔案：source/remote/app.js、source/remote/index.html、source/remote/style.css、source/manager.py、source/ui_client.py、source/native_ui.py（版本號）、source/TAILSCALE_PANEL.md、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定換版時機（換版會讓背景服務停約 40 秒）。
- 狀態：待審

### H-122 ｜ 2026-12-08 23:10 ｜ 寄件：製作A → 收件：人類
- 類型：交付＋換版
- 任務：T-035
- 內容：
  - 依本人「打包換版」：git archive 匯出 6d3e86a 的 source 到 build-1.5.66，69 個檔案雜湊相符。產出 KujiDesk-share-v1.5.66\KujiDesk.exe，58,964,658 bytes，SHA-256 dc88610fc99e32118ad6c93a5fafc4a5ec4d23a6003a8c40f879c51cf05b03ab。--self-test 為 ok=true。
  - Python 程式與 1.5.65 相同（212/212 已通過），本版只改頁面檔與版本號，所以沒有重跑全套測試。
  - 換版前 A、B、C 都在監看，沒有排隊中的帳號。經 API shutdown 停掉 1.5.65，結束舊主視窗（PID 36664 整個程序樹），新增捷徑「一番賞助手 v1.5.66 即時畫面放大版」並啟動。
  - 結果：服務 1.5.66；新通知程序 38 秒內就緒，connected、panel_running、bot_connected 都是 true，沒有錯誤。經 tailnet 取得的 app.js 已包含全螢幕檢視。A、B、C 都在監看。
  - 未實測：iPhone 上的放大、拖曳與點擊位置。
- 改動檔案：HANDOFF.md
- 狀態：完成（待本人實測）

### H-123 ｜ 2026-12-08 23:40 ｜ 寄件：製作A → 收件：人類
- 類型：功能
- 任務：T-036（手機面板遠端操作，不限驗證頁）
- 內容：
  - 依本人「我想設計成可以遠端操作，不是只有點驗證」：
    - remote_panel.py 新增 POST /api/input，只接受 click／scroll／text／key 四種：
      - click：座標換算後送一次移動加左鍵點擊（與驗證點擊相同的 Tab.click），不檢查是否為驗證頁。
      - scroll：送 Input.dispatchMouseEvent mouseWheel，dy 是可見高度的比例，限制 ±5，換算後限制 ±3000 px。
      - text：送 Input.insertText，1～200 字。
      - key：只允許 Enter、Backspace、Tab、Escape，用 rawKeyDown／keyUp，Enter 另外補 char。
      - 每個帳號 0.15 秒內只接受一次（429）。一樣要本人的 Tailscale 帳號，並帶 X-Kuji-Remote 標頭。
    - 稽核：每次成功的操作都追加到 Runtime\remote-input.jsonl（時間、帳號、種類、座標或按鍵），文字只記長度、不記內容。
    - 頁面：全螢幕檢視新增「操作」鈕，預設關閉，開啟時用 confirm 提醒可能點到購買或付款按鈕；關掉檢視器時自動關閉。
      - 操作模式下，單點送 click；1 倍時單指拖曳送 scroll（每 200 ms 合併成一次），放大時拖曳仍是移動畫面；另有 ▲▼、文字框、Enter、⌫。
      - 只看模式維持原狀：只有驗證頁可以點（/api/tap）。
  - 安全界線變更：T-030 原本「只在驗證頁轉送點擊」，依本人要求放寬為本人可以操作任何頁面（含購買／付款）。仍然只轉送本人的操作，沒有任何自動點擊、自動付款或解驗證的邏輯。TAILSCALE_PANEL.md 已改寫安全段落並新增操作說明。
  - 版本 1.5.67，CHANGELOG、README 已更新。
  - 測試新增 3 項：四種操作都會轉送、稽核不含文字、輸入檢查、標頭、頻率限制、scroll／key 送出的 CDP 事件。只做了 py_compile 與 JS 語法檢查，**測試尚未執行**。
  - 製作過程中，bash heredoc 把字串裡的 \n、\r 變成真的換行，造成兩次語法錯誤，已在位元組層級修正，py_compile 已通過。
- 改動檔案：source/remote_panel.py、source/remote/app.js、source/remote/index.html、source/remote/style.css、source/test_remote_panel.py、source/TAILSCALE_PANEL.md、source/manager.py、source/ui_client.py、source/native_ui.py、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行全套測試，再決定是否打包換版到 1.5.67。
- 狀態：待審

### H-124 ｜ 2026-12-08 23:55 ｜ 寄件：製作A → 收件：人類
- 類型：交付＋換版
- 任務：T-036
- 內容：
  - 依本人「測試換版」：
    - 全套測試第一次 214/215，失敗的是新測試本身算錯字數（「秘密 password」是 11 個字，不是 13）。修正後 **215/215 通過**（6f222ce）。README 測試數字已更新。
    - 打包：git archive 匯出 6f222ce 的 source 到 build-1.5.67，69 個檔案雜湊相符。產出 KujiDesk-share-v1.5.67\KujiDesk.exe，58,968,009 bytes，SHA-256 5d59819e95353f732b8c2715b79ba62c8c96a8849e71d7071ce2a8bca84b8ec2。--self-test 為 ok=true。
  - 換版前：A 待命（20:47 因 Cloudflare 要求真人驗證而暫停監看），B、C 在監看，沒有排隊中的帳號。經 API shutdown 停掉 1.5.66，結束舊主視窗（PID 43264 整個程序樹），新增捷徑「一番賞助手 v1.5.67 遠端操作版」並啟動。
  - 結果：
    - 服務 1.5.67；新通知程序 40 秒內就緒，connected、panel_running、bot_connected 都是 true。
    - tailnet 上的 app.js 已包含操作模式。/api/input 用無效的 kind 檢查，回 400，代表路由存在；**沒有送出任何真的遠端操作**。
    - B、C 在監看。A 顯示 closed：A 在換版前就停在 Cloudflare 驗證、監看已暫停，新服務不會自動接回暫停中的帳號。A 的 Chrome（19231）仍在執行，可以從手機即時畫面通過驗證後再按查看或開始。
  - 未實測：iPhone 上的遠端點擊、捲動、文字輸入。
- 改動檔案：HANDOFF.md
- 狀態：完成（待本人實測）

### H-125 ｜ 2026-12-08 ｜ 寄件：製作A → 收件：人類
- 類型：功能＋修正
- 任務：T-037（手機主控台）
- 內容：
  - 依本人「我想把主控台做成一個小介面讓手機端也能使用」：
    - 手機面板右上新增「主控台」：
      - 全部開始、全部停止、全部配率。
      - 監看設定表單：張數、最短／最長秒數、賞數查詢間隔、重排的賞、前方人數上限、兩個勾選項。
      - GET／POST /api/settings 讀寫 Runtime 的 ui-settings.json，驗證規則跟主視窗相同。儲存後對已有設定的帳號送 config，保留各自的商品網址。
    - 帳號卡新增「更多」：開啟視窗（Chrome 未開時；等候上限 190 秒）、改名（最多 24 字）、清除任務（60 秒確認碼，跟離箱的確認碼不能互用），以及最近 30 筆事件，只有時間和文字。
    - 主視窗每秒檢查 ui-settings.json 的修改時間，被手機改過就重新載入表單；本人正在表單輸入時不覆蓋。
  - 修正既有問題：手機面板按「開始」之前只送 {id, action}。背景服務的 validate_config 會補預設值（70 張、2.2～4.5 秒、首頁網址），蓋掉本人的設定，而且沒有商品網址時開始會失敗。現在跟主視窗、Discord 一樣，送主視窗儲存的設定加上 detected_product_url。
  - 白名單：manager 依來源分開。DISCORD_ACTIONS 維持 6 種；REMOTE_ACTIONS 加上 open、label、config、reset。重啟帳號、navigate、inventory、focus、關服務仍然拒絕。
  - 版本 1.5.68；CHANGELOG、README、TAILSCALE_PANEL.md（第 3、5、8、9 節）、ARCHITECTURE.md 已更新，SOURCE-SHA256.json 已重算。
  - 測試：調整 3 項既有測試（state 改為含精簡事件、白名單、服務錯誤改用 stop），新增 Console 9 項、ServiceWhitelist 1 項、FollowRemoteSettings 1 項。只做了 py 語法與 node --check，**測試尚未執行**。
- 改動檔案：source/remote_panel.py、source/remote/app.js、source/remote/index.html、source/remote/style.css、source/manager.py、source/native_ui.py、source/ui_client.py、source/test_remote_panel.py、source/test_native_product_url.py、source/TAILSCALE_PANEL.md、source/ARCHITECTURE.md、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行全套測試，再決定是否打包換版到 1.5.68。
- 狀態：待審

### H-126 ｜ 2026-12-08 ｜ 寄件：製作A → 收件：人類
- 類型：交付＋換版
- 任務：T-037
- 內容：
  - 依本人「測試換版」：
    - 全套測試第一次 222/226，有 4 項失敗：
      - 2 項是測試預期寫錯：重排賞名會正規化成「D賞」，跟主視窗一致。
      - 2 項是程式改成每次都帶 timeout 參數。已改成只有「開啟視窗」才帶 timeout=190。
    - 修正後 **226/226 通過**（2be9989）。README 的測試數字、SOURCE-SHA256.json 已更新。
    - 打包：git archive 匯出 2be9989 的 source 到 build-1.5.68，69 個檔案雜湊相符。產出 KujiDesk-share-v1.5.68\KujiDesk.exe，58,975,174 bytes，SHA-256 c717f27a2dad0ac68603cdf823477ef7db7416ad504e1a1cda6057ce98d8c2d4。--self-test 為 ok=true。
  - 換版前：A closed（Chrome 未開），B、C 在監看新箱，沒有排隊中的帳號。
  - 換版：經 API shutdown 停掉 1.5.67，結束舊主視窗程序樹（PID 45172），新增捷徑「一番賞助手 v1.5.68 手機主控台版」並啟動。
  - 結果：
    - 服務 1.5.68；B、C 繼續監看；Chrome 19231～19233 都還在。
    - discord-status 顯示 connected、panel_running、bot_connected 都是 true。
    - tailnet 上的 app.js 已包含主控台，GET /api/settings 回 200，讀到本人的設定。**沒有從手機送出任何儲存或操作**。
  - 未實測：iPhone 上主控台的排版、儲存設定、全部操作、更多（開啟視窗、改名、清除任務）。
- 改動檔案：HANDOFF.md
- 狀態：完成（待本人實測）

### H-127 ｜ 2026-12-08 ｜ 寄件：製作A → 收件：人類
- 類型：功能
- 任務：T-038（手機重新整理 Chrome 頁面）
- 內容：
  - 依本人「手機端要有重新整理按鈕」，並經詢問確認要重新整理的是「電腦上的 Chrome 頁面」：
    - remote_panel.py 新增 POST /api/page-reload，用 CDP Page.reload 對該帳號 Chrome 目前的頁面按 F5，不限箱頁。
    - 條件（page_reload_block）：
      - Chrome 已開。
      - 帳號階段是 closed 或 idle，也就是沒有任務。
      - 網址是 http(s)，而且不是 /Form/Order/ 訂單頁。
      - 按下時會重新向服務讀取狀態再檢查。不符合回 409，3 秒內重複按回 429。
    - 監看、排隊、輪到、操作中一律不行，維持「不繞過網站限制」：輪到頁和訂單頁網站禁止重整。箱頁排隊時仍用原本的「重整」。
    - 每次成功都記在 remote-input.jsonl，kind 為 reload。
    - 頁面：帳號卡在 canPageReload 且沒有「重整」時，顯示「重新整理」。
  - 版本 1.5.69，CHANGELOG、README、TAILSCALE_PANEL.md 已更新，SOURCE-SHA256.json 已重算。
  - 測試新增 PhoneF5 3 項：規則、路由與頻率限制、稽核、state 旗標。只做了語法檢查，**測試尚未執行**。
- 改動檔案：source/remote_panel.py、source/remote/app.js、source/test_remote_panel.py、source/TAILSCALE_PANEL.md、source/manager.py、source/native_ui.py、source/ui_client.py、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行全套測試，再決定是否打包換版到 1.5.69。
- 狀態：待審

### H-128 ｜ 2026-12-08 ｜ 寄件：製作A → 收件：人類
- 類型：測試＋打包（換版暫緩）
- 任務：T-038
- 內容：
  - 依本人「測試換版」：
    - 全套測試 **229/229 通過**（9478565，README 已更新測試數字）。
    - 打包：git archive 匯出 9478565 的 source 到 build-1.5.69，69 個檔案雜湊相符。產出 KujiDesk-share-v1.5.69\KujiDesk.exe，58,976,804 bytes，SHA-256 f03fcf5a4156e96fe80c5efae40e175dd7e0a9866ac3ec072147652b53d75788。--self-test 為 ok=true。
  - **換版暫緩**：換版前檢查，C 已確認排隊（前方 10 人），A、B 在監看。依「不得中斷監看或網站隊伍」，沒有停掉 1.5.68。
- 改動檔案：README.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：決定要等 C 排完再換，還是現在直接換。
- 狀態：待決定

### H-129 ｜ 2026-12-08 ｜ 寄件：製作A → 收件：人類
- 類型：換版
- 任務：T-038
- 內容：
  - 本人先回「等輪到後再換」，隨後中斷並改為「換版」，依此在 C 排隊中直接換版（本人明確指示）。
  - 換版前：A、B 在監看，C 已確認排隊（前方 10 人）。
  - 換版：經 API shutdown 停掉 1.5.68，結束舊主視窗程序樹（PID 43032），新增捷徑「一番賞助手 v1.5.69 手機重新整理版」並啟動。
  - 結果：
    - 服務 1.5.69；Chrome 19231～19233 都還在。discord-status 顯示 connected、panel_running、bot_connected 都是 true，panel_error 為 null。
    - tailnet 上的 app.js 已包含 pageReload。
    - 剛啟動時 B、C 短暫顯示 uncertain，約 1 分鐘內自動接回：
      - A、B 回到選箱列表，重新監看新滿箱（基準 01807）。
      - C「已自動接回專用 Chrome 並接續原本的工作」，仍是排隊中，前方 10 人，隊伍沒有中斷。
  - **沒有從手機送出任何重新整理或操作**。
  - 未實測：iPhone 上的「重新整理」按鈕。
- 改動檔案：HANDOFF.md
- 狀態：完成（待本人實測）

### H-130 ｜ 2026-12-08 ｜ 寄件：製作A → 收件：人類
- 類型：修正
- 任務：T-039（切回視窗誤判多個視窗）
- 內容：
  - 本人回報 B 按「切回視窗」出現「未找到此帳號唯一的 Chrome 主視窗，請確認是否開了多個視窗」。
  - 調查（只讀）：
    - 事後 A、B、C 各自只有 1 個可見的 Chrome_WidgetWin_1 視窗（B 是最小化），find_account_window 三個都通過。
    - 判斷是按下當時 Chrome 有暫時的附屬視窗（網址列下拉、權限／下載提示等，類別同為 Chrome_WidgetWin_1），被算成第二個視窗。
  - 依本人「修正」：
    - windows_focus.find_account_window 跳過「有擁有者（GW_OWNER）」或「WS_EX_TOOLWINDOW」的視窗，只算主視窗。程序與設定檔、偵錯埠的核對不變。
    - 錯誤訊息分成「找不到主視窗，請稍後再按」與「開了 N 個視窗，請關掉多的」。
    - 在本機實際 Chrome 上執行新的判斷（只讀，不切換視窗），A、B、C 都正確找到主視窗。
  - 版本 1.5.70，CHANGELOG、README 已更新，SOURCE-SHA256.json 已重算。
  - 測試：既有假 API 補上 GetWindow／GetWindowLongW 預設值，新增 2 項（略過附屬視窗、兩種錯誤訊息）。**測試尚未執行**。
- 改動檔案：source/windows_focus.py、source/test_windows_focus.py、source/manager.py、source/native_ui.py、source/ui_client.py、README.md、CHANGELOG.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行全套測試，再決定是否打包換版到 1.5.70。
- 狀態：待審

### H-131 ｜ 2026-12-08 ｜ 寄件：製作A → 收件：人類
- 類型：測試與換版
- 任務：T-039（1.5.70）
- 內容：
  - 依本人「測試換版」執行全套測試：**231/231 通過**（README 已更新，5b9a237）。
  - 打包 build-1.5.70：來源雜湊與 SOURCE-SHA256.json 一致（69 檔），--self-test ok，KujiDesk.exe SHA-256 b09ce322ffac779e6a812a7ba4d6eec00cbd5b331294923d7f09c8c4db762ec6。
  - 換版前確認 A、B、C 都是 watching，沒有排隊中的帳號。關服務、關舊主視窗，用新捷徑「一番賞助手 v1.5.70 切回視窗修正版」啟動。
  - 換版後：服務 1.5.70；A、C 自動接回並繼續監看；手機面板 200；CDP 19231～19233 都在。
  - **問題**：B 在關服務的瞬間（23:24:49～52）剛好在做 Cloudflare 自動重新整理，存檔成 idle、resume 為空，所以新服務沒有自動接回 B（顯示 closed）。B 的 Chrome 沒關，仍在選箱列表。
    - 處理：用 B 原本存檔的設定送 open（接回 Chrome）再送 start，等同按「開啟」「開始」。之後 A、B、C 都是 watching，基準 BOX-01816。B 中斷約 4 分鐘。
    - 建議後續：關服務時若帳號正在 Cloudflare 自動重新整理，應仍保存為可接續的監看狀態；或換版前多確認一次沒有帳號處於驗證重新整理中。尚未修正。
  - 尚未驗證：實際按「切回視窗」時的新判斷（只在換版前做過只讀檢查）。
- 改動檔案：README.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：之後按 B 的「切回視窗」確認不再誤報；決定是否修正「Cloudflare 重新整理中關服務會失去接續」。
- 狀態：待審

### H-132 ｜ 2026-12-08 ｜ 寄件：製作A → 收件：人類
- 類型：修正
- 任務：T-040（Cloudflare 驗證中重啟會失去接續）
- 內容：
  - 依本人「修正」處理 H-131 發現的問題：check_cloudflare 會把階段改成 idle／uncertain 並存檔，原本 resume 只看 resume_mode（此時為空），重啟後就不會自動接回。
  - 修正：
    - Account 新增 cloudflare_resume。check_cloudflare 記下這次暫停後要接續的 watch／queue。
    - persist 寫入 saved_resume()：resume_mode，或「仍在 Cloudflare 暫停中」時的 cloudflare_resume。本人按查看或開始（cloudflare_paused 變 False）後就不再記住。
    - reattach 執行期間設 reattach_mode。接回的是監看（watch），且頁面仍在驗證（階段 idle／closed）時，照監看的原規則處理：重新整理一次，之後只讀頁面等待，通過後接續。排隊（queue）接回時不新增自動重新整理，仍只通知（輪到頁禁止重整的規則不變）。
  - 版本 1.5.71。CHANGELOG、README 已更新，SOURCE-SHA256.json 已重算（6 檔變更）。
  - 測試：test_auto_resume.py 新增 RestartDuringCloudflareTests 4 項（監看／排隊暫停中重啟會記住；從待命暫停或本人已操作就不記住；接回監看遇到驗證會繼續等待；接回排隊遇到驗證不重新整理）。**測試尚未執行**（依規則先問）。
- 改動檔案：source/account.py、source/account_cloudflare.py、source/test_auto_resume.py、source/manager.py、source/native_ui.py、source/ui_client.py、CHANGELOG.md、README.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行全套測試，再決定是否打包換版到 1.5.71。
- 狀態：待審

### H-133 ｜ 2026-12-08 ｜ 寄件：製作A → 收件：人類
- 類型：測試與換版
- 任務：T-040（1.5.71）
- 內容：
  - 依本人「測試換版」執行全套測試：**235/235 通過**（README 已更新，427f808）。
  - 打包 build-1.5.71：來源雜湊與 SOURCE-SHA256.json 一致（69 檔），--self-test ok，KujiDesk.exe SHA-256 cf6779bb7de45cff8ef9c2f94c990a56940bdac00bc24874725d20e401a47221。
  - 換版：
    - 舊版 1.5.70 仍有存檔漏洞，所以關服務的同一個程式裡先再確認 A、B、C 都是 watching、沒有 Cloudflare，才送 shutdown。
    - 關閉後三個 job 檔都是 phase watching。關舊主視窗，用新捷徑「一番賞助手 v1.5.71 驗證中重啟不掉線版」啟動。
  - 換版後：
    - 服務 1.5.71，A、B、C 都自動接回並監看。
    - CDP 19231～19233 都在。
    - 手機面板與 Discord 約 1 分鐘後恢復（panel_running、connected），面板 200。
  - 尚未驗證：
    - 「驗證中重啟」實際情境（這次換版沒有遇到 Cloudflare）。
    - 實際按「切回視窗」的新判斷。
- 改動檔案：README.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：遇到時留意驗證中重啟能否自動接回，按 B 的「切回視窗」確認不再誤報。
- 狀態：待審

### H-134 ｜ 2026-12-09 ｜ 寄件：製作A → 收件：人類
- 類型：整理
- 任務：T-041（依外部評分 7.5/10 的缺點優化）、T-008
- 內容：
  - **主倉庫救回**：
    - 2026-12-09 01:26，`Desktop\kuji-desk\kuji-desk-v1.5.13`（主倉庫）連同 20 個 build 資料夾被移到資源回收筒。
    - `feature/T-033-discord-and-panel` 有 36 個提交只存在這份，沒有推送過。
    - 依本人「還原 repo」從資源回收筒還原，git fsck 無錯誤，worktree 恢復。build 資料夾仍在資源回收筒，沒有還原。
    - 依本人同意，把 `feature/T-033-discord-and-panel` 推到 GitHub 當備份（main 未推送）。
  - **倉庫衛生**（77ebd37）：
    - 移除 `source/manager.py.bak`、`.bak2`、`native_ui.py.bak`；`.gitignore` 加入 `*.bak`。
    - AGENTS.md：版本列更新；製作A 分支改為 feature／fix；新增 4.1「工作區、分支與打包資料夾」：唯一主倉庫、換版後推分支備份、清資料夾前確認已推送、未合併分支上限 2 條、build 只留目前版與前一版、同日小修合併成一版、換版紀錄分「實機已確認／尚未確認」。
    - `Desktop\kuji-desk` 根目錄（不在 git 內）：舊的 AGENTS.md 改名為 `AGENTS.舊版-2026-11-26.md`，HANDOFF.md 改名為 `HANDOFF.舊版-H034.md`，原位置改成指向主倉庫的說明。根目錄的 `source\` 是舊副本，沒有動。
  - **T-008 定案**：製作A 在主線用 `H-<流水號>`；設計B／寫手C 在分支用 `HB-`／`HC-`。新增 `source/test_handoff_ids.py` 檢查不重複與格式（build 資料夾沒有 HANDOFF 時略過）。目前 134 筆無重複。
  - **拆分 native_ui.py**（1.5.72，功能不變）：
    - 921 行 → 610 行。Discord 設定視窗移到 `native_discord.py`（DiscordSettingsMixin），執行紀錄視窗移到 `native_logs.py`（LogsMixin），顏色移到 `ui_theme.py`。
    - NativeUI 繼承兩個 mixin，呼叫端（desktop.py 自我檢查、按鈕）不用改。
    - 搬移的程式逐行比對過，只差版本號與 class 那一行。py_compile 通過，靜態檢查沒有未定義名稱。
  - 文件：ARCHITECTURE、AI_CONTEXT、README（source 與根目錄）、CHANGELOG 已更新，SOURCE-SHA256.json 已重算（70 檔）。
- 跳過／未處理：
  - `web/` 舊網頁面板（評分提到的舊架構痕跡）仍保留，因為本機 API 與自我檢查還在用，移除要另開任務。
  - 已合併的舊分支沒有刪除（要人類同意）：本機 `feature/T-021`、`feature/T-030-tailscale`、`feature/T-032-panel-autostart`、`fix/T-031-notifier-save`；GitHub `dev`、`design/T-002`、`design/T-009`、`feature/T-015`、`feature/T-019`、`feature/T-021`。未合併：`design/T-026`（1 個提交）、`origin/feature/T-020`（2 個提交）、本機 `dev`。
  - 合併到 main：等全套測試通過後再做（main 可快轉）。
- **測試尚未執行**（依規則先問）。1.5.72 尚未打包換版。
- 改動檔案：.gitignore、AGENTS.md、HANDOFF.md、CHANGELOG.md、README.md、SOURCE-SHA256.json、source/native_ui.py、source/native_discord.py、source/native_logs.py、source/ui_theme.py、source/test_handoff_ids.py、source/ARCHITECTURE.md、source/AI_CONTEXT.md、source/README.md、source/manager.py、source/ui_client.py；刪除 source/*.bak*
- 需要對方做什麼：
  - 人類：同意後執行全套測試；通過後合併到 main、打包換版 1.5.72；決定是否刪除上列已合併分支、清空資源回收筒中的舊 build 資料夾。
- 狀態：待審

### H-135 ｜ 2026-12-09 ｜ 寄件：製作A → 收件：人類
- 類型：測試、合併與換版
- 任務：T-041（1.5.72）
- 內容：
  - 依本人「測試合併換版」執行全套測試：**237/237 通過**（含 test_handoff_ids 2 項；README 已更新，8d0a737）。
  - 合併：主倉庫 `kuji-desk-v1.5.13` 切到 `main`，快轉合併 `feature/T-033-discord-and-panel`（8d0a737）。main 比 origin/main 多 39 個提交，**main 尚未推送**。
  - 打包 build-1.5.72（從 main 匯出）：來源雜湊與 SOURCE-SHA256.json 一致（70 檔），--self-test ok（含 discord_settings，搬到 native_discord.py 的視窗能開），KujiDesk.exe SHA-256 76aa4155c29fef508d59cba25236fa2c08cbaad270d3aa086d6d1025b2455437。
  - 換版前：A、B watching，C idle（頁面未顯示個人隊伍），沒有排隊中的帳號。關服務後 job 檔與畫面一致。新捷徑「一番賞助手 v1.5.72 整理版」。
  - 換版後：
    - 服務 1.5.72；A、B 自動接回監看；手機面板 200，Discord connected；CDP 19231～19233 都在。
    - C 原本是待命（已接 Chrome），重啟後顯示未開啟（待命帳號不自動接回，屬既有行為）。用 C 存檔的設定送 open 接回 Chrome（不換頁、不開始監看），回到待命。
- 實機已確認：換版後監看接續、面板與 Discord 恢復、自我檢查能開 Discord 設定視窗。
- 尚未實機確認：主視窗的「執行紀錄」與「DC Webhook 設定」按鈕（拆分後）、切回視窗修正（1.5.70）、Cloudflare 驗證中重啟（1.5.71）。
- 改動檔案：README.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：在主視窗按一次「執行紀錄」與「DC Webhook 設定」確認正常；決定是否推送 main、刪除 H-134 列出的已合併分支。
- 狀態：待審

### H-136 ｜ 2026-12-09 ｜ 寄件：製作A → 收件：人類
- 類型：發布
- 任務：T-041
- 內容：依本人「推送 main」，把 main 推到 GitHub（8551e09..7081701，39 個提交，含 1.5.64～1.5.72）。這筆紀錄另外快轉到 main 並一起推送。未建立 GitHub Release（公開 Release 仍是 1.5.63）。
- 改動檔案：HANDOFF.md
- 需要對方做什麼：人類：決定是否發布 1.5.72 的 GitHub Release、刪除 H-134 列出的已合併分支。
- 狀態：完成

### H-137 ｜ 2026-12-09 ｜ 寄件：製作A → 收件：人類
- 類型：功能
- 任務：T-042（排隊中定時查籤數並重新查看）
- 內容：
  - 本人要求「查詢籤數順便跑一次重新確認」「30秒跑一次」。
  - 做法：
    - manager 新增 RECHECK_SECONDS = 30 與 recheck_loop（服務啟動時建立，與 reattach_loop 並列）。
    - 每輪對每個帳號呼叫 Account.periodic_recheck()：先 query_inventory_api()，再 inspect_current()。
  - 只在 phase == waiting、頁面在箱頁（DETAIL_PATH）、沒有 Cloudflare 暫停、沒有售完接續或離箱任務、帳號鎖沒被佔用時才做。
  - 不做的情況：
    - 輪到（ready）不做：可能在付款頁，inspect 可能把狀態改成待命。
    - 查籤數後若已輪到、售完或觸發離箱，就不再 inspect。
  - inspect_current 會先停掉排隊監看。若中途失敗（非 Cloudflare），立即重新建立 observe_queue，避免隊伍沒人看；同樣的錯誤只記一次事件。
  - 籤數查詢改用帳號共用的 inventory_api_at（monotonic）。inspect 重啟的 observer 不會立刻再查一次；主視窗自動查詢也會讓 observer 跳過。從未查過時仍會立刻查（行為同前）。
  - 「配率」按鈕（api_inventory）不變。主視窗的自動籤數更新也走 api_inventory，若在那裡加 inspect，會變成照主視窗的間隔跑，所以不加。
  - 新增 test_recheck.py 7 項。版本 1.5.73，CHANGELOG、README、AGENTS 版本列已更新，SOURCE-SHA256.json 已重算。
- **測試尚未執行**（依規則先問）。
- 網站負擔：每個排隊帳號每 30 秒多一次箱頁查詢（設定允許的最短間隔本來就是 30 秒），頁面本身只讀不重整。
- 改動檔案：source/manager.py、source/account.py、source/account_inventory.py、source/account_queue.py、source/test_recheck.py、source/native_ui.py、source/ui_client.py、CHANGELOG.md、README.md、AGENTS.md、SOURCE-SHA256.json、HANDOFF.md
- 需要對方做什麼：
  - 人類：同意後執行全套測試，再決定是否打包換版到 1.5.73。
- 狀態：待審

### H-138 ｜ 2026-12-09 ｜ 寄件：製作A → 收件：人類
- 類型：測試、合併與換版
- 任務：T-042（1.5.73）
- 內容：
  - 依本人「測試換版」執行全套測試：**244/244 通過**（含 test_recheck 7 項；README 已更新，481cb90）。
  - main 快轉到 481cb90。從 main 打包 build-1.5.73：來源雜湊一致（71 檔），--self-test ok，KujiDesk.exe SHA-256 877e2c5c518d343ade24955263f07694320abbd91b68a4da4b198ac2ad041a66。
  - 換版前 A、B、C 都是 watching，沒有排隊中的帳號；關服務後 job 檔都是 watching。新捷徑「一番賞助手 v1.5.73 定時重新查看版」。
  - 換版後：服務 1.5.73，A、B、C 自動接回監看；手機面板 200，Discord connected；CDP 19231～19233 都在。
  - 依 AGENTS 4.1，build 資料夾保留 1.5.73 與 1.5.72；1.5.71 列為可刪，等人類同意。
  - main 與工作分支尚未推送到 GitHub（等人類同意）。
- 實機已確認：換版後三個帳號接回監看、面板與 Discord 恢復。
- 尚未實機確認：
  - 排隊中每 30 秒查籤數並重新查看（換版時沒有帳號在排隊）。
  - 主視窗「執行紀錄」「DC Webhook 設定」（1.5.72 拆分）、切回視窗（1.5.70）、驗證中重啟（1.5.71）。
- 改動檔案：README.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：下次排隊時看執行紀錄是否每 30 秒出現「已查詢最新籤數」，且隊伍正常；決定是否推送；同意後可刪 build-1.5.71。
- 狀態：待審

### H-139 ｜ 2026-12-09 ｜ 寄件：製作A → 收件：人類
- 類型：發布／整理
- 任務：T-042、T-041
- 內容：
  - 依本人「推送」：main 與 feature/T-033-discord-and-panel 推上 GitHub。
  - 依本人「刪掉 build-1.5.71」：已移到資源回收筒（依 4.1 只留 1.5.73、1.5.72）。
  - 依本人「刪掉已合併的舊分支」：刪除本機 feature/T-021、feature/T-030-tailscale、feature/T-032-panel-autostart、fix/T-031-notifier-save；刪除 GitHub dev、design/T-002、design/T-009、feature/T-015、feature/T-019、feature/T-021。未合併的 design/T-026（本機與 GitHub）、GitHub feature/T-020 保留。
  - 依本人「在 GitHub 發布新版」：
    - AGENTS.md、README.md 的公開 Release 改為 1.5.73（9f46c2c，只改文件），推送 annotated tag v1.5.73。
    - 本機沒有 gh，沿用 H-104 的方式：以 git credential fill 取得 git 已存的憑證，只在單次腳本內使用，沒有顯示、沒有存檔，腳本用完即刪。
    - 透過 GitHub API 建立 Release「v1.5.73 定時重新查看版」並設為 latest；發布說明 build-1.5.73elease-notes-v1.5.73.md（彙整 1.5.64～1.5.73）。附件 KujiDesk-v1.5.73.zip，58,475,402 bytes。
  - 核對：匿名下載附件，SHA-256 420d372bdb44139fad8a99e70d8bbb0794d65f6fc00be54a3a2e1f56a8210c34，與本機相符；releases/latest 指向 v1.5.73。zip 內 KujiDesk.exe 的 SHA-256 為 877e2c5c…ad041a66（同 H-138）。
  - 注意：tag 指向的 9f46c2c 比打包用的來源多一個純文件 commit，程式碼完全相同。
  - Release：https://github.com/eason66225/kuji-desk-v1.5.13/releases/tag/v1.5.73
- 尚未實機確認：排隊中每 30 秒查籤數並重新查看（同 H-138）。
- 改動檔案：AGENTS.md、README.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：在 GitHub 確認 Release 頁面；資源回收筒內的舊 build（1.5.51～1.5.71）要不要清空由你決定。
- 狀態：完成

### H-140 ｜ 2026-12-10 ｜ 寄件：製作A → 收件：人類
- 類型：整理
- 任務：T-041
- 內容：
  - 依本人「改成固定捷徑」：
    - 新增資料夾連結 `Desktop\kuji-desk\current`（junction）→ `build-1.5.73\KujiDesk-share-v1.5.73`。
    - 新增桌面捷徑「一番賞助手.lnk」→ `current\KujiDesk.exe`，參數 `--runtime "C:\Users\eason\AppData\Local\KujiDesk-T019"`，工作目錄 `current`。核對：捷徑目標經連結解析後的 SHA-256 為 877e2c5c…ad041a66，與 1.5.73 相同。
    - 舊捷徑「一番賞助手 v1.5.73 定時重新查看版.lnk」已移到資源回收筒。
    - AGENTS.md 4.1 新增「固定捷徑」：換版改為切換 `current` 連結，不再建立新捷徑；舊版主視窗依參數辨認，不依資料夾。
  - 正在執行的 1.5.73 與三個帳號沒有中斷（沒有重開程式）。
- 尚未實機確認：用新捷徑開啟程式（下次開啟或下次換版時確認）。
- 改動檔案：AGENTS.md、HANDOFF.md（`current`、捷徑不在 git 內）
- 需要對方做什麼：
  - 人類：下次開程式時改用桌面「一番賞助手」；同意後推送 main。
- 狀態：完成

### H-141 ｜ 2026-12-13 ｜ 寄件：製作A → 收件：人類
- 類型：整理
- 任務：—（規則文件）
- 內容：
  - 依本人「把規則.MD整理一下」「通通修正並簡化」，重寫 AGENTS.md：267 行減為約 140 行，章節重排為專案、安全底線、角色、目錄、Git、開發打包換版、溝通、設計語氣、精簡原則、修改紀錄。
  - 合併重複：安全與測試規則集中在新第 2 節（原第 5 節與 9.5 重複）；角色細則併成一張表加例外說明。
  - 修正與現況不符：
    - 測試：原文「近期不執行離線／模擬測試」改為「跑測試前先問人類；只宣稱實際跑過的結果」。
    - 設計B：刪除第 1 節「不再修改 source/」，統一為「預設只動 /design，受指派開發時依授權範圍」。
    - 版本列不再寫死，改為「見 README 版本表」，之後發布不必再改 AGENTS.md。
    - 目錄樹刪除不存在的 content/marketing.md 等檔名，只列資料夾與擁有者。
    - venv：原文「在 source/ 建 .venv」改為實際使用的 Documents\Codex\…\kuji-manager\venv。
    - 換版步驟改成編號清單，內容不變。
  - 刪除的條文：原第 7 節第 6 點「回覆人類時第一行先寫『我是［代號］，已讀 AGENTS.md／HANDOFF.md（最新紀錄 ID）』」，以及「給 Codex 的注意」整段（內容已併入角色說明）。如果要保留開場聲明，請告訴我，我再加回去。
  - 沒有改動 source/，所以不必重算 SOURCE-SHA256.json。已在 main commit，未推送。
- 改動檔案：AGENTS.md、HANDOFF.md
- 需要對方做什麼：
  - 人類：檢視新規則；決定是否推送 main（目前 main 比 GitHub 多 2 個 commit，含 H-140）。
- 狀態：待審
