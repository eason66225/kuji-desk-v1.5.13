"""一番賞網站的網址、常數與選箱頁解析。不操作瀏覽器。"""
import html
import re
import time
import unicodedata
from bs4 import BeautifulSoup
from urllib.parse import parse_qs, urlencode, urlparse

ORIGIN = 'https://on-line.1kuji.com'
LIST_PATH = '/Form/Product/SelectBox.aspx'
DETAIL_PATH = '/Form/Product/SelectBoxDetail.aspx'
ORDER_PATH = '/Form/Order/CartAndShipping.aspx'
FETCH_BOX_HTML = """async (url) => {
    if (location.href !== url) throw new Error('分頁網址已變更');
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
        const response = await fetch(url, {
            credentials: 'include',
            cache: 'no-store',
            signal: controller.signal
        });
        return {
            status: response.status,
            url: response.url,
            headers: { 'cf-mitigated': response.headers.get('cf-mitigated') || '' },
            html: await response.text()
        };
    } finally {
        clearTimeout(timeout);
    }
}"""
ACTIVE = {'watching', 'opening', 'submitting', 'waiting', 'ready', 'uncertain', 'leaving'}
FETCH_QUEUE_JSON = r'''async (expectedUrl) => {
    if (location.href !== expectedUrl) throw new Error('分頁網址已變更');
    const user = document.documentElement.innerHTML.match(/userId\s*:\s*['"]([^'"]{1,80})['"]/);
    if (!user) throw new Error('頁面未提供查詢身分');
    const url = new URL(location.href);
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 15000);
    try {
        const response = await fetch(url.origin + url.pathname + '/GetLotteryBoxWaitCount', {
            method: 'POST', credentials: 'include', cache: 'no-store', signal: controller.signal,
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({userId:user[1], productId:url.searchParams.get('pid'),
                                  hashedDisplayId:url.searchParams.get('lbdid')})
        });
        return {status:response.status, url:response.url,
                headers:{'cf-mitigated':response.headers.get('cf-mitigated') || ''},
                text:await response.text()};
    } finally { clearTimeout(timeout); }
}'''
LABELS = {'closed':'未開啟', 'idle':'待命', 'watching':'監看新箱', 'opening':'開啟箱子',
          'recovering':'等待入場', 'leaving':'退出並重排中', 'submitting':'已觸發排隊', 'waiting':'已確認排隊', 'ready':'輪到你了', 'uncertain':'需要確認'}


def now():
    return round(time.time() * 1000)


def list_url(value):
    u = urlparse(html.unescape(str(value).strip()))
    q = parse_qs(u.query)
    pid = q.get('pid', [''])[0]
    if u.scheme != 'https' or u.netloc != 'on-line.1kuji.com' or u.path != LIST_PATH or not re.fullmatch(r'[A-Za-z0-9_]{1,80}', pid):
        raise ValueError('請貼上一番賞的選箱列表網址，需包含 pid。')
    page = q.get('pno', ['1'])[0]
    if not page.isdigit() or not 1 <= int(page) <= 9999:
        raise ValueError('選箱頁碼無效。')
    return ORIGIN + LIST_PATH + '?' + urlencode({'pid':pid, 'pno':page}), pid


def entry_url(value):
    value = html.unescape(str(value or ORIGIN).strip())
    u = urlparse(value)
    if u.scheme != 'https' or u.netloc != 'on-line.1kuji.com' or u.path not in {'', '/', LIST_PATH, '/Form/Product/ProductDetail.aspx', '/Form/Product/ProductList.aspx'}:
        raise ValueError('請貼上一番賞首頁、商品頁或選箱列表網址。')
    pid = parse_qs(u.query).get('pid',[''])[0]
    if pid and not re.fullmatch(r'[A-Za-z0-9_]{1,80}',pid):
        raise ValueError('商品PID格式無效。')
    if u.path == LIST_PATH and pid:return list_url(value)
    return u._replace(fragment='').geturl(), pid or None


def entry_limited(text):
    return '一時的に入場いただける人数を制限しております' in re.sub(r'\s+', '', text or '')


def detail_url(pid, target):
    return ORIGIN + DETAIL_PATH + '?' + urlencode({'shop':'0', 'pid':pid, 'lbdid':target['id'], 'sort':'', 'fil':'', 'udns':'', 'pno':'1'})


