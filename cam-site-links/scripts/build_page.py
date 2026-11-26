"""Build the public page from explain/<site>.json, page/scraped.json and the forum counts.

usage: python3 -I build_page.py <research root> <out html>
Every rule quote and forum quote on the page comes from explain/*.json, which check_explain.py checks word for word.
"""
import collections, csv, html, json, os, sys

R, OUT = sys.argv[1], sys.argv[2]
csv.field_size_limit(10 ** 8)
GH = 'https://github.com/HALO-AGENCY/halo-public/blob/main/cam-site-links'
ORDER = ['chaturbate', 'bongacams', 'camsoda', 'stripchat', 'myfreecams', 'cam4', 'livejasmin', 'flirt4free']
SCRAPED = {'stripchat': ['stripchat', 'xhamsterlive']}
NICE = {'chaturbate': 'Chaturbate', 'bongacams': 'BongaCams', 'camsoda': 'CamSoda', 'stripchat': 'Stripchat',
        'xhamsterlive': 'xHamsterLive', 'myfreecams': 'MyFreeCams', 'cam4': 'Cam4', 'livejasmin': 'LiveJasmin',
        'flirt4free': 'Flirt4Free'}
CELLS = [('onlyfans', 'OnlyFans link'), ('social', 'Instagram, X and other socials'), ('linkPage', 'Link page (Linktree etc.)'),
         ('ownSite', 'Her own website'), ('elsewhere', 'Streaming on other sites')]
CLS = {'yes': 'yes', 'limits': 'lim', 'no': 'no', 'silent': 'sil'}
WORD = {'yes': 'Allowed', 'limits': 'Allowed, with a catch', 'no': 'Not allowed', 'silent': 'The rules don\'t say'}
KIND = {'staff': 'Site staff', 'first-hand': 'First-hand', 'advice': 'Tip', 'hearsay': 'Second-hand'}
CHANGED = {('bongacams', 'social'), ('bongacams', 'ownSite'), ('bongacams', 'elsewhere'), ('camsoda', 'onlyfans'),
           ('myfreecams', 'onlyfans'), ('myfreecams', 'social'), ('myfreecams', 'ownSite'), ('cam4', 'elsewhere'),
           ('livejasmin', 'linkPage'), ('flirt4free', 'elsewhere')}
STATUS = {'401': 'behind a login', '403': 'refused', '404': 'page gone', '422': 'refused', '0': 'no answer'}
GRID = json.load(open(os.path.join(R, 'page', 'grid.json'), encoding='utf-8'))  # the short cell labels, written by hand


def e(s):
    return html.escape(str(s or ''), quote=True)


def host(u):
    return u.split('://', 1)[-1].rstrip('/')


def n(x):
    return f'{x:,}'


E = {s: json.load(open(os.path.join(R, 'explain', s + '.json'), encoding='utf-8')) for s in ORDER}
S = json.load(open(os.path.join(R, 'page', 'scraped.json'), encoding='utf-8'))
threads = list(csv.DictReader(open(os.path.join(R, 'forums/acf/threads.tsv'), encoding='utf-8'), delimiter='\t'))
posts = list(csv.DictReader(open(os.path.join(R, 'forums/acf/posts.tsv'), encoding='utf-8'), delimiter='\t'))
web = list(csv.DictReader(open(os.path.join(R, 'forums/web/pages.tsv'), encoding='utf-8'), delimiter='\t'))
web_ok = [w for w in web if w['status'] == '200' and int(w['chars'] or 0) > 800]
picked = sum(t['picked'] == '1' for t in threads)
dates = sorted(p['post_date'] for p in posts if p['post_date'])
per_site = collections.Counter()
for p in posts:
    for s in set(p['sites'].split(',') + [p['board']]) & set(NICE):
        per_site['stripchat' if s == 'xhamsterlive' else s] += 1
tot = {k: sum(S[s][k] for s in S) for k in ('tried', 'read', 'browser', 'sentences', 'decisions')}
used = sum(len(E[s].get('practice', [])) for s in ORDER)
nq = sum(len(c.get('rules', [])) for s in ORDER for c in E[s]['cells'].values()) + sum(bool(E[s].get('penalty', {}).get('quote')) for s in ORDER)


def quote(q, url, label=None):
    return (f'<blockquote>{e(q)}</blockquote><div class="src"><a href="{e(url)}">{e(label or host(url))}</a></div>')


def chip(answer, text):
    return f'<span class="c {CLS[answer]}">{e(text)}</span>'


def grid():
    rows = []
    for s in ORDER:
        names = [s, 'xhamsterlive'] if s == 'stripchat' else [s]
        for nm in names:
            tds = [f'<td class="site"><a href="#{s}">{NICE[nm]}</a></td>']
            for k, _ in CELLS:
                a = E[s]['cells'][k]['answer']
                mark = '<span class="chg" title="Changed on 26 Nov after the recheck">●</span>' if (s, k) in CHANGED else ''
                tds.append(f'<td><a class="cell" href="#{s}-{k}">{chip(a, GRID[s][k])}</a>{mark}</td>')
            rows.append('<tr>' + ''.join(tds) + '</tr>')
    head = '<tr><th>Site</th>' + ''.join(f'<th>{e(t)}</th>' for _, t in CELLS) + '</tr>'
    return f'<div class="scroll grid"><table>{head}{"".join(rows)}</table></div>'


