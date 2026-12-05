# T-020 找箱 API 探查（2026-12-05）

目前未取得「回傳箱子列表的 JSON API」證據。不能據此斷言網站沒有，也不能宣稱已改成 API 找箱或比較過速度。

## A正常選箱列表補查

本人提供A帳號後，已在原分頁的正常SelectBox列表完成唯讀補查，分頁網址前後不變：

- DOM直接含100個 `.selectbox__box-list-item`，有正常列表容器。
- 排序選單 `ctl00_ContentPlaceHolder1_ddlSortType` 的change事件是 `__doPostBack`；屬ASP.NET頁面回送機制。
- 列表專用 `/Js/lottery/SelectBox.js` 為76行，沒有fetch、ajax、XMLHttpRequest、WebSocket、HTTP URL或.aspx呼叫字樣。SHA-256 `1d9581c61a71c3bdd12a6b15548fc75f293e65b64c2670229c9eeec896fd82a3`。
- 獨立工具10秒內收集46份同源腳本，0份讀取失敗；看到2筆SelectBox列表HTTP200、text/html的Fetch回應。此時助手也在使用背景fetch；不能把這2筆當成網站原生JSON請求。
- 同頁共用程式也組出SelectBox.aspx底下的順位／加入／退出路徑，屬靜態字面量，沒有呼叫驗證，不代表列表JSON API。
- REA補查Evidence：`ev_ed3ef43e40fd95f96aed80495e8b088a75d6673155a57e43876555d40459302a`；該次同源可歸屬腳本36份，47份異源及11份無法歸屬來源的腳本排除，未截斷；不與工具包含來源判定不同的46份混稱完整網站覆蓋。

**可支持的判斷**：本次觀察的找箱資料直接存在伺服器回傳HTML，目前沒有可替換現有fetch_boxes的JSON列表API證據。不能排除未載入、動態組合或其他來源的接口，也沒有做速度比較。

## 初始詳情頁觀察

- A／B／C 的既有本站分頁均為 `SelectBoxDetail.aspx`。未導航、點擊或退出隊伍。
- REA 對 A 被動觀察取得 38 份同源已載入腳本。選擇性掃描可確認下列接口字面量；這是腳本證據，不等於本輪呼叫成功。

| 路徑（皆在 `/Form/Product/SelectBoxDetail.aspx/` 下） | 用途 | 本輪是否送出 |
| --- | --- | --- |
| `GetLotteryBoxWaitCount` | 個人順位 | 否 |
| `GetLotteryBoxWaitCountWithInsertQueue` | 加入隊伍並查順位，會改狀態 | 否 |
| `DeleteWaitingLotteryBox` | 退出隊伍，會改狀態 | 否 |

- 同頁有 `wss://on-line.1kuji.com/_webapi/LotteryBoxQueue`。它是隊伍連線證據，並非全商品箱子列表 API。
- 使用 A 登入頁內的背景 GET 讀同商品選箱列表，實際 HTTP 200 最終網址仍是箱子詳情頁；原分頁網址未變。不能拿回應當正常列表。
- 不帶登入的獨立列表 GET 回 HTTP 403；停止此途徑，沒有繞過驗證／限制。
- 舊本機研究的 `list-public.html` 為登入頁，`page-0.html`、`page-1.html` 為箱子詳情，均沒有箱子列表項目；不能當作列表 API 的否定證據。私人原始擷取不交付。

## 證據與限制

- 目標發現：`ev_b4168481d7eb1791c92dccfe0e149b5521f37e2d6d06a145b21b18f6a43ff1f5`。
- 被動腳本觀察：`ev_9054480c2fb25ccdfa041080762cf3309f24dd02b1e8f6c70b0654fa545bf6e6`。
- 該被動視窗約 1.2 秒，沒有捕獲新的網路請求；不含連線前流量。另有 46 份異源及 15 份無法歸屬來源的腳本被排除，未宣稱完整網站覆蓋。
- 觀察到的同頁內嵌腳本 SHA-256：`06c2a16242b16cbfb6cb2b18cd4a0335c9d2630321dfde97c9b388e0e2973701`。
- REA 已結束自身資源；Chrome 與助手保持原狀。不保存或發布腳本原文、Cookie、使用者識別碼、登入或訂單資料。

## 獨立探查工具

來源：`source/probe_box_api.py`。獨立執行，不啟動助手服務、不寫助手 Runtime、不送出任何候選接口，也不使用舊研究中會關 Chrome 的工具。

本機分享資料夾：`KujiBoxApiProbe-T020`，含 `KujiBoxApiProbe.exe` 與 `Inspect-A.cmd`／`Inspect-B.cmd`／`Inspect-C.cmd`。執行對應帳號的啟動檔，被動觀察 10 秒後保留結果視窗。

最好在該帳號自然回到「選箱列表」後執行。帳號仍在箱子詳情頁時也能讀腳本，但輸出 `listPageObserved: false`，不足以判定有無找箱 API；不需為探查放棄現有順位。

輸出欄位：

- `staticCandidates`：同源腳本內直接寫出的接口路徑與行號；全數 `verifiedAsBoxList: false`。
- `mayMutate`：名稱含新增／刪除／取消等字樣的警示，不能當成完整副作用分類。
- `observedResponses`：附加後的同源接口／列表回應路徑、狀態碼與 MIME 類型；不含請求參數、標頭或回應內容。
- `pageUnchanged`：探查前後分頁網址相同與否；網址由本人或網站改變也會是 false，工具本身不導航。

命令：

```powershell
python probe_box_api.py --account A --seconds 10
python probe_box_api.py --account A --seconds 10 --output C:/Temp/kuji-probe-new.json
```

輸出檔必須不存在。程式不輸出原始腳本、URL 查詢值、Cookie 或使用者 ID；只掃同源字面量，不保證發現動態拼接或跨來源 API。

回歸：`python -m unittest test_probe_box_api -v`，共 3 項，本輪取得本人同意後3/3通過（0.000秒）。語法檢查與打包不等於已找到接口。

## 後續

A正常列表補查已完成，未發現列表JSON API。只有確認候選為唯讀、確實提供箱號／庫存、商品與分頁規則一致後，才準備獨立速度比較；目前沒有可比較的 API。
