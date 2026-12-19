#!/usr/bin/env python3
"""After a deploy, tell search engines what changed on the site named in site.json.

Runs in GitHub Actions on every push that touches the site folder (see .github/workflows/search-engines.yml):
  1. Works out the public pages changed between BEFORE and AFTER commits.
  2. Waits until each page answers 200 on the live site (Cloudflare Pages deploy).
  3. IndexNow: sends the exact URLs to Bing, Yandex, Seznam, Naver (Bing feeds ChatGPT search and Copilot).
  4. Google: resubmits sitemap.xml through the Search Console API, then inspects each changed URL
     and lists its index status. Google offers no API for the "Request indexing" button on ordinary
     pages, so pages Google hasn't indexed yet are listed in the run summary to request by hand.
Env: BEFORE, AFTER (commit SHAs), GSC_SERVICE_ACCOUNT_JSON (secret, optional), GSC_SITE (default: gsc_site in site.json)
"""
import json, os, subprocess, sys, time, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from site_urls import url_for, BASE, SITE_DIR, CFG

ROOT = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=os.path.dirname(os.path.abspath(__file__)),
                      capture_output=True, text=True, check=True).stdout.strip()
HOST = BASE.split('//', 1)[1]
DOMAIN = HOST[4:] if HOST.startswith('www.') else HOST
SITEMAP_URL = BASE + '/sitemap.xml'
out_lines = []

def log(s=''):
    print(s); out_lines.append(s)

def changed_urls(before, after):
    if not before or set(before) == {'0'}:
        rng = [after + '~1', after]
    else:
        rng = [before, after]
    files = subprocess.run(['git', 'diff', '--name-only', *rng, '--', SITE_DIR], cwd=ROOT,
                           capture_output=True, text=True, check=True).stdout.split()
    urls = [u for u in (url_for(f) for f in files) if u]
    return sorted(set(urls)), files

UA = f'Mozilla/5.0 (compatible; SiteDeployCheck/1.0; +{BASE}/)'

def http(url, data=None, headers=None, method=None, timeout=30):
    h = {'User-Agent': UA}; h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()

def wait_live(urls, minutes=4):
    pending = {u: None for u in urls}; end = time.time() + minutes * 60
    while pending and time.time() < end:
        for u in list(pending):
            st, _ = http(u + ('&' if '?' in u else '?') + 'deploycheck=' + str(int(time.time())))
            if st == 200: pending.pop(u)
            else: pending[u] = st
        if pending: time.sleep(20)
    return {u: st for u, st in pending.items()}

def indexnow(urls):
    key_files = [f for f in os.listdir(os.path.join(ROOT, SITE_DIR)) if len(f) == 36 and f.endswith('.txt')]
    if not key_files:
        log(f'IndexNow: no key file in {SITE_DIR}/, skipped'); return
    key = key_files[0][:-4]
    body = json.dumps({'host': HOST, 'key': key, 'keyLocation': f'{BASE}/{key}.txt', 'urlList': urls}).encode()
    st, resp = http('https://api.indexnow.org/indexnow', body, {'Content-Type': 'application/json; charset=utf-8'})
    log(f'IndexNow: HTTP {st} for {len(urls)} URL(s) ' + ('(accepted)' if st in (200, 202) else resp.decode(errors="ignore")[:200]))

def google(urls):
    from google.auth.transport.requests import AuthorizedSession
    scope = ['https://www.googleapis.com/auth/webmasters']
    rt = os.environ.get('GSC_REFRESH_TOKEN', '').strip()
    raw = os.environ.get('GSC_SERVICE_ACCOUNT_JSON', '').strip()
    if rt:
        from google.oauth2.credentials import Credentials
        creds = Credentials(None, refresh_token=rt, token_uri='https://oauth2.googleapis.com/token',
                            client_id=os.environ.get('GSC_CLIENT_ID', '').strip(),
                            client_secret=os.environ.get('GSC_CLIENT_SECRET', '').strip(), scopes=scope)
        who = "John's Google account (OAuth)"
    elif raw:
        from google.oauth2 import service_account
        creds = service_account.Credentials.from_service_account_info(json.loads(raw), scopes=scope)
        who = creds.service_account_email
    else:
        log('Google: no sign-in saved yet (GSC_REFRESH_TOKEN), skipped (see README "Search engines")'); return
    s = AuthorizedSession(creds)
    log(f'Google: signed in as {who}')
    sites = s.get('https://www.googleapis.com/webmasters/v3/sites')
    visible = [(x['siteUrl'], x.get('permissionLevel')) for x in sites.json().get('siteEntry', [])] if sites.ok else []
    log(f'Google: Search Console properties this account can use: {visible or "none"}')
    wanted = os.environ.get('GSC_SITE') or CFG.get('gsc_site') or f'sc-domain:{DOMAIN}'
    own = [u for u, p in visible if DOMAIN in u and p in ('siteOwner', 'siteFullUser')]
    site = wanted if any(u == wanted for u, _ in visible) else (own[0] if own else wanted)
    enc = urllib.parse.quote(site, safe='')
    r = s.put(f'https://www.googleapis.com/webmasters/v3/sites/{enc}/sitemaps/{urllib.parse.quote(SITEMAP_URL, safe="")}')
    if r.ok:
        log(f'Google: sitemap resubmitted to {site}')
    else:
        log(f'Google: sitemap NOT resubmitted to {site} (HTTP {r.status_code}): ' + r.json().get('error', {}).get('message', r.text[:200]))
        return
    to_request = []
    log(''); log('| Page | Google status | Last crawl |'); log('|---|---|---|')
    for u in urls:
        r = s.post('https://searchconsole.googleapis.com/v1/urlInspection/index:inspect',
                   json={'inspectionUrl': u, 'siteUrl': site})
        if not r.ok:
            log(f'| {u} | inspect failed HTTP {r.status_code} | |'); continue
        res = r.json().get('inspectionResult', {}).get('indexStatusResult', {})
        cov = res.get('coverageState', '?'); crawl = res.get('lastCrawlTime', '')[:10]
        log(f'| {u} | {cov} | {crawl} |')
        if res.get('verdict') != 'PASS':
            to_request.append(u)
    if to_request:
        log(''); log('**Not indexed yet. Paste into Search Console > URL inspection > Request indexing:**')
        for u in to_request: log(f'- {u}')

import urllib.parse

def main():
    before, after = os.environ.get('BEFORE', ''), os.environ.get('AFTER', 'HEAD')
    urls, files = changed_urls(before, after)
    sitemap_changed = f'{SITE_DIR}/sitemap.xml' in files
    log(f'## Search engine update for {after[:7]}')
    if not urls and not sitemap_changed:
        log('No public pages changed.'); return finish()
    if not urls: urls = []
    log('Changed pages:'); [log(f'- {u}') for u in urls]
    slow = wait_live(urls or [SITEMAP_URL])
    if slow: log(f'Warning: not answering 200 after waiting (status codes): {slow}')
    if urls: indexnow(urls)
    google(urls)
    finish()

def finish():
    p = os.environ.get('GITHUB_STEP_SUMMARY')
    if p:
        open(p, 'a').write('\n'.join(out_lines) + '\n')

if __name__ == '__main__':
    main()
