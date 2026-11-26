"""Collect what cam models say about links, OnlyFans and bans: AmberCutie's Forum threads plus a fixed list of articles.

usage: python3 -I forums.py <out dir>      (REUSE_LIST=1 re-picks from an existing acf/threads.tsv instead of listing again)
No model is in this loop. Writes, under <out dir>:
  acf/threads.tsv   every thread title seen in the listed boards (board, url, title, last_post, replies, picked)
  acf/posts.tsv     every post of each picked thread: pid, board, thread_url, thread_title, post_date, post_url, sites, text
  web/pages.tsv     the fixed articles: url, status, method, chars, file;  web/text/<file>.txt
  manifest.tsv      every address tried, with status and time
Poster names are never saved. A thread is picked when its title names links, OnlyFans, promotion, bans or rules, and
only its posts that mention links, socials, promotion or bans are kept. Lists: the newest pages plus the most-replied.
"""
import csv, datetime, hashlib, html, os, re, subprocess, sys, time, urllib.error, urllib.request

OUT = sys.argv[1]
UA = 'Mozilla/5.0 (X11; Linux aarch64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
BASE = 'https://www.ambercutie.com'
BOARDS = {'chaturbate': '/forums/forums/chaturbate.73/', 'myfreecams': '/forums/forums/myfreecams.74/',
          'stripchat': '/forums/forums/stripchat.77/', 'bongacams': '/forums/forums/bongacams.78/',
          'general': '/forums/forums/general-cam-creator-chat.15/', 'ask-a-model': '/forums/forums/ask-a-model.28/'}
NEW_PAGES, TOP_PAGES, MAX_THREAD_PAGES, PAUSE = 40, 20, 6, 1.0  # newest 40 list pages + 20 most-replied; a thread's first page and last 5
# "OF" (OnlyFans) and the site initials only count in capitals, or "of" would match nearly every title and post
CORE = re.compile(r"only ?fans|(?-i:\bOF\b)|fansly|loyalfans|manyvids|\blinks?\b|linktree|allmylinks|beacons|\bbio\b|social|instagram|\binsta\b"
                  r"|twitter|tiktok|promot|advertis|\bbann?(ed|ing)?\b|suspen|warning|violat|\btos\b|terms|off.?site|other sites?"
                  r"|multi.?stream|cross.?promo|exclusive", re.I)
PICK = re.compile(r"only ?fans|(?-i:\bOF\b)|fansly|loyalfans|manyvids|\blinks?\b|linktree|beacons|social|insta|twitter|tiktok|promot"
                  r"|advertis|other sites?|off.?site|multi.?stream|cross.?promo|exclusive|\btos\b|\brules?\b|\bbio\b|terms|polic", re.I)
STAFF = {BASE + '/forums/threads/' + t + '/' for t in (  # threads where the sites' own representatives post news
    'chaturbate-updates.55019', 'question-for-a-cb-industry-representative.31940',
    'stripchat-latest-news-new-features-important-updates.44147', 'bongacams-com-update-and-still-looking-for-new-models.13763')}
SITES = {'chaturbate': r'chaturbate|(?-i:\bCB\b)', 'stripchat': r'strip ?chat|(?-i:\bSC\b)', 'xhamsterlive': r'xhamster',
         'camsoda': r'cam ?soda', 'bongacams': r'bonga', 'myfreecams': r'myfreecams|(?-i:\bMFC\b)', 'cam4': r'\bcam ?4\b',
         'livejasmin': r'live ?jasmin|(?-i:\bLJ\b)', 'flirt4free': r'flirt ?4 ?free|(?-i:\bF4F\b)'}
