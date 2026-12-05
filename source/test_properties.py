"""Property and exhaustive tests (T-028). No extra dependency: a fixed-seed random generator
and full enumeration where the state space is small. Each test names the invariant it checks
and, where one exists, the earlier bug it guards against. See INVARIANTS.md."""
import asyncio
import itertools
from pathlib import Path
import random
import tempfile
import unittest
from unittest.mock import Mock

import manager
from manager import Manager
import kuji_site
from kuji_site import (ACTIVE, DETAIL_PATH, LABELS, LIST_PATH, ORDER_PATH, ORIGIN, entry_url, list_url,
                       parse_boxes, select_box, validate_config)
import notifications
import native_ui
import ui_client
from windows_focus import should_minimize

RUNS = 400
HEX = '0123456789ABCDEFabcdef'


def rng(name):
    return random.Random(f'T-028:{name}')


def box_html(boxes, header=True):
    items = []
    for b in boxes:
        waiting = '' if b['waiting'] is None else f'<span class="selectbox__text--product-waiting">{b["waiting"]}人</span>'
        items.append(f'<div class="selectbox__box-list-item"><a class="selectbox__link BOX-{b["seq"]} {b["raw_id"]}" href="#">箱</a>'
                     f'<span class="selectbox__text--product-amount">残 {b["amount"]} 枚</span>{waiting}</div>')
    title = '<h1>くじ箱選択</h1>' if header else ''
    return f'<html><body>{title}<div class="selectbox__box-list">{"".join(items)}</div></body></html>'


def random_boxes(r, n=None):
    n = r.randint(0, 12) if n is None else n
    seqs = r.sample(range(1, 99999), n)
    out = []
    for seq in seqs:
        raw = ''.join(r.choice(HEX) for _ in range(16))
        out.append({'seq':seq, 'raw_id':raw, 'id':raw.upper(), 'amount':r.randint(0, 120),
                    'waiting':r.choice([None, r.randint(0, 500)])})
    return out


class ParseBoxesProperties(unittest.TestCase):
    def test_round_trip(self):
        """INV-S1: every rendered box is read back with the same seq, upper-case id, amount and waiting."""
        r = rng('parse')
        for _ in range(RUNS):
            boxes = random_boxes(r, r.randint(1, 12))
            got = parse_boxes(box_html(boxes))
            self.assertEqual(got, [{k:b[k] for k in ('seq', 'id', 'amount', 'waiting')} for b in boxes])

    def test_empty_list_vs_unreadable_page(self):
        """INV-S2: an empty box list is [] (not an error); a login page or unknown page always raises."""
        self.assertEqual(parse_boxes(box_html([])), [])
        with self.assertRaises(ValueError):
            parse_boxes('<html><body><h1>くじ箱選択</h1><div class="selectbox__box-list"></div>'
                        '<input type="password"></body></html>')
        with self.assertRaises(ValueError):
            parse_boxes(box_html([], header=False))
        with self.assertRaises(ValueError):
            parse_boxes('<html><body>Just a moment...</body></html>')


class SelectBoxProperties(unittest.TestCase):
    @staticmethod
    def spec(boxes, baseline, count):
        eligible = [b for b in boxes if b['seq'] > baseline and b['amount'] == count]
        if not eligible:
            return None
        wait = lambda b: float('inf') if b['waiting'] is None else b['waiting']
        least = min(wait(b) for b in eligible)
        return max((b for b in eligible if wait(b) == least), key=lambda b: b['seq'])

    def test_matches_specification(self):
        """INV-S3: only a newer box (seq > baseline) with exactly the set ticket count; fewest waiting,
        unknown waiting last, ties go to the newest box. Never an older or partly drawn box."""
        r = rng('select')
        for _ in range(RUNS * 3):
            boxes = random_boxes(r)
            for b in boxes:
                b['amount'] = r.choice([70, 70, 80, b['amount']])
            baseline = r.choice([0, r.randint(0, 99999)] + [b['seq'] for b in boxes][:2])
            count = r.choice([70, 80, r.randint(1, 120)])
            got = select_box(boxes, baseline, count)
            self.assertEqual(got, self.spec(boxes, baseline, count))
            if got is not None:
                self.assertGreater(got['seq'], baseline)
                self.assertEqual(got['amount'], count)


def random_url(r):
    scheme = r.choice(['https', 'https', 'http', 'javascript', 'file', ''])
    host = r.choice(['on-line.1kuji.com', 'on-line.1kuji.com', 'on-line.1kuji.com.evil.test', 'evil.test',
                     'x@on-line.1kuji.com', 'ON-LINE.1KUJI.COM', 'on-line.1kuji.com:443', ''])
    path = r.choice(['', '/', LIST_PATH, DETAIL_PATH, ORDER_PATH, '/Form/Product/ProductDetail.aspx',
                     '/Form/Product/ProductList.aspx', LIST_PATH + '/..', '/x'])
    pid = r.choice(['sample', 'A_1', 'bad pid', 'x' * 81, '', '%3Cscript%3E', 'pid&pid=other'])
    pno = r.choice(['1', '2', '9999', '0', '10000', '-1', 'abc', ''])
    query = '&'.join(r.sample([f'pid={pid}', f'pno={pno}', 'shop=0', 'utm=x'], r.randint(0, 4)))
    frag = r.choice(['', '#top'])
    sep = '://' if scheme else ''
    return f'{scheme}{sep}{host}{path}' + (f'?{query}' if query else '') + frag