def practice(items):
    if not items:
        return '<p class="muted">We found no forum post about this site\'s link rules.</p>'
    out = []
    for p in sorted(items, key=lambda p: p.get('date') or '', reverse=True):
        old = (p.get('date') or '9999') < '2024'
        tags = [f'<span class="tag">{e(KIND.get(p.get("kind"), p.get("kind")))}</span>',
                f'<span class="tag plain">{e(p.get("date") or "undated")}</span>']
        if old:
            tags.append('<span class="tag old">before 2024</span>')
        where = 'AmberCutie\'s Forum' if p.get('source') == 'acf' else host(p['url']).split('/')[0]
        out.append(f'<li><div class="tags">{"".join(tags)}</div><p>{e(p["point"])}</p>'
                   f'<blockquote>{e(p["quote"])}</blockquote><div class="src"><a href="{e(p["url"])}">{e(where)}</a></div></li>')
    return '<ul class="voices">' + ''.join(out) + '</ul>'


def scraped(s):
    parts = []
    for nm in SCRAPED.get(s, [s]):
        v = S[nm]
        found = ', '.join(f'{k} {n(c)}' for k, c in v['found'].items())
        fail = ', '.join(f'{n(c)} {STATUS.get(k, k)} ({k})' for k, c in v['failed'].items()) or 'none'
        t0, t1 = v['window'][0][11:16], v['window'][1][11:16]
        dec = ''.join(f'<li><a href="{e(d["url"])}">{e(d["title"] or host(d["url"]))}</a> '
                      f'<span class="muted">{e(host(d["url"]))} · cited {d["n"]}×</span></li>' for d in v['deciding'])
        parts.append(
            f'<h4>{NICE[nm]}</h4><ul class="facts">'
            f'<li>Tried <b>{n(v["tried"])}</b> addresses on 26 Nov, {t0} to {t1} UTC, and saved <b>{n(v["read"])}</b> pages with text.'
            f' {n(v["browser"])} needed a real browser to show their text.</li>'
            f'<li>How the addresses were found: {e(found)}.</li>'
            f'<li>Didn\'t open: {e(fail)}.</li>'
            f'<li>A script kept <b>{n(v["sentences"])}</b> sentences about links, socials, promotion, payment or penalties. Opus read them all and made {n(v["decisions"])} decisions.</li>'
            f'<li>Every address with its result: <a href="{GH}/data/pages-{nm}.tsv">pages-{nm}.tsv</a>. Every decision: '
            f'<a href="{GH}/data/decisions-{nm}.tsv">decisions-{nm}.tsv</a>.</li></ul>'
            f'<p class="muted">The pages the answers rest on, most cited first:</p><ol class="deciding">{dec}</ol>')
    parts.append(f'<p class="muted">On AmberCutie\'s Forum, {n(per_site[s])} of the posts we kept mention {E[s]["name"]} or sit on its board.</p>')
    return ''.join(parts)


def site(s):
    x = E[s]
    cells = []
    for k, title in CELLS:
        c = x['cells'][k]
        rules = ''.join(quote(r['quote'], r['url']) for r in c.get('rules', []))
        cells.append(f'<div class="cellx" id="{s}-{k}"><h4>{e(title)} {chip(c["answer"], WORD[c["answer"]])}</h4>'
                     f'<p>{e(c["means"])}</p>{rules}</div>')
    r = x.get('route') or {}
    steps = ''.join(f'<li>{e(st)}</li>' for st in r.get('steps', []))
    route = (f'<div class="route"><div class="label">The route that stays inside the rules</div><ol class="hops">{steps}</ol>'
             + (f'<p>{e(r["why"])}</p>' if r.get('why') else '')
             + (f'<p class="risk"><b>Watch out:</b> {e(r["risk"])}</p>' if r.get('risk') else '') + '</div>') if steps else ''
    pen = x.get('penalty') or {}
    never = ''.join(f'<li>{e(v)}</li>' for v in x.get('never', []))
    rules_broken = (f'<ul class="plain">{never}</ul>' if never else '') + (
        f'<p>{e(pen["text"])}</p>' + (quote(pen['quote'], pen['url']) if pen.get('quote') else '') if pen.get('text') else '')
    doubts = ''.join(f'<li>{e(v)}</li>' for v in x.get('contradictions', []) + x.get('unknowns', []))
    blocks = [('What each answer means', ''.join(cells), False),
              (f'What models say on the forums ({len(x.get("practice", []))})', practice(x.get('practice', [])), False),
              ('If she breaks the rules', rules_broken, False),
              ('Where the rules disagree, and what we couldn\'t read', f'<ul class="plain">{doubts}</ul>' if doubts else '', False),
              ('What we read to answer this', scraped(s), False)]
    det = ''.join(f'<details{" open" if op else ""}><summary>{e(t)}</summary><div class="body">{b}</div></details>'
                  for t, b, op in blocks if b)
    return (f'<section class="site" id="{s}"><h2>{e(x["name"])}</h2><p class="verdict">{e(x["verdict"])}</p>{route}{det}</section>')


def block(name):
    return open(os.path.join(R, 'page', name), encoding='utf-8').read()


nav = ' · '.join(f'<a href="#{s}">{e(E[s]["name"])}</a>' for s in ORDER)
fmeta = dict(threads=n(len(threads)), picked=n(picked), posts=n(len(posts)), used=n(used), web=n(len(web_ok)),
             first=dates[0][:4] if dates else '', last=dates[-1][:7] if dates else '', **{k: n(v) for k, v in tot.items()}, nq=n(nq))
page = block('template.html')
for k, v in dict(GRID_TABLE=grid(), TACTICS=block('tactics.html'), SITES=''.join(site(s) for s in ORDER), NAV=nav, **{f'F_{k}': v for k, v in fmeta.items()}).items():
    page = page.replace('{{' + k + '}}', v)
assert '{{' not in page, page[page.index('{{'):][:60]
open(OUT, 'w', encoding='utf-8').write(page)
print(f'wrote {OUT}: {len(page):,} bytes, {used} forum points, {nq} rule quotes')
