"""Standalone passive API discovery. No navigation, fetch, queue or payment calls."""
import argparse
import asyncio
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlparse

from playwright.async_api import async_playwright


ORIGIN = 'https://on-line.1kuji.com'
LIST_PATH = '/Form/Product/SelectBox.aspx'
ENDPOINT = re.compile(r'''["']((?:https://on-line\.1kuji\.com)?/(?:[^"'\s?]*\.aspx/[A-Za-z][A-Za-z0-9_]*|_webapi/[A-Za-z0-9_/-]+|api/[A-Za-z0-9_/-]+))(?:\?[^"']*)?["']''')


def script_candidates(source, script_url):
    """Return literal endpoint paths, never arguments, user IDs or script contents."""
    if urlparse(script_url).netloc != 'on-line.1kuji.com':
        return []
    digest = hashlib.sha256(source.encode('utf-8')).hexdigest()
    candidates = []
    for match in ENDPOINT.finditer(source):
        path = urlparse(match[1]).path
        candidates.append({'path':path, 'sourcePath':urlparse(script_url).path,
            'sourceSha256':digest, 'line':source.count('\n', 0, match.start())+1,
            'mayMutate':bool(re.search(r'insert|delete|remove|cancel|purchase|payment|add', path, re.I)),
            'verifiedAsBoxList':False})
    return candidates


async def inspect(account, seconds):
    if account not in ('A', 'B', 'C') or not 1 <= seconds <= 30:
        raise ValueError('Account must be A/B/C; observation must be 1-30 seconds')
    async with async_playwright() as playwright:
        browser = await playwright.chromium.connect_over_cdp(
            'http://127.0.0.1:'+str(19231+'ABC'.index(account)), timeout=5000)
        pages = [page for context in browser.contexts for page in context.pages
            if urlparse(page.url).scheme == 'https' and urlparse(page.url).netloc == 'on-line.1kuji.com']
        if len(pages) != 1:
            raise ValueError('Expected one site tab for this account; no page was changed')
        page, scripts, requests = pages[0], {}, []
        original_url = page.url
        session = await page.context.new_cdp_session(page)
        def parsed(event):
            if urlparse(event.get('url', '')).netloc == 'on-line.1kuji.com':
                scripts[event['scriptId']] = event['url']
        def response(event):
            data = event['response']
            url = urlparse(data['url'])
            if url.netloc == 'on-line.1kuji.com' and (
                    '.aspx/' in url.path or '/_webapi/' in url.path or url.path == LIST_PATH):
                requests.append({'path':url.path, 'status':data['status'],
                    'mimeType':data.get('mimeType'), 'resourceType':event.get('type')})
        session.on('Debugger.scriptParsed', parsed)
        session.on('Network.responseReceived', response)
        candidates, unavailable = [], 0
        try:
            await session.send('Network.enable')
            await session.send('Debugger.enable')
            await asyncio.sleep(seconds)
            for ident, url in list(scripts.items()):
                try:
                    result = await session.send('Debugger.getScriptSource', {'scriptId':ident})
                    candidates.extend(script_candidates(result['scriptSource'], url))
                except Exception:
                    unavailable += 1
            unique = {json.dumps(item, sort_keys=True):item for item in candidates}
            path = urlparse(page.url).path
            return {'account':account, 'pagePath':path, 'pageUnchanged':page.url == original_url,
                'listPageObserved':path == LIST_PATH, 'loadedSameOriginScripts':len(scripts),
                'unavailableScripts':unavailable, 'staticCandidates':list(unique.values()),
                'observedResponses':requests,
                'conclusion':'Candidates only; no endpoint was called or verified as a box-list API',
                'limitations':['Only scripts already loaded in this tab and same-origin literal URLs',
                    'Computed URLs and other origins are not covered',
                    'Network observations start at attachment; no earlier traffic or response bodies',
                    'A detail page cannot establish absence of a list-page API']}
        finally:
            try:
                await session.send('Debugger.disable')
                await session.send('Network.disable')
            finally:
                await session.detach()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--account', choices=('A','B','C'), default='A')
    parser.add_argument('--seconds', type=int, default=10)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if args.output and args.output.exists():
        parser.error('Output exists; choose a new path')
    try:
        result = asyncio.run(inspect(args.account, args.seconds))
    except Exception as error:
        # Do not print CDP transport URLs, exception call logs or page contents.
        print(json.dumps({'ok':False, 'errorType':type(error).__name__,
            'message':'Inspection failed; existing browser and queue were left unchanged'}))
        raise SystemExit(1)
    output = json.dumps(result, ensure_ascii=True, indent=2)
    if args.output:
        with args.output.open('x', encoding='utf-8') as stream:
            stream.write(output+'\n')
    print(output)


if __name__ == '__main__':
    main()
