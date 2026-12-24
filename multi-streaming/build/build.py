"""Writes ../index.html, one file with everything in it, from page.html and sites.json.
Run: python3 -I multi-streaming/build/build.py
sites.json is HALO's site list of 22 Dec 2026: n name, d address, g network, k parent/sister/label/own, v visits in Oct 2026,
c what we saw when we opened it on 24 Dec: same = shows the same rooms as the main site, sends = sends people on to it,
runs = its own page names or loads from the main site, listed = none of these."""
import json
from base64 import b64encode
from collections import Counter
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
CB = HERE.parent.parent / 'chaturbate'
data = lambda p, kind: f'data:{kind};base64,' + b64encode(p.read_bytes()).decode()
SAYS = {'run': 'Running', 'tried': 'Tried on air, off now', 'made': 'Made, never on air', 'part': 'Partly made, never on air', 'none': 'Not started', 'not': 'Not for this show'}
ring = lambda s: f'<svg class="r {s}" aria-hidden="true"><use href="#{s}"/></svg>'
LOGOS = {p.stem: data(p, 'image/png') for p in (HERE / 'logos').glob('*.png')}


def logo(key, name=''):
    if key in LOGOS:
        return f'<img class="logo" src="{LOGOS[key]}" width="96" height="96" alt="">'
    return f'<span class="logo no" aria-hidden="true">{escape(name[:1])}</span>'


def visits(v):
    if v is None:
        return 'Not measured'
    return f'{v / 1e6:.0f}M' if v >= 1e8 else f'{v / 1e6:.1f}M' if v >= 999_500 else f'{v / 1e3:.0f}K' if v >= 1000 else str(v)


sites = json.loads((HERE / 'sites.json').read_text())
cam = [s for s in sites if s['g'] != 'fans']
total = sum(s['v'] or 0 for s in cam)
NET = {'stripchat': 'Stripchat', 'chaturbate': 'Chaturbate', 'livejasmin': 'LiveJasmin', 'bongacams': 'BongaCams', 'streamate': 'Streamate', 'cam4': 'CAM4', 'camsoda': 'CamSoda',
       'flirt4free': 'Flirt4Free', 'xcams': 'XCams', 'dxlive': 'DXLive', 'xlovecam': 'XLoveCam', 'cams': 'Cams.com'}
by = {g: [s for s in sites if s['g'] == g] for g in [*NET, 'own', 'apps', 'fans']}
part = {g: 100 * sum(s['v'] or 0 for s in by[g]) / total for g in NET}
part['myfreecams'] = 100 * next(s['v'] for s in sites if s['n'] == 'MyFreeCams') / total
pct = lambda p: f'{p:.0f}%' if p >= 3 else f'{p:.1f}%'

# HALO's state on a site, by the name in the list. Anything not named here is not started.
STATE = {'Chaturbate': 'run', **dict.fromkeys(['CamSoda', 'Stripchat', 'xHamsterLive', 'SuperChatLive', 'Cam4', 'LiveJasmin'], 'tried'),
         **dict.fromkeys(['BongaCams', 'MyFreeCams', 'Flirt4Free', 'XLoveCam', 'Amateur.tv'], 'made'),
         **dict.fromkeys(['Streamate', 'ManyVids (MV Live)', 'Fansly Live', 'LoyalFans'], 'part')}
assert set(STATE) <= {s['n'] for s in sites}, set(STATE) - {s['n'] for s in sites}
CLOSED = {'Cherry.tv': 'Closed on 1 November 2025', 'Webcamsex.se': 'Closed'}

