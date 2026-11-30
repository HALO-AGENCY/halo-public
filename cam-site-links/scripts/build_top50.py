"""Add the top-50 sweep to the public page: a ranked table plus one collapsed card per site, each answer with its quote.

usage: python3 -I build_top50.py <data/top50.json> <index.html>
The section sits between the markers <!-- top50:start --> and <!-- top50:end -->, so a rerun replaces it.
Every quote shown comes from data/top50.json; an answer without a quote is shown as "unknown".
"""
import html, json, re, sys

SRC, PAGE = sys.argv[1], sys.argv[2]
rows = json.load(open(SRC, encoding='utf-8'))
CELLS = [('onlyfans', 'OnlyFans link'), ('social', 'Socials'), ('linkPage', 'Link page'), ('ownSite', 'Own website'),
         ('elsewhere', 'Naming other cam sites')]
CLS = {'yes': 'yes', 'limits': 'lim', 'no': 'no', 'silent': 'sil'}
WORD = {'yes': 'Allowed', 'limits': 'With a catch', 'no': 'Not allowed', 'silent': 'Rules don\'t say', 'unknown': 'Unknown'}
BCAST = {'obs-rtmp': 'OBS / RTMP', 'both': 'Browser or OBS', 'browser-only': 'Browser only', 'own-app': 'Own app only', 'unknown': 'Unknown'}


def e(s):
    return html.escape(str(s if s is not None else ''), quote=True)


def slug(r):
    return 't50-' + re.sub(r'[^a-z0-9]', '', (r.get('domain') or r['site']).lower())


def ans(x):
    a = (x or {}).get('answer', 'unknown') if isinstance(x, dict) else 'unknown'
    a = a if a in WORD else 'unknown'
    if a not in ('unknown', 'silent') and not (x.get('quote') and x.get('url')):
        a = 'unknown'  # no quote, no answer
    if a == 'silent' and not x.get('url') and not x.get('label'):  # cells with a label come from the published explain files
        a = 'unknown'  # "the rules don't say" needs the rules page we read
    return a


def chip(a, text=None):
    return f'<span class="c {CLS.get(a, "unk")}">{e(text or WORD[a])}</span>'


def visits(r):
    v = (r.get('traffic') or {}).get('monthly_visits')
    if isinstance(v, (int, float)):
        return f'{v / 1e6:,.1f}M' if v >= 1e6 else f'{v / 1e3:,.0f}k'
    return 'unknown'


def quote(x):
    if not isinstance(x, dict) or not x.get('quote') or not x.get('url'):
        return ''
    host = x['url'].split('://', 1)[-1].split('/')[0]
    return f'<blockquote>{e(x["quote"])}</blockquote><div class="src"><a href="{e(x["url"])}">{e(host)}</a></div>'


def bcast(r):
    b = r.get('broadcast') or {}
    m = b.get('method', 'unknown') if b.get('quote') else 'unknown'
    return BCAST.get(m, m)


def uk(r):
    s = r.get('signup') or {}
    return s.get('uk_accepted', 'unknown') if s.get('uk_quote') or s.get('uk_accepted') == 'unknown' else 'unknown'


def short(pay):
    """The table shows the headline share only; the card shows the whole text."""
    if not pay or str(pay).lower().startswith('unknown'):
        return 'unknown'
    s = re.split(r'[;:(]| per 2| on standard', str(pay))[0].strip().rstrip(',.')
    return s if len(s) <= 34 else s[:32].rsplit(' ', 1)[0] + '…'


def table():
    head = ('<tr><th>#</th><th>Site</th><th>Visits, Oct 2026</th>' + ''.join(f'<th>{t}</th>' for k, t in CELLS[:3])
            + '<th>Streaming elsewhere at once</th><th>OBS / RTMP</th><th>UK models</th><th>Model\'s share</th></tr>')
    out = []
    for r in rows:
        f = r.get('funnel') or {}
        target = f'#{r["anchor"]}' if r.get('anchor') else f'#{slug(r)}'
        pay = (r.get('payout') or {}).get('share') if (r.get('payout') or {}).get('quote') else None
        tds = [f'<td>{e(r.get("rank") or "")}</td>', f'<td class="site"><a href="{target}">{e(r["site"])}</a></td>',
               f'<td>{e(visits(r))}</td>']
        tds += [f'<td>{chip(ans(f.get(k)))}</td>' for k, _ in CELLS[:3]]
        tds += [f'<td>{chip(ans(r.get("multistream")))}</td>', f'<td>{e(bcast(r))}</td>', f'<td>{e(uk(r))}</td>',
                f'<td>{e(short(pay))}</td>']
        out.append('<tr>' + ''.join(tds) + '</tr>')
    return f'<div class="scroll grid"><table>{head}{"".join(out)}</table></div>'


