"""Writes ../index.html from page.html and features.json. Run: python3 -I chaturbate/build/build.py"""
import json
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
SAYS = {'works': 'Works', 'built': 'Built, being tested', 'next': 'Coming', 'not': 'Not ours to do'}
ring = lambda s: f'<svg class="r {s}" role="img" aria-label="{SAYS[s]}"><title>{SAYS[s]}</title><use href="#{s}"/></svg>'


def shot(name, alt, lazy=True):
    assert all((HERE.parent / f'img/{name}-a-phone-{m}.webp').exists() for m in ('dark', 'light')), name
    return (f'<picture><source media="(prefers-color-scheme: light)" srcset="img/{name}-a-phone-light.webp">'
            f'<img class="shot" src="img/{name}-a-phone-dark.webp" width="390" height="844" alt="{escape(alt)}"{" loading=lazy" if lazy else ""}></picture>')


groups = json.loads((HERE / 'features.json').read_text())
rows = [r for g in groups for r in g['rows']]
assert sorted(r[0] for r in rows) == list(range(1, 61)), 'every number once'
count = {s: sum(r[1] == s for r in rows) for s in SAYS}

SITES = [
    ('Her picture', ('works', 'In real shows'), ('built', 'On air in 7 of 8 test shows'), ('built', 'On air in 7 of 8 test shows'), ('built', 'She presses Start there')),
    ('Chat and tips', ('works', 'In one feed'), ('built', 'Built'), ('built', 'Built'), ('built', 'Built')),
    ('Private show seen', ('built', 'Built'), ('built', 'Built'), ('built', 'Built'), ('built', 'Built')),
    ('Goal, menu and title', ('works', '3 to 6 seconds'), ('next', 'Planned'), ('next', 'Planned'), ('not', 'By hand')),
    ('Blocked places', ('works', 'Sent and read back'), ('not', 'By hand'), ('not', 'By hand'), ('not', 'By hand')),
    ('Checked every night', ('works', 'In a real room'), ('next', 'Coming'), ('next', 'Coming'), ('next', 'Coming')),
]
NAMES = ('Chaturbate', 'CamSoda', 'Stripchat', 'BongaCams')
CLASS = [
    ('Goes live from a phone browser, nothing to install', 'Mostly from a computer', ('works', 'Yes')),
    ('Goal, menu, title and blocked places changed from one app', 'Not mentioned', ('works', 'Yes')),
    ('Looks that the site really kept the change', 'Not mentioned', ('works', 'Yes, every one')),
    ('Tries itself in a real room every night', 'Not mentioned', ('works', 'Yes')),
    ('Takes her other rooms off when a private show starts', 'By hand', ('built', 'Built')),
    ('Starts again by itself, and tells a person when it can’t', 'Not mentioned', ('built', 'In part')),
    ('A long show with no break anybody sees', 'Not published', ('next', 'Next to prove')),
]
cell = lambda c, of: f'<td data-of="{of}"><span class="c">{ring(c[0])}{escape(c[1])}</span></td>'
fills = {
    'FAN': shot('goal', groups[1]['alt'], False) + shot('set-chaturbate', 'Her Chaturbate page in Settings: what is on her room now, with Change beside her goal, her tip menu and her room title', False) + shot('goal-reached', 'Her goal is reached: the ring is full and gold over her live picture', False),
    'HER': shot('live', 'Her one camera, live'),
    'PICK': f'<button value="" aria-pressed="true">All <b>{len(rows)}</b></button>' + ''.join(f'<button value="{s}" aria-pressed="false">{ring(s)}{SAYS[s]} <b>{count[s]}</b></button>' for s in SAYS),
    'GROUPS': ''.join(
        f'<div class="group" id="{g["id"]}">{shot(g["pic"], g["alt"])}<div><header><h3>{escape(g["name"])}</h3><p>{escape(g["line"])}</p></header><ul class="rows">'
        + ''.join(f'<li data-s="{s}">{ring(s)}<b>{escape(name)}</b><small>{n}</small><p>{escape(line)}</p></li>' for n, s, name, line in g['rows'])
        + '</ul></div></div>\n' for g in groups),
    'SITES': ''.join(f'<tr><th scope="row">{r[0]}</th>' + ''.join(cell(c, of) for c, of in zip(r[1:], NAMES)) + '</tr>\n' for r in SITES),
    'CLASS': ''.join(f'<tr><th scope="row">{a}</th><td data-of="Other tools">{b}</td>{cell(c, "HALO")}</tr>\n' for a, b, c in CLASS),
    **{s: ring(s) for s in SAYS},
}
page = (HERE / 'page.html').read_text()
for k, v in fills.items():
    assert f'/*{k}*/' in page, k
    page = page.replace(f'/*{k}*/', v)
(HERE.parent / 'index.html').write_text(page)
print(count)