# the few that matter: key, name, with, people watching on 23 Dec, state, headline, why
PLAN = [
    ('chaturbate', 'Chaturbate', 'Most people watching', 534863, 'run', 'Running', 'Alone, until it is right. HALO sends her picture, reads chat and tips, and sets her goal, menu and blocked places.'),
    ('camsoda', 'CamSoda', 'With five white labels', 98670, 'tried', 'Next. Tried on air, off now', 'Small in visits, but the easiest to add: nothing for her to press there. On air in 7 of 8 test shows, in 26 to 115 seconds.'),
    ('stripchat', 'Stripchat', 'With xHamsterLive and SuperChatLive', 268499, 'tried', 'Third. Tried on air, off now', 'The biggest by visits. On air in 7 of 8 test shows. It doesn’t take HALO’s picture directly yet, only through a browser, so we ask Stripchat for that first.'),
    ('bongacams', 'BongaCams', 'With five smaller sister sites', 74791, 'made', 'Fourth. Made, never on air', 'She has to press Start there herself, and its rules let nobody else use her login.'),
]
LATER = [
    ('livejasmin', 'LiveJasmin', 'With LivePrivates', None, 'not', 'Not with this show', 'We don’t do that one with the same camera, because <a href="https://livejasminwiki.com/visitor-handling-and-chat-behavior/">a guide for its models</a> says she must stay covered in free chat. The guide isn’t official. It would be a shift of its own, later. On air in 2 of 8 test shows.'),
    ('streamate', 'Streamate', 'With Jerkmate', None, 'not', 'Not with this show', 'Same reason. <a href="https://streamatehelp.com/wp-content/uploads/2022/05/code-of-conduct-May-2022.pdf">Its rules of May 2022</a> ban nudity below the waist in free chat.'),
    ('cam4', 'CAM4', 'Our list has 21 white labels', 8916, 'tried', 'Later. Tried on air, off now', 'It fits the show, but it is slow: 81 to 257 seconds to come on, in 6 of 10 test shows. Its count of people watching may be cut short.'),
    ('myfreecams', 'MyFreeCams', 'No sister sites known', None, 'made', 'Later. Made, never on air', 'It fits the show, but brings about 1 visit in 100. After four sites, each extra one adds little.'),
]


def net(row):
    key, name, extra, watch, state, head, why = row
    seen = f'<dd>{watch:,}<i style="--s:{100 * watch / 534863:.1f}"></i></dd>' if watch else '<dd>Not published</dd>'
    return (f'<li><div class="who">{logo(key, name)}<h3>{name}</h3><p>{extra}</p></div>'
            f'<dl class="meas"><div><dt>Share of visits</dt><dd>{pct(part[key])}<i style="--s:{100 * part[key] / part["stripchat"]:.1f}"></i></dd></div><div><dt>Watching at once</dt>{seen}</div></dl>'
            f'<div class="say"><b>{ring(state)}{head}</b><p>{why}</p></div></li>\n')


# what comes free, for the four in the picture
DOORS = [
    ('chaturbate', '{same} addresses show the same rooms. {sends} more send people on to Chaturbate, and {runs} show some of its rooms.'),
    ('stripchat', 'Both were on air with Stripchat in our own test shows. pornhdmate.com sends people on to it. {runs} more run on Stripchat.'),
    ('camsoda', '{same} addresses show the same rooms. camsoda1.com sends people on to CamSoda.'),
    ('bongacams', '{runs} sister sites use BongaCams’ own page and picture store. We have not compared their rooms.'),
]
FRONT_LOGO = {'xHamsterLive': 'xhamsterlive', 'SuperChatLive': 'superchatlive'}
KIND = {'sister': 'sister site', 'label': 'white label', 'parent': 'main site', 'own': ''}
checked = lambda g: Counter(s['c'] for s in by[g] if 'c' in s)


def door(g, more):
    show = [s for s in by[g] if s.get('c') == ('runs' if g == 'bongacams' else 'same')]
    pill = lambda s: (f'<li class="logo-in"><img class="logo" src="{LOGOS[FRONT_LOGO[s["n"]]]}" width="96" height="96" alt="">' if s['n'] in FRONT_LOGO else '<li><svg aria-hidden="true"><use href="#door"/></svg>') + f'<span>{escape(s["n"])} <small>{visits(s["v"])}</small></span></li>'
    rest = f'<li class="plus">and {len(show) - 6} more</li>' if len(show) > 6 else ''
    return f'<li><div class="who">{logo(g, NET[g])}<h3>{NET[g]}</h3><p>{visits(by[g][0]["v"])} visits itself</p></div><div><ul>{"".join(map(pill, show[:6]))}{rest}</ul><p class="more">{more.format(**checked(g))}</p></div></li>\n'