WEB = [  # articles and third-party guides found by search on 26 Nov; read as context, never as a site's rule
    'https://www.cam4support.com/cam4-content-policy/',
    'https://www.cam4support.com/category/getting-started/',
    'https://www.tandfonline.com/doi/full/10.1080/1369118X.2025.2604666',
    'https://www.vice.com/en/article/linktree-banned-removed-inappropriate-use-sex-work/',
    'https://camstargirl.com/bongacams-rules/',
    'https://proficamstar.com/myfreecams-webcam-overview/',
    'https://thefunroom.wordpress.com/rules-for-models/',
    'https://adultcreatorguide.com/where-cam-models-actually-gather-in-2026-a-complete-map-of-forums-servers-communities',
    'https://linklay.io/link-in-bio-for-cam-models',
    'https://infloww.com/blog/onlyfans-model-instagram',
]
os.makedirs(os.path.join(OUT, 'acf'), exist_ok=True)
os.makedirs(os.path.join(OUT, 'web', 'text'), exist_ok=True)
REUSE = os.environ.get('REUSE_LIST') == '1'
MF = os.path.join(OUT, 'manifest.tsv')
new_manifest = not (REUSE and os.path.exists(MF))
man = open(MF, 'w' if new_manifest else 'a', newline='', encoding='utf-8')
MW = csv.writer(man, delimiter='\t')
if new_manifest:
    MW.writerow(['url', 'status', 'method', 'bytes', 'fetched_utc'])


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def fetch(url, tries=3):
    for i in range(tries):
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8',
                                                   'Accept-Language': 'en-GB,en;q=0.9'})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                body = r.read().decode('utf-8', 'replace')
                MW.writerow([url, r.status, 'http', len(body), now()]); man.flush()
                return r.status, body
        except urllib.error.HTTPError as e:
            MW.writerow([url, e.code, 'http', 0, now()]); man.flush()
            if e.code == 429 and i < tries - 1:
                time.sleep(30 * (i + 1)); continue
            return e.code, ''
        except Exception as e:  # network error: log it as status 0
            MW.writerow([url, 0, f'error {type(e).__name__}', 0, now()]); man.flush()
            time.sleep(5)
    return 0, ''


def render(url):
    prof = os.path.join(os.environ.get('CHROME_PROFILES', OUT), 'chrome-forums')
    try:
        out = subprocess.run(['chromium', '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={prof}',
                              '--virtual-time-budget=15000', '--dump-dom', url], capture_output=True, timeout=90, text=True)
        body = out.stdout
    except Exception:
        body = ''
    MW.writerow([url, 200 if len(body) > 2000 else 0, 'chromium', len(body), now()]); man.flush()
    return body


def text_of(fragment):
    fragment = re.sub(r'(?is)<(script|style|noscript)[^>]*>.*?</\1>', ' ', fragment)
    fragment = re.sub(r'(?i)<br\s*/?>|</p>|</li>|</h\d>|</div>', '\n', fragment)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', fragment))
    return '\n'.join(re.sub(r'[ \t ]+', ' ', l).strip() for l in t.splitlines() if l.strip())


def sites_in(t):
    return ','.join(s for s, rx in SITES.items() if re.search(rx, t, re.I))


# 1. Thread titles in each board
LIST = os.path.join(OUT, 'acf', 'threads.tsv')
threads = []
if REUSE and os.path.exists(LIST):  # pick again from the titles already listed, without fetching the lists again
    threads = [dict(r, picked=bool(PICK.search(r['title']) or r['url'] in STAFF))
               for r in csv.DictReader(open(LIST, encoding='utf-8'), delimiter='\t')]
for board, path in ({} if threads else BOARDS).items():
    for order, pages in (('', NEW_PAGES), ('?order=reply_count&direction=desc', TOP_PAGES)):
     for page in range(1, pages + 1):
        url = BASE + path + (f'page-{page}' if page > 1 else '') + order
        st, body = fetch(url)
        if st != 200:
            print(f'{board}: list page {page} gave {st}, stopping this board', file=sys.stderr)
            break
        items = re.findall(r'(?s)<div class="structItem structItem--thread.*?(?=<div class="structItem structItem--thread|<div class="block-footer|$)', body)
        if not items:
            break
        for it in items:
            m = re.search(r'<a href="(/forums/threads/[^"]+?)"[^>]*data-tp-primary="on"[^>]*>(.*?)</a>', it, re.S)
            if not m:
                continue
            times = re.findall(r'datetime="([^"]+)"', it)
            rep = re.search(r'<dt>Replies</dt>\s*<dd>([^<]+)</dd>', it)
            title = html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
            threads.append(dict(board=board, url=BASE + m.group(1), title=title, last_post=(times[-1] if times else '')[:10],
                                replies=(rep.group(1).strip() if rep else ''), picked=bool(PICK.search(title) or BASE + m.group(1) in STAFF)))
        print(f'{board}{order[:18]}: page {page}, {len(threads)} titles so far', file=sys.stderr)
        if not re.search(f'page-{page + 1}["?&]', body):
            break
        time.sleep(PAUSE)