class UrlProperties(unittest.TestCase):
    def test_entry_url_never_leaves_the_site(self):
        """INV-S4: entry_url either raises ValueError or returns an https URL on on-line.1kuji.com
        (no look-alike host, no userinfo, no other scheme), without a fragment."""
        r = rng('entry')
        accepted = 0
        for _ in range(RUNS * 5):
            value = random_url(r)
            try:
                url, pid = entry_url(value)
            except ValueError:
                continue
            accepted += 1
            self.assertTrue(url.startswith(ORIGIN), (value, url))
            self.assertNotIn('#', url)
            self.assertTrue(pid is None or kuji_site.re.fullmatch(r'[A-Za-z0-9_]{1,80}', pid), (value, pid))
        self.assertGreater(accepted, 0)

    def test_list_url_is_canonical_and_idempotent(self):
        """INV-S5: list_url keeps only pid and pno, and normalising twice changes nothing."""
        r = rng('list')
        for _ in range(RUNS * 5):
            value = random_url(r)
            try:
                url, pid = list_url(value)
            except ValueError:
                continue
            self.assertEqual(list_url(url), (url, pid))
            query = kuji_site.parse_qs(kuji_site.urlparse(url).query)
            self.assertEqual(set(query), {'pid', 'pno'})
            self.assertTrue(1 <= int(query['pno'][0]) <= 9999)


class ConfigProperties(unittest.TestCase):
    def test_validate_config_bounds(self):
        """INV-S6: an accepted config always has 1-1000 tickets, 2.2 <= min <= max <= 300 seconds and
        automatic resume after sold-out on (T-025: only the person pauses monitoring). Anything else
        is rejected with ValueError/TypeError, the two errors the local API turns into a message."""
        r = rng('config')
        values = [None, '', 'abc', 'nan', 'inf', '-1', 0, 1, 2.2, 2.19, 4.5, 70, 300, 300.1, 1000, 1001, '70', True]
        for _ in range(RUNS * 3):
            data = {'url': r.choice([ORIGIN, ORIGIN + LIST_PATH + '?pid=sample', 'https://evil.test/'])}
            for key in ('count', 'minSeconds', 'maxSeconds', 'entryRefresh', 'autoResumeSoldOut'):
                if r.random() < 0.8:
                    data[key] = r.choice(values)
            try:
                cfg = validate_config(data)
            except (ValueError, TypeError):
                continue
            self.assertTrue(1 <= cfg['count'] <= 1000)
            self.assertTrue(2.2 <= cfg['minSeconds'] <= cfg['maxSeconds'] <= 300)
            self.assertIs(cfg['autoResumeSoldOut'], True)
            self.assertTrue(cfg['url'].startswith(ORIGIN))


class ConstantInvariants(unittest.TestCase):
    def test_cloudflare_notes(self):
        """INV-C1: the pause note must equal notifications.CLOUDFLARE_NOTICE (the notifier matches on it),
        and the one automatic reload must use a different note so it sends no message."""
        self.assertEqual(kuji_site.CLOUDFLARE_PAUSE_NOTE, notifications.CLOUDFLARE_NOTICE)
        self.assertNotEqual(kuji_site.CLOUDFLARE_RELOAD_NOTE, notifications.CLOUDFLARE_NOTICE)

    def test_versions_agree(self):
        """INV-C2: service, client and window versions are bumped together (T-027 split them over three files)."""
        self.assertEqual(manager.VERSION, ui_client.VERSION)
        self.assertEqual(manager.VERSION, native_ui.UI_VERSION)

    def test_every_phase_has_a_label(self):
        """INV-C3: every active phase shown in the window and Discord has a Chinese label."""
        self.assertTrue(ACTIVE <= set(LABELS), ACTIVE - set(LABELS))
        self.assertTrue(set(native_ui.LIVE_PHASES) <= ACTIVE)


PHASES = sorted(set(LABELS) | ACTIVE)
PAGES = {'none':None, 'closed':'closed', 'detail':ORIGIN + DETAIL_PATH + '?pid=sample&lbdid=X',
         'list':ORIGIN + LIST_PATH + '?pid=sample&pno=1', 'order':ORIGIN + ORDER_PATH,
         'other':'https://evil.test' + DETAIL_PATH}