# every site
def row(s):
    state, g = STATE.get(s['n']), NET.get(s['g'])
    if s['n'] in CLOSED: line = CLOSED[s['n']]
    elif 'c' in s: line = {'same': f'Shows the same rooms as {g}', 'sends': f'Sends people on to {g}', 'runs': f'Runs on {g}, same rooms not proven', 'listed': f'Listed under {g}, not confirmed'}[s['c']] + (f'. {SAYS[state]}' if state else '')
    else: line = SAYS[state or 'none']
    size = f'<a href="https://www.similarweb.com/website/{s["d"]}/">{visits(s["v"])}</a>' if s['v'] is not None and s['d'] else f'<em>{visits(s["v"])}</em>'
    tags = ' '.join(t for t, on in (('halo', state), ('free', s.get('c') == 'same')) if on)
    addr = f'{escape(s["d"])}. ' if s['d'] and s['d'].lower() != s['n'].lower() else ''
    q = ' '.join((s['n'], s['d'], g or '', KIND[s['k']])).lower()
    return f'<li data-q="{escape(q)}" data-t="{tags}"><b>{escape(s["n"])}</b>{size}<p>{addr}{line}</p></li>'


def group(g):
    L = by[g]
    if g in NET:
        name, state = NET[g], STATE.get(L[0]['n'], 'none')
        about = f'{len(L)} sites, {pct(part[g]) if part[g] >= .95 else "under 1%"} of visits. {SAYS[state]}'
    else:
        name, about = {'own': ('On their own', f'{len(L)} sites with no network that we know of'),
                       'apps': ('Paid video chat apps', f'{len(L)} apps. Not started on any'),
                       'fans': ('Fan sites that can go live', f'{len(L)} sites, not counted as cam sites')}[g]
    return f'<details><summary>{logo(g, name)}<b>{name}</b><span class="about">{about}</span><svg class="open" viewBox="0 0 24 24" aria-hidden="true"><use href="#down"/></svg></summary><ul class="sites">{"".join(map(row, L))}</ul></details>\n'


STEPS = [
    ('Her phone sends one picture', 'She presses Go Live in a phone or laptop browser. A second site costs her phone nothing.', 'run', 'Works, in real Chaturbate shows'),
    ('HALO copies it to each room', 'With several sites on, the strictest one sets the picture for all of them. Planned: a smaller copy, only for the sites that need one.', 'tried', 'Tried with up to six rooms, 2 December'),
    ('HALO looks from outside', 'It opens her room the way a fan does, to see that she is really on.', 'tried', 'Used in the December test shows'),
    ('Chat and tips come back', 'All in one feed, on one screen. On 1 December a fan’s “Hey” reached her app from Stripchat.', 'run', 'Works on Chaturbate. Made for the other three'),
    ('A private show clears her other rooms', 'HALO creators don’t do private shows. If one starts anyway, her other rooms go off air, so nobody sees it for free.', 'made', 'Made. Not watched yet in two real rooms'),
    ('End means off, everywhere', 'She presses End once. CamSoda was dark in 5 to 20 seconds. CAM4 took more than two minutes.', 'tried', 'Tried on 1 and 2 December'),
]
NEXTS = [
    ('Three good Chaturbate shows in a row', 'This is the work now. On air within 30 seconds, sharp and steady, and off within a minute of End. On 22 December: none of the three yet.'),
    ('One card for each site, one state for each login', 'HALO will check every login each day, so a dead one is found at noon and not when she presses Go Live. Waits for the three shows.'),
    ('Two pretend sites, one broken on purpose', 'The healthy one must not lose a single picture. That shows that one site can’t hurt another. Waits for the cards.'),
    ('Chaturbate and CamSoda together', 'In our own rooms, with a real camera. Three shows of 15 minutes, and strangers see both.'),
    ('Stripchat and its two sister sites', 'Waits for Stripchat to take HALO’s picture directly, or for three good shows through the browser. We ask Stripchat in writing.'),
    ('BongaCams', 'Waits for its account to pass review, and for an answer on who may sign in.'),
    ('CAM4, then LiveJasmin as its own shift', 'Waits until BongaCams is steady for real creators. We decide on viewers seen, not on the length of the list.'),
]
rest = 100 - sum(part[g] for g in ('stripchat', 'chaturbate', 'livejasmin', 'bongacams'))
SHARE = [('Stripchat', part['stripchat']), ('Chaturbate', part['chaturbate']), ('LiveJasmin', part['livejasmin']), ('All others', rest + part['bongacams'])]
measured = sum(s['v'] is not None for s in cam)
print(f"cam sites {len(cam)}, measured {measured}, networks {len(NET)}, in networks {sum(len(by[g]) for g in NET)}, "
      f"sisters {sum(s['k'] == 'sister' for s in cam)}, white labels {sum(s['k'] == 'label' for s in cam)}, checked {dict(Counter(s['c'] for s in cam if 'c' in s))}, visits {total:,}")
