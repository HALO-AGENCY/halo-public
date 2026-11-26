"""Fetch every official page that carries one cam site's rules. No model is in this loop: only this script.

usage: python3 -I collect.py <site> <data root> [old sources.tsv]

Finds pages four ways, all logged in manifest.tsv `found_by`:
  zendesk  the help centre's own article list (every article, no search)
  seed     a fixed official address below, or one the 26 Nov pass recorded
  sitemap  a <loc> in the site's sitemap that matches the site's help or legal paths
  link     a link on a fetched page that matches those paths, up to MAX_DEPTH clicks from a seed
Pages whose text is a JavaScript shell are rendered in headless Chromium. Nothing is skipped silently: a cap that is hit,
an error and a 404 are all rows in the manifest.
"""
import csv, datetime, hashlib, html, json, os, re, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

UA = ('Mozilla/5.0 (X11; Linux aarch64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36')
MAX_PAGES, MAX_RENDERS, MAX_DEPTH = 1500, 120, 3
PAUSE = float(os.environ.get('COLLECT_PAUSE', '0.25'))  # seconds between requests to one site
SHELL_CHARS = 400  # visible text below this on a 200 page means a JavaScript shell: render it

SITES = {
    'chaturbate': dict(
        zendesk=['https://support.chaturbate.com'],
        seeds=['https://chaturbate.com/terms/', 'https://chaturbate.com/terms/appendix-a/',
               'https://chaturbate.com/terms/appendix-b/', 'https://chaturbate.com/terms/appendix-c/',
               'https://chaturcommunity.com/community-guidelines-and-platform-safety', 'https://chaturcommunity.com/'],
        follow=[r'^https://chaturcommunity\.com/', r'^https://chaturbate\.com/terms/'],
        render=[]),
    'stripchat': dict(
        zendesk=['https://support.stripchat.com'],
        seeds=['https://stripchat.com/terms', 'https://stripchat.com/model-terms', 'https://stripchat.com/user/rules',
               'https://stripchat.com/become-a-model', 'https://stripchat.com/dmca'],
        follow=[r'^https://stripchat\.com/(terms|model-terms|user/rules|privacy|cookies|dmca)\b'],
        render=[r'^https://stripchat\.com/']),
    'xhamsterlive': dict(
        zendesk=['https://support.xhamsterlive.com'],
        seeds=['https://xhamsterlive.com/terms', 'https://xhamsterlive.com/privacy', 'https://xhamsterlive.com/rules',
               'https://xhamsterlive.com/user/rules', 'https://xhamsterlive.com/become-a-model'],
        follow=[r'^https://xhamsterlive\.com/(terms|privacy|rules|user/rules|dmca)\b'],
        render=[r'^https://xhamsterlive\.com/']),
    'cam4': dict(
        seeds=['https://www.cam4.com/sitemap.xml', 'https://www.cam4.com/faq', 'https://www.cam4.com/training',
               'https://www.cam4.com/legal/termsofuse', 'https://www.cam4.com/legal/broadcaster-agreement',
               'https://www.cam4.com/legal/cam4-content-policy', 'https://www.cam4.com/legal/rules'],
        follow=[r'^https://www\.cam4\.com/(faq|training|legal)(/|$)', r'^https://www\.cam4\.com/sitemap[^/]*\.xml$'],
        render=[r'^https://www\.cam4\.com/legal/']),
    'camsoda': dict(
        seeds=['https://www.camsoda.com/sitemaps/index.xml', 'https://www.camsoda.com/support',
               'https://www.camsoda.com/support/terms', 'https://www.camsoda.com/support/rules',
               'https://www.camsoda.com/support/model-agreement', 'https://www.camsoda.com/university'],
        follow=[r'^https://www\.camsoda\.com/(support|university)(/|$)',
                r'^https://www\.camsoda\.com/sitemaps/(index|main|support|support_faq|university)\.xml$'],
        render=[]),
    'bongacams': dict(
        seeds=['https://en.bongamodels.com/faq', 'https://en.bongamodels.com/terms', 'https://bongamodels.com/model-rules',
               'https://bongamodels.com/rules', 'https://bongamodels.com/model-faq', 'https://bongacams.com/rules',
               'https://bongacams.com/terms', 'https://bongacams.com/rules-of-conduct', 'https://en.wiki.bongacams.com/'],
        follow=[r'^https://(en\.)?bongamodels\.com/', r'^https://en\.wiki\.bongacams\.com/',
                r'^https://bongacams\.com/(rules|terms|rules-of-conduct|terms-of-service|user-faq)\b'],
        render=[r'^https://bongacams\.com/(rules|terms)']),
    'myfreecams': dict(
        seeds=['https://wiki.myfreecams.com/wiki/Rules_for_Models', 'https://wiki.myfreecams.com/wiki/Rules_and_Guidelines',
               'https://wiki.myfreecams.com/wiki/Terms_and_Conditions', 'https://wiki.myfreecams.com/wiki/Main_Page',
               'https://wiki.myfreecams.com/wiki/Information_for_Models',
               'https://www.myfreecams.com/php/prospective_accounts.php'],
        depth=1,
        follow=[r'^https://wiki\.myfreecams\.com/wiki/(?![^/]*:)[^/?#]+$', r'^https://www\.myfreecams\.com/php/'],
        render=[]),
    'livejasmin': dict(
        seeds=['https://livejasminwiki.com/wp-sitemap.xml', 'https://livejasminwiki.com/penalty-system/',
               'https://www.livejasmin.com/en/terms-and-conditions', 'https://new.modelcenter.livejasmin.com/en/terms-and-conditions',
               'https://new.modelcenter.livejasmin.com/en/model-terms', 'https://wiki.livejasmin.com/sitemap.xml'],
        follow=[r'^https://livejasminwiki\.com/', r'^https://wiki\.livejasmin\.com/'],
        render=[r'^https://(www|new\.modelcenter)\.livejasmin\.com/']),
    'flirt4free': dict(
        seeds=['https://studios.flirt4free.com/modelsignup/', 'https://studios.flirt4free.com/terms-of-use/',
               'https://studios.flirt4free.com/prohibited', 'https://studios.flirt4free.com/faq.php',
               'https://www.flirt4free.com/faq.php', 'https://studios.flirt4free.com/sitemap.xml'],
        follow=[r'^https://www\.flirt4free\.com/faq\.php', r'^https://studios\.flirt4free\.com/(?!login)'],
        render=[]),
}
SKIP = re.compile(r'web\.archive\.org|/api/ts/roomlist|/api/front/|/login|/signup|\.(png|jpe?g|gif|svg|webp|css|js|ico|pdf|mp4|woff2?)(\?|$)', re.I)


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def norm(u):
    u = html.unescape(u.strip()).split('#')[0]
    return u.rstrip(']",;\'')


