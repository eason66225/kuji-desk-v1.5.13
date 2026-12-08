"""Colors shared by the Tk windows (split out of native_ui.py in 1.5.72)."""
BG='#10151c'; PANEL='#18212c'; TEXT='#eef3f8'; MUTED='#a0aec0'; LIME='#d7f896'
RED='#e05252'; GREEN='#38a169'
# T-007: 綠／紅底按鈕的文字色。白字對比僅 3.25:1／3.82:1，低於 WCAG AA 4.5:1；
# 改用此深色後分別約 5.65:1／4.80:1。
ON_ACCENT='#10151c'
# T-009: 監看鈕停用時的中性底與文字。沿用綠／紅底配共用灰字只有 1.40:1／1.19:1，
# 幾乎讀不到；改用這組後為 5.44:1，並以一般游標表明不可操作。
DISABLED_BG='#283648'
DISABLED_FG='#A0AEC0'
COLORS={'A':'#8bb9ff','B':'#d7f896','C':'#ffbe84'}
