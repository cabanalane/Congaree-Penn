#!/usr/bin/env python3
"""Set <lastmod> to today in the site's sitemap.xml for every page changed since a git ref.

Run before committing a website change:
    python3 scripts/search/sitemap_lastmod.py    # pages changed vs HEAD (staged + unstaged)
    python3 scripts/search/sitemap_lastmod.py --since origin/website/the-eleven
Prints the pages it bumped and any changed page that is missing from the sitemap.
"""
import argparse, datetime, os, re, subprocess, sys
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(__file__))
from site_urls import url_for, SITE_DIR, CFG

ROOT = subprocess.run(['git', 'rev-parse', '--show-toplevel'], cwd=os.path.dirname(os.path.abspath(__file__)),
                      capture_output=True, text=True, check=True).stdout.strip()
SITEMAP = os.path.join(ROOT, SITE_DIR, 'sitemap.xml')

def changed_files(since):
    out = subprocess.run(['git', 'diff', '--name-only', since, '--', SITE_DIR], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.split()
    new = subprocess.run(['git', 'ls-files', '--others', '--exclude-standard', SITE_DIR], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.split()
    return sorted(set(out + new))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--since', default='HEAD')
    a = ap.parse_args()
    today = datetime.datetime.now(ZoneInfo(CFG.get('timezone', 'America/New_York'))).date().isoformat()
    xml = open(SITEMAP).read()
    bumped, missing = [], []
    for f in changed_files(a.since):
        u = url_for(f)
        if not u:
            continue
        pat = re.compile(r'(<loc>' + re.escape(u) + r'</loc>\s*<lastmod>)[0-9-]+(</lastmod>)')
        if pat.search(xml):
            xml = pat.sub(r'\g<1>' + today + r'\g<2>', xml)
            bumped.append(u)
        else:
            missing.append(u)
    open(SITEMAP, 'w').write(xml)
    for u in bumped: print('lastmod', today, u)
    for u in missing: print('NOT IN SITEMAP (add it):', u)

if __name__ == '__main__':
    main()
