# Search engines (automatic on every website push)

Every push to `website/the-eleven` that changes `website/` runs `.github/workflows/search-engines.yml`:

1. waits for Cloudflare Pages to serve the changed pages;
2. sends them to IndexNow (Bing, Yandex, Seznam, Naver; key file `website/b54d36471fd93d35438cffbcbe7ec47e.txt`);
3. resubmits `sitemap.xml` to Google Search Console (`sc-domain:elevenjacksonville.com`) and lists each changed page's Google index status in the run summary. Pages not indexed yet are listed there to request by hand (Google has no API for "Request indexing").

Before committing a page change, run `python3 scripts/search/sitemap_lastmod.py` so `lastmod` is today for changed pages (it also flags pages missing from the sitemap).

**Google sign-in:** three repository secrets, the same values used on the Crane Island repo: `GSC_CLIENT_ID`, `GSC_CLIENT_SECRET`, `GSC_REFRESH_TOKEN` (John's Google account, OAuth). Without them the Google step is skipped and IndexNow still runs.

**Another site:** copy `scripts/search/` and the workflow, edit `site.json` (base URL, site folder, URL style, Search Console property), put an IndexNow key file (32 hex characters + `.txt`, containing the key) in the site folder, change the branch and paths in the workflow, and add the three secrets.
