"""Shared helpers: read site.json and map files in the site folder to public URLs.

url_style "folders": website/journal/x/index.html -> https://site/journal/x/
url_style "clean":   site/blog/x.html            -> https://site/blog/x
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(HERE, 'site.json')))
BASE = CFG['base'].rstrip('/')
SITE_DIR = CFG['site_dir'].strip('/')
SKIP = set(CFG.get('skip', []))
STYLE = CFG.get('url_style', 'folders')

def url_for(path):
    """Repo path of a file -> its public URL, or None if it is not a public page."""
    prefix = SITE_DIR + '/'
    if not path.startswith(prefix) or not path.endswith('.html'):
        return None
    rel = path[len(prefix):]
    if rel in SKIP:
        return None
    if rel == 'index.html':
        return BASE + '/'
    if rel.endswith('/index.html'):
        return BASE + '/' + rel[:-len('index.html')]
    if STYLE == 'folders':
        return BASE + '/' + rel
    return BASE + '/' + rel[:-len('.html')]