def parse_boxes(text):
    soup = BeautifulSoup(text, 'html.parser')
    boxes = []
    for item in soup.select('.selectbox__box-list-item'):
        link = item.select_one('a[class*="BOX-"]')
        amount = item.select_one('.selectbox__text--product-amount')
        waiting = item.select_one('.selectbox__text--product-waiting')
        classes = ' '.join(link.get('class', [])) if link else ''
        seq = re.search(r'(?:^|\s)BOX-(\d+)(?:\s|$)', classes)
        ident = re.search(r'(?:^|\s)([0-9A-F]{16})(?:\s|$)', classes, re.I)
        count = re.search(r'残\s*(\d+)\s*枚', amount.get_text()) if amount else None
        people = re.search(r'(\d+)\s*人', waiting.get_text()) if waiting else None
        if seq and ident and count:
            boxes.append({'seq':int(seq[1]), 'id':ident[1].upper(), 'amount':int(count[1]), 'waiting':int(people[1]) if people else None})
    if not boxes:
        page_text = soup.get_text(' ', strip=True)
        if (not soup.select_one('input[type="password"]') and 'くじ箱選択' in page_text
                and (soup.select_one('.selectbox__box-list') is not None
                     or re.search(r'くじ箱(?:がありません|はありません|が存在しません)', page_text))):
            return []
        raise ValueError('未讀到箱子。請檢查登入、驗證或網站訊息；監看已停止。')
    return boxes


def select_box(boxes, baseline, count):
    choices = [b for b in boxes if b['seq'] > baseline and b['amount'] == count]
    return min(choices, key=lambda b:(b['waiting'] if b['waiting'] is not None else float('inf'), -b['seq'])) if choices else None


PRIZE_LABEL = re.compile(r'(ラストワン賞|[A-Z]{1,8}賞|\d+賞)')
INVENTORY_SECONDS = 180   # Default interval for reading prize stock while queued.


def prize_key(label):
    """Award name a site label starts with, e.g. 'A賞' for 'A賞' or 'Ａ賞 フィギュア'."""
    match = PRIZE_LABEL.match(unicodedata.normalize('NFKC', str(label or '')).strip().upper())
    return match[1] if match else None


def parse_prize_labels(value):
    """'A, b、ラストワン' -> ['A賞', 'B賞', 'ラストワン賞']. Unknown names are refused."""
    items = value if isinstance(value, (list, tuple)) else re.split(r'[\s,，、/]+', str(value or ''))
    labels = []
    for item in items:
        text = unicodedata.normalize('NFKC', str(item)).strip().upper()
        if not text:
            continue
        if not text.endswith('賞'):
            text += '賞'
        if not PRIZE_LABEL.fullmatch(text):
            raise ValueError(f'看不懂賞名「{item}」：請輸入像 A,B 或 ラストワン，用逗號分隔。')
        if text not in labels:
            labels.append(text)
    if len(labels) > 20:
        raise ValueError('指定的賞最多 20 個。')
    return labels


def validate_requeue_rules(data):
    """The person's own auto-requeue rules (T-029): watched prizes, a queue limit, the stock interval."""
    ahead = data.get('requeueAhead')
    if ahead is None or str(ahead).strip() == '':
        ahead = None
    else:
        if isinstance(ahead, bool) or not str(ahead).strip().isdigit() or not 0 <= int(str(ahead).strip()) <= 99999:
            raise ValueError('前方人數上限需為 0–99999 的整數；留空代表不啟用。')
        ahead = int(str(ahead).strip())
    try:
        seconds = int(float(data.get('inventorySeconds', INVENTORY_SECONDS)))
    except (TypeError, ValueError):
        raise ValueError('賞數查詢間隔需為 30–1800 秒。') from None
    if not 30 <= seconds <= 1800:
        raise ValueError('賞數查詢間隔需為 30–1800 秒。')
    return {'requeuePrizes':parse_prize_labels(data.get('requeuePrizes')), 'requeueAhead':ahead,
            'inventorySeconds':seconds}


def validate_config(data):
    url, pid = entry_url(data.get('url', ''))
    count = int(data.get('count', 70))
    low, high = float(data.get('minSeconds', 2.2)), float(data.get('maxSeconds', 4.5))
    if not 1 <= count <= 1000 or not 2.2 <= low <= high <= 300:
        raise ValueError('張數需為 1–1000，隨機間隔需為 2.2–300 秒且最短不大於最長。')
    return {'url':url, 'pid':pid, 'count':count, 'minSeconds':low, 'maxSeconds':high,
            'autoResumeSoldOut':True,   # Always on (T-025 follow-up): only the person pauses monitoring.
            'entryRefresh':bool(data.get('entryRefresh', True)), **validate_requeue_rules(data)}


class CloudflarePaused(ValueError):
    pass


# Must differ from notifications.CLOUDFLARE_NOTICE: while the single automatic reload
# runs, no Discord message or popup is sent. Only a failed reload uses that notice.
CLOUDFLARE_RELOAD_NOTE = 'Cloudflare 驗證出現，3 秒後自動重新整理一次（不重複）。'
# shortcut: 這句必須與 notifications.py 的 CLOUDFLARE_NOTICE 完全一致，
# 否則 Cloudflare 通知的比對會失效；兩邊要一起改，未來應抽成共用常數。
CLOUDFLARE_PAUSE_NOTE = 'Cloudflare 要求真人驗證，自動監看已暫停。'
CLOUDFLARE_RELOAD_CHECKS = 30   # x 2 s: the site's own check sometimes needs well over 20 s.
CLOUDFLARE_WATCH_SECONDS = 5    # After the notice, keep reading (never clicking) until it clears or the person acts.