fills = {
    'FIGTREE': data(CB / 'fonts/figtree.woff2', 'font/woff2'), 'MONTSERRAT': data(CB / 'fonts/montserrat.woff2', 'font/woff2'),
    'PHONE': (f'<picture><source media="(prefers-color-scheme: light)" srcset="{data(CB / "img/live-a-phone-light.webp", "image/webp")}">'
              f'<img class="shot" src="{data(CB / "img/live-a-phone-dark.webp", "image/webp")}" width="390" height="844" alt="Her phone during a show, with her picture, chat and tips on one screen"></picture>'),
    **{f'L:{g}': logo(g) for g in ('chaturbate', 'camsoda', 'stripchat', 'bongacams')},
    'TOP2': f'{part["stripchat"] + part["chaturbate"]:.0f}', 'FOUR': f'{sum(part[r[0]] for r in PLAN):.0f}',
    'SHARELABEL': ', '.join(f'{n} {p:.0f}%' for n, p in SHARE),
    'SHARE': ''.join(f'<div style="--w:{p:.1f}"><b>{p:.0f}%</b>{n}</div>' for n, p in SHARE),
    'NETS': ''.join(map(net, PLAN + LATER)), 'NOFIG': str(len(cam) - measured),
    'DOORS': ''.join(door(*d) for d in DOORS),
    'NCAM': str(len(cam)), 'NFREE': str(sum(checked(g)['same'] for g, _ in DOORS)), 'NSAME': str(sum(s.get('c') == 'same' for s in cam)), 'NFRONT': str(sum('c' in s for s in cam)), 'NGROUPED': str(sum(len(by[g]) for g in NET)), 'NNET': str(len(NET)),
    'GROUPS': ''.join(map(group, [*sorted(NET, key=lambda g: -part[g]), 'own', 'apps', 'fans'])),
    'STEPS': ''.join(f'<li><h3>{a}</h3><p>{b}</p><p class="st">{ring(s)}{c}</p></li>' for a, b, s, c in STEPS),
    'NEXTS': ''.join(f'<li{" class=first" if not i else ""}><b>{a}</b><p>{b}</p></li>' for i, (a, b) in enumerate(NEXTS)),
}
page = (HERE / 'page.html').read_text()
for k, v in fills.items():
    assert f'/*{k}*/' in page, k
    page = page.replace(f'/*{k}*/', v)
assert '/*L:' not in page
(HERE.parent / 'index.html').write_text(page)
print(f'{len(page) / 1024:.0f} KB')