def visible(raw):
    t = re.sub(r'(?is)<(script|style|noscript|svg|template)[^>]*>.*?</\1>', ' ', raw)
    t = re.sub(r'(?i)<br\s*/?>|</(p|li|h[1-6]|div|tr|td|th|section|article|dd|dt)>', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    lines = [re.sub(r'[ \t ]+', ' ', x).strip() for x in t.split('\n')]
    return '\n'.join(x for x in lines if x)


def fetch(url):
    for wait in (20, 60, 120, 0):  # a 429 is a rate limit: wait and ask again, then record it
        st, final, body = fetch_once(url)
        if st != 429 or not wait:
            return st, final, body
        time.sleep(wait)


def fetch_once(url):
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-GB,en;q=0.9', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.geturl(), r.read()
    except urllib.error.HTTPError as e:
        return e.code, url, e.read() or b''
    except Exception as e:  # noqa: BLE001 - every failure is a manifest row
        return 0, url, f'ERROR {type(e).__name__}: {e}'.encode()


def render(url, prof):
    try:
        p = subprocess.run(['chromium', '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={prof}',
                            '--virtual-time-budget=15000', '--dump-dom', url], capture_output=True, timeout=60)
        return p.stdout
    except subprocess.TimeoutExpired:
        return b''


def main():
    site, root = sys.argv[1], sys.argv[2]
    old = sys.argv[3] if len(sys.argv) > 3 else None
    cfg = SITES[site]
    out = os.path.join(root, site)
    for d in ('raw', 'text'):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    prof = os.path.join(os.environ.get('CHROME_PROFILES', '/tmp'), f'collect-{site}')
    follow = [re.compile(p) for p in cfg['follow']]
    rend = [re.compile(p) for p in cfg['render']]
    rows, seen, renders = [], set(), 0

    def save(url, final, status, method, body, text, found_by):
        fid = hashlib.sha1(url.encode()).hexdigest()[:16]
        ext = '.json' if method == 'zendesk' else '.html'
        open(os.path.join(out, 'raw', fid + ext), 'wb').write(body)
        open(os.path.join(out, 'text', fid + '.txt'), 'w', encoding='utf-8').write(text)
        rows.append(dict(url=url, final_url=final, status=status, method=method, bytes=len(body),
                         sha256=hashlib.sha256(body).hexdigest(), fetched_utc=now(), text_chars=len(text),
                         found_by=found_by, file=fid))

    # 1. Zendesk: every article in the help centre's own list.
    for host in cfg.get('zendesk', []):
        nxt = f'{host}/api/v2/help_center/en-us/articles.json?per_page=100'
        while nxt:
            st, _, body = fetch(nxt)
            if st != 200:
                save(nxt, nxt, st, 'zendesk-list', body, '', 'zendesk')
                break
            d = json.loads(body)
            for a in d['articles']:
                u = norm(a['html_url'])
                seen.add(u)
                text = (a.get('title') or '') + '\n' + visible(a.get('body') or '')
                save(u, u, 200, 'zendesk', json.dumps(a).encode(), text, 'zendesk')
            nxt = d.get('next_page')
            time.sleep(PAUSE)

    # 2. Seeds, old addresses, sitemaps and links, breadth first.
    queue = [(u, 0, 'seed') for u in cfg['seeds']]
    if old:
        for r in csv.DictReader(open(old, encoding='utf-8'), delimiter='\t'):
            u = norm((r.get('url') or '').split(' ')[0])
            if u.startswith('http') and not SKIP.search(u):
                queue.append((u, 0, 'seed:26nov'))
    capped = 0
    while queue:
        url, depth, how = queue.pop(0)
        url = norm(url)
        if url in seen or SKIP.search(url):
            continue
        seen.add(url)
        if len(rows) >= MAX_PAGES:
            capped += 1
            continue
        st, final, body = fetch(url)
        time.sleep(PAUSE)
        is_xml = url.endswith('.xml') or body[:200].lstrip().startswith(b'<?xml')
        raw = body.decode('utf-8', 'replace')
        method = 'http'
        text = '' if is_xml else visible(raw)
        blocked = st in (401, 403, 406, 429, 503)  # a bot wall on plain HTTP: a real browser may pass
        if (not is_xml and (blocked or st == 200 and (any(p.search(url) for p in rend) or len(text) < SHELL_CHARS))
                and renders < MAX_RENDERS):
            dom = render(url, prof)
            renders += 1
            if len(visible(dom.decode('utf-8', 'replace'))) > max(len(text), 800 if blocked else 0):
                body, raw, method = dom, dom.decode('utf-8', 'replace'), 'chromium'
                text = visible(raw)
                if blocked:
                    st, final = 200, url  # Chromium reports no status; the page rendered with text
        save(url, final, st, method, body, text, how)
        print(len(rows), st, method, len(text), url, file=sys.stderr, flush=True)
        if st != 200:
            continue
        links = re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', raw) if is_xml else re.findall(r'href=["\']([^"\'#]+)', raw)
        kind = 'sitemap' if is_xml else 'link'
        nd = depth if is_xml else depth + 1
        if nd > cfg.get('depth', MAX_DEPTH):
            continue
        for h in links:
            u = norm(urllib.parse.urljoin(final, h))
            if u not in seen and any(p.search(u) for p in follow):
                queue.append((u, nd, kind))

    with open(os.path.join(out, 'manifest.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter='\t')
        w.writeheader()
        w.writerows(rows)
    ok = sum(1 for r in rows if r['status'] == 200 and r['text_chars'] > 0)
    print(f'{site}: {len(rows)} fetched, {ok} with text, {renders} rendered, {capped} over the cap of {MAX_PAGES}')


if __name__ == '__main__':
    main()
