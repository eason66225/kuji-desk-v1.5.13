# T-020 找箱API探查交付

目標：解析找箱API並提供獨立測試工具，不影響現有監看／隊伍。
分支feature/T-020，PR以feature/T-019為base。
完成：A正常選箱列表唯讀補查，DOM100箱、排序ASP.NET postback，SelectBox.js無網路呼叫；10秒觀察2筆HTML Fetch，沒有箱子列表JSON API證據。不能推論全站不存在API、不能宣稱速度更快。
工具source/probe_box_api.py只讀已載入同源腳本／被動metadata，不fetch候選。已打包KujiBoxApiProbe-T020/KujiBoxApiProbe.exe及Inspect-A/B/C.cmd。
驗證：py_compile、打包、diff通過，3項離線測試獲本人同意3/3通過。實機source版被動讀A列表已完成，EXE尚未另行執行。
報告design/T-020-box-api-findings.md；根HANDOFF H-063。未改服務、未重啟／導航／離箱／排隊。
後續：僅有新的候選證據時，先確認唯讀及箱號／庫存語意，再準備獨立對照；目前沒有可比較的JSON API。
Python C:/Users/eason/Documents/Codex/PrintLab/Runtime/kuji-manager/venv/Scripts/python.exe。