def card(r):
    if r.get('anchor'):
        return ''
    f = r.get('funnel') or {}
    parts = []
    for k, t in CELLS:
        a = ans(f.get(k))
        parts.append(f'<div class="cellx"><h4>{e(t)} {chip(a)}</h4>{quote(f.get(k)) if a != "unknown" else ""}</div>')
    ms = r.get('multistream') or {}
    parts.append(f'<div class="cellx"><h4>Streaming on other sites at the same time {chip(ans(ms))}</h4>{quote(ms) if ans(ms) != "unknown" else ""}</div>')
    b, p, s = r.get('broadcast') or {}, r.get('payout') or {}, r.get('signup') or {}
    parts.append(f'<div class="cellx"><h4>How she broadcasts: {e(bcast(r))}</h4><p>{e(b.get("detail") or "")}</p>{quote(b)}</div>')
    parts.append(f'<div class="cellx"><h4>Model\'s share: {e(p.get("share") if p.get("quote") else "unknown")}</h4>'
                 f'<p>{e(" · ".join(x for x in [p.get("min_payout") and "Minimum payout: " + str(p["min_payout"]), p.get("methods") and "Paid by: " + str(p["methods"])] if x))}</p>{quote(p)}</div>')
    steps = ''.join(f'<li>{e(re.sub(r"^[0-9]+[.)] *", "", st))}</li>' for st in s.get('steps') or [])
    ids = ' · '.join(x for x in [s.get('id_required') and f'ID required: {s["id_required"]}', s.get('id_detail'),
                                 s.get('age_min') and f'Minimum age: {s["age_min"]}', f'UK models: {uk(r)}',
                                 s.get('co_performer') and f'A second person on camera: {s["co_performer"]}'] if x)
    uq = quote({'quote': s.get('uk_quote'), 'url': s.get('uk_url')})
    parts.append(f'<div class="cellx"><h4>Signing up</h4><p>{e(ids)}</p>{uq}{"<ol>" + steps + "</ol>" if steps else ""}{quote(s)}</div>')
    net = f'<p class="muted">Network: {e(r.get("network"))}</p>' if r.get('network') else ''
    note = f'<p class="muted">{e(r.get("note"))}</p>' if r.get('note') else ''
    tr = r.get('traffic') or {}
    src = f'<p class="muted">Traffic: {e(visits(r))} visits in {e(tr.get("metric_month") or "unknown month")}, <a href="{e(tr.get("source_url"))}">Similarweb</a>.</p>' if tr.get('source_url') else ''
    return (f'<details class="t50" id="{slug(r)}"><summary>{e(r.get("rank") or "–")}. {e(r["site"])} '
            f'{chip(ans(f.get("onlyfans")), "OnlyFans: " + WORD[ans(f.get("onlyfans"))])}</summary>'
            f'<div class="body">{net}{"".join(parts)}{src}{note}</div></details>')


researched = sum(1 for r in rows if r.get('researched', True))
section = (
    '<!-- top50:start -->'
    '<section class="site" id="top50"><h2>The wider sweep: the top cam sites by traffic</h2>'
    f'<p class="verdict">{len(rows)} cam sites, ranked by Similarweb\'s estimated visits for October 2026. '
    'For each one we read the site\'s own model pages, checked 30 Nov 2026: may she link OnlyFans, socials and a link page; '
    'may she stream on other sites at the same time; can she send from OBS; are UK models taken; and what the model keeps. '
    '"Unknown" means we could not read the rule, never a guess. Sites already covered above link to their full section.</p>'
    + table() + ''.join(card(r) for r in rows) + '</section><!-- top50:end -->')

page = open(PAGE, encoding='utf-8').read()
page = re.sub(r'<!-- top50:start -->.*?<!-- top50:end -->', '', page, flags=re.S)
if '.c.unk' not in page:
    page = page.replace('</style>', '  .c.unk { color: var(--sil); background: transparent; border: 1px dashed var(--line); }\n'
                        '  details.t50 summary .c { margin-left: .4em; }\n</style>', 1)
page = page.replace('<footer>', section + '\n<footer>', 1)
open(PAGE, 'w', encoding='utf-8').write(page)
print(f'top50 section: {len(rows)} sites, {researched} researched, {len(section):,} bytes')
