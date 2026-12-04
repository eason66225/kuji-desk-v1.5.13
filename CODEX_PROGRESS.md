# T-019 續接摘要

目標：切回帳號Chrome時從背景彈到前方。
已完成：UI47使用windows_focus.py核對偵錯埠PID／Chrome程序／專用設定檔及唯一HWND，由Tk主執行緒直接還原／啟用並檢查前景；移除ASFW_ANY。
驗證：4項經本人核准的離線測試全部通過（0.006秒）；唯讀找到A/B/C不同HWND；語法、打包與diff檢查完成。未真實執行置前。
已套用GUI47，背景服務46、PID81996前後不變，三帳號opened。桌面有v1.5.47捷徑。
下一步：本人在其他應用遮住Chrome／Chrome最小化時按切回驗收；若失敗查47提示，不把mock通過視為實機成功。無待執行程式任務，無服務重啟授權。
Git：feature/T-019、PR #5，最新交付紀錄H-061；不合併main。不使用電腦操作技能。
Python：C:/Users/eason/Documents/Codex/PrintLab/Runtime/kuji-manager/venv/Scripts/python.exe。