seen = set()
threads = [t for t in threads if not (t['url'] in seen or seen.add(t['url']))]
with open(os.path.join(OUT, 'acf', 'threads.tsv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['board', 'url', 'title', 'last_post', 'replies', 'picked'])
    for t in threads:
        w.writerow([t['board'], t['url'], t['title'], t['last_post'], t['replies'], int(t['picked'])])

# 2. Every post of each picked thread (poster names are not kept)
pf = open(os.path.join(OUT, 'acf', 'posts.tsv'), 'w', newline='', encoding='utf-8')
PW = csv.writer(pf, delimiter='\t')
PW.writerow(['pid', 'board', 'thread_url', 'thread_title', 'post_date', 'post_url', 'sites', 'role', 'text'])
n = 0
picked = [t for t in threads if t['picked']]
for i, t in enumerate(picked, 1):
    want = [1]
    while want:
        page = want.pop(0)
        url = t['url'] + (f'page-{page}' if page > 1 else '')
        st, body = fetch(url)
        if st != 200:
            break
        if page == 1:  # the first page, then the last MAX_THREAD_PAGES-1, so a long thread includes its newest posts
            slug = re.escape(t['url'][len(BASE):])
            last = max([1] + [int(x) for x in re.findall(slug + r'page-(\d+)', body)])
            want = list(range(max(2, last - MAX_THREAD_PAGES + 2), last + 1))
        starts = [mm.start() for mm in re.finditer(r'<article class="message\s[^"]*message--post', body)]
        for art in (body[s:e] for s, e in zip(starts, starts[1:] + [len(body)])):
            pid = re.search(r'data-content="post-(\d+)"', art)
            when = re.search(r'class="u-dt"[^>]*datetime="([^"]+)"', art)
            bb = re.search(r'(?s)<div class="bbWrapper">(.*?)<div class="js-selectToQuoteEnd">', art)
            if not (pid and bb):
                continue
            inner = re.sub(r'(?is)<blockquote[^>]*bbCodeBlock--quote.*?</blockquote>', ' [quote] ', bb.group(1))
            txt = text_of(inner).replace('\t', ' ').replace('\n', ' / ')
            if len(txt) < 3 or not CORE.search(txt):  # keep only posts about links, socials, promotion or bans
                continue
            # the forum's role badge ("Cam Model", "Industry Representative"), never the name; a rep's title names the company
            ban = re.search(r'userBanner[^"]*"[^>]*>(?:<span[^>]*></span>)?<strong>([^<]+)</strong>', art)
            ttl = re.search(r'class="userTitle[^"]*"[^>]*>([^<]+)<', art)
            role = html.unescape(ban.group(1)).strip() if ban else ''
            if 'Representative' in role and ttl:
                role += f' ({html.unescape(ttl.group(1)).strip()})'
            n += 1
            PW.writerow([f'acf{pid.group(1)}', t['board'], t['url'], t['title'], (when.group(1) if when else '')[:10],
                         f"{BASE}/forums/posts/{pid.group(1)}/", sites_in(t['title'] + ' ' + txt), role, txt[:6000]])
        pf.flush()
        time.sleep(PAUSE)
    print(f'thread {i}/{len(picked)}: {n} posts', file=sys.stderr)
    time.sleep(PAUSE)
pf.close()

# 3. The fixed articles
with open(os.path.join(OUT, 'web', 'pages.tsv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['url', 'status', 'method', 'chars', 'file'])
    for url in WEB:
        st, body = fetch(url)
        method = 'http'
        if st != 200 or len(text_of(body)) < 800:
            body, method = render(url), 'chromium'
            st = 200 if len(text_of(body)) > 800 else st
        t = text_of(body)
        name = hashlib.sha256(url.encode()).hexdigest()[:16]
        open(os.path.join(OUT, 'web', 'text', name + '.txt'), 'w', encoding='utf-8').write(url + '\n' + t)
        w.writerow([url, st, method, len(t), name])
        time.sleep(PAUSE)
print(f'done: {len(threads)} titles, {len(picked)} picked, {n} posts', file=sys.stderr)