class AccountStateSpace(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.a = Manager(Path(self.folder.name)).accounts['A']

    async def asyncTearDown(self):
        await self.a.cancel_requeue()
        self.folder.cleanup()

    def put_page(self, kind):
        if PAGES[kind] is None:
            self.a.page = None
        elif PAGES[kind] == 'closed':
            self.a.page = Mock(is_closed=Mock(return_value=True), url=PAGES['detail'])
        else:
            self.a.page = Mock(is_closed=Mock(return_value=False), url=PAGES[kind])

    async def test_reload_allowed_exhaustive(self):
        """INV-A1 (1.5.59): F5 only on an open box-detail page; never on the turn, order or another site,
        never mid-operation (opening/submitting/leaving/ready) unless a Cloudflare watch is running."""
        done, running = asyncio.Future(), asyncio.get_running_loop().create_future()
        done.set_result(None)
        counter = []
        for phase, page, paused, task in itertools.product(PHASES, PAGES, (False, True), (None, 'done', 'running')):
            self.a.phase, self.a.cloudflare_paused = phase, paused
            self.a.cloudflare_task = {None:None, 'done':done, 'running':running}[task]
            self.put_page(page)
            allowed = self.a.reload_allowed()
            if allowed:
                self.assertEqual(page, 'detail', (phase, page, paused, task))
                if paused:
                    self.assertEqual(task, 'running')
                else:
                    self.assertIn(phase, {'idle', 'waiting'})
                if phase in {'ready', 'opening', 'submitting', 'leaving'}:
                    counter.append((phase, task))
        running.cancel()
        # The only states where a mid-operation phase still allows F5: a Cloudflare watch is running.
        # Whether such a state is reachable is checked by the scenario test below.
        self.assertTrue(all(task == 'running' for _, task in counter))
        self.assertIn(('ready', 'running'), counter)

    async def test_counterexample_reload_on_turn_after_cloudflare_pause(self):
        """INV-A1b — COUNTEREXAMPLE FOUND (T-028): queued -> Cloudflare pause (phase 'uncertain', watch
        running) -> the site's WebSocket still says YourTurn -> phase 'ready' while still paused ->
        reload_allowed() is True on the turn page, so Discord shows 重整 and the service accepts F5
        there. This test pins the CURRENT (wrong) behaviour; after a fix, change the last check to
        assertFalse."""
        self.a.phase, self.a.target = 'waiting', {'id':'X'}
        self.a.config = {'pid':'sample'}
        self.a.manager.login_only = False
        self.put_page('detail')
        recover = asyncio.Event()

        async def hold(*_):
            await recover.wait()
        self.a.recover_after_cloudflare = hold
        with self.assertRaises(kuji_site.CloudflarePaused):
            self.a.check_cloudflare('Verify you are human by completing the action below. Cloudflare')
        self.assertTrue(self.a.cloudflare_paused)
        self.assertEqual(self.a.phase, 'uncertain')
        self.a.socket_message('{"Action":"YourTurn"}')
        self.assertEqual(self.a.phase, 'ready')
        try:
            self.assertTrue(self.a.reload_allowed())   # counterexample: should be False
        finally:
            recover.set()
            await asyncio.gather(self.a.cloudflare_task, return_exceptions=True)

    async def test_requeue_single_task_and_phase_gate(self):
        """INV-A2 (v1.5.40): leaving a box is accepted only when idle/waiting/ready/uncertain on an
        open page, and a second request while one runs never starts a second task."""
        async def hang():
            await asyncio.sleep(3600)
        self.a.run_requeue = hang
        for phase, page in itertools.product(PHASES, PAGES):
            await self.a.cancel_requeue()
            self.a.requeue_task = None
            self.a.phase = phase
            self.put_page(page)
            ok = phase in {'idle', 'waiting', 'ready', 'uncertain'} and page not in {'none', 'closed'}
            if not ok:
                with self.assertRaises(ValueError):
                    self.a.begin_requeue()
                self.assertIsNone(self.a.requeue_task)
                continue
            self.a.begin_requeue()
            first = self.a.requeue_task
            self.a.phase = 'leaving'
            self.a.begin_requeue()      # second press while the first still runs
            self.assertIs(self.a.requeue_task, first)

    async def test_start_is_single_flight(self):
        """INV-A3 (1.5.56: account A once ran six monitors): concurrent starts run _start exactly once."""
        gate = asyncio.Event()
        calls = []

        async def slow_start(data):
            calls.append(data)
            await gate.wait()
        self.a._start = slow_start
        for n in (2, 3, 6):
            calls.clear()
            gate.clear()
            jobs = [asyncio.create_task(self.a.start({'n':i})) for i in range(n)]
            await asyncio.sleep(0)
            gate.set()
            results = await asyncio.gather(*jobs, return_exceptions=True)
            self.assertEqual(len(calls), 1)
            self.assertEqual(sum(isinstance(x, ValueError) for x in results), n - 1)
            self.assertFalse(self.a.starting)


class WindowToggle(unittest.TestCase):
    def test_should_minimize_truth_table(self):
        """INV-W1 (1.5.59): like the taskbar, minimize only when Chrome was the active window and is not
        already minimized; every other case brings it forward."""
        for was_in_front, iconic in itertools.product((False, True), (False, True)):
            api = Mock(IsIconic=Mock(return_value=iconic))
            self.assertEqual(should_minimize({'hwnd':1}, was_in_front, api), was_in_front and not iconic)


if __name__ == '__main__':
    unittest.main()
