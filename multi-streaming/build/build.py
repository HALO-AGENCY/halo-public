"""Writes ../index.html, one file with everything in it, from page.html and the lists beside this file.
Run: python3 -I multi-streaming/build/build.py
sites.json: the cam sites and fan sites. n name, d address, g network, k parent/sister/label/own, v visits in Oct 2026, found = the day
we added it, c what we saw when we opened it on 24 Dec: same = shows the same rooms as the main site, sends = sends people on to it,
runs = its own page names or loads from the main site, listed = none of these.
planet.json: the other live platforms. t type, a adult shows (1 allowed, 0 not allowed, null no rule found), h home country.
logos-*.webp: one sheet of logos each, 20 across, in the order of logos-*.json. logos-twins.json: addresses that use the same picture as another."""
import json
from base64 import b64encode
from html import escape
from pathlib import Path

HERE = Path(__file__).parent
CB = HERE.parent.parent / 'chaturbate'
data = lambda p, kind: f'data:{kind};base64,' + b64encode(p.read_bytes()).decode()
read = lambda f: json.loads((HERE / f).read_text())
ring = lambda s: f'<svg class="r {s}" aria-hidden="true"><use href="#{s}"/></svg>'
PNG = sorted(p.stem for p in (HERE / 'logos').glob('*.png'))
SHEET = {'c': read('logos-cams.json'), 'p': read('logos-planet.json')}
TWIN = read('logos-twins.json')
SPOT = {k: {key: i for i, key in enumerate(L)} for k, L in SHEET.items()}
ROWS = {k: -(-len(L) // 20) for k, L in SHEET.items()}
bare = lambda d: d.split('/')[0].removeprefix('www.')


def logo(key, name, sheet='c', cls='logo'):
    if key in PNG:
        return f'<span class="{cls} l-{key}" aria-hidden="true"></span>'
    if key in SPOT[sheet]:
        row, col = divmod(SPOT[sheet][key], 20)
        return f'<span class="{cls} {sheet}" style="background-position:{col / 19 * 100:.2f}% {row / (ROWS[sheet] - 1) * 100:.2f}%" aria-hidden="true"></span>'
    return f'<span class="{cls} no" aria-hidden="true">{escape(name[:1].upper())}</span>'


site_logo = lambda s, cls='logo': logo(bare(s['d']) if s['d'] and bare(s['d']) in SPOT['c'] else s['n'], s['n'], cls=cls)
has_logo = lambda s: bare(s['d']) in SPOT['c'] or s['n'] in SPOT['c']


def visits(v):
    if v is None:
        return 'Not measured'
    return f'{v / 1e9:.2f} billion' if v >= 1e9 else f'{v / 1e6:.0f}M' if v >= 1e8 else f'{v / 1e6:.1f}M' if v >= 999_500 else f'{v / 1e3:.0f}K' if v >= 1000 else str(v)


pct = lambda p: f'{p:.0f}' if p >= 3 else f'{p:.1f}'
plural = lambda n, w: f'{n} {w}' if n == 1 else f'{n} {w}s'
a = lambda url, text: f'<a href="{url}">{text}</a>'

sites, planet = read('sites.json'), read('planet.json')
cam = [s for s in sites if s['g'] != 'fans']
total = sum(s['v'] or 0 for s in cam)
NET = {'stripchat': 'Stripchat', 'chaturbate': 'Chaturbate', 'livejasmin': 'LiveJasmin', 'bongacams': 'BongaCams', 'streamate': 'Streamate', 'cam4': 'CAM4', 'camsoda': 'CamSoda',
       'flirt4free': 'Flirt4Free', 'xcams': 'XCams', 'dxlive': 'DXLive', 'xlovecam': 'XLoveCam', 'cams': 'Cams.com'}
by = {g: [s for s in sites if s['g'] == g] for g in [*NET, 'own', 'apps', 'fans']}
family = lambda g: by[g] if g in by else [s for s in sites if s['n'] == 'MyFreeCams']
size = {g: sum(s['v'] or 0 for s in family(g)) for g in [*NET, 'myfreecams']}
part = {g: 100 * v / total for g, v in size.items()}

# Ten sign-ins, in the order they go on, with the same words as the client's own page. key, name, people watching on 23 Dec 13:56 UTC, state, its words, what happened in real shows (HALO's show record of 22 Dec),
# then: opening the account, the same show elsewhere, what the site says it pays, good to know.
NOPAY = 'Not on the pages we could read.'
TEN = [
    ('chaturbate', 'Chaturbate', 534863, 'run', 'Running now', 'All 10 real shows came on, usually within half a minute. It is the only site on HALO’s new system so far.',
     f'A live video of her face and of her ID, says {a("https://chaturbate.com/terms/", "its terms")}.',
     f'{a("https://chaturbate.com/terms/", "Allowed")}, as long as she doesn’t advertise another live site in her room.', NOPAY,
     'HALO can also change her goal, her tip menu and her room title there. It took 3 to 6 seconds in our own room on 24 December.'),
    ('camsoda', 'CamSoda', 98670, 'tried', 'Next. Tried on air, off now', 'On HALO’s older system all 7 real shows came on, after 1 to 3 minutes. The last was on 15 December.',
     f'Proof of her age, says {a("https://www.camsoda.com/support/terms", "its terms")}.',
     f'{a("https://www.camsoda.com/support/faq/general-rules-for-broadcasting", "Allowed")}, except during a private show there, or if she took its Exclusive label.',
     f'{a("https://www.camsoda.com/models", "55% or more")}, paid each week.',
     'She has nothing to press there, so it is the easiest one to add. Only she may write in its chat, not staff.'),
    ('stripchat', 'Stripchat', 268499, 'tried', 'Third. Tried on air, off now', 'On HALO’s older system 4 of 7 real shows came on, after 2 to 14 minutes. The last was on 15 December.',
     f'Her documents, a photo and a live selfie. {a("https://support.stripchat.com/hc/en-us/articles/4410734320785-What-documents-do-I-need-to-upload-to-create-my-account", "Usually checked within 24 hours")}.',
     f'Allowed in public chat. A private show {a("https://support.stripchat.com/hc/en-us/articles/4410728008977-Community-Guidelines", "must not be free anywhere else")}.',
     f'{a("https://support.stripchat.com/hc/en-us/articles/5790317503889-How-much-do-Stripchat-models-make-earnings-per-hour", "$0.05 a token")}.',
     'It doesn’t take HALO’s picture directly yet, only through a browser. Her room also shows on xHamsterLive and SuperChatLive.'),
    ('bongacams', 'BongaCams', 74791, 'made', 'Fourth. Built, never on air', 'BongaCams still had the account on hold when we last looked, on 14 December.',
     f'Three photos: her ID, her face, and both together. {a("https://cammingwiki.com/registration-on-bongacams-for-models-couples-and-studio/", "One or two days")}, says a guide that isn’t its own.',
     f'We found no rule against it, and its {a("https://en.bongamodels.com/faq", "help page")} shows how to send one show to several places.', NOPAY,
     'She has to press Start there herself, and its rules let nobody else use her login.'),
    ('cam4', 'CAM4', 8916, 'tried', 'Later. Tried on air, off now', 'On HALO’s older system 4 of 7 real shows came on, after about 2 minutes. CAM4 sometimes holds the room back. The last was on 15 December.',
     f'Her ID and age, {a("https://www.cam4.com/legal/termsofuse", "before the first show")}. It may ask for a live check too.',
     f'{a("https://www.cam4.com/legal/termsofuse", "Allowed")}, but she may not advertise another live site there.', NOPAY,
     f'It has {a("https://www.cam4.com/faq/solo-private-shows", "a button for a private show on another site")}, so nobody on CAM4 sees it for free.'),
    ('myfreecams', 'MyFreeCams', None, 'made', 'Later. Built, never on air', 'It needs one creator’s account.',
     f'Her legal name and some photos, then her ID. {a("https://wiki.myfreecams.com/wiki/Model_Registration_Process", "Usually checked within 24 hours")}.',
     f'Allowed, but {a("https://wiki.myfreecams.com/wiki/Rules_for_Models", "strongly discouraged")}: MyFreeCams says her attention gets split.',
     f'{a("https://wiki.myfreecams.com/wiki/Payment_Information_for_Models", "$0.05 a token")}.',
     'We know no sister site or white label, so this one brings a single site.'),
    ('flirt4free', 'Flirt4Free', None, 'made', 'Later. Built, never on air', 'It needs one creator’s account.',
     f'A photo of her ID, one of her holding it, and a live picture, on {a("https://studios.flirt4free.com/modelsignup/", "its sign-up page")}.',
     f'Not said. {a("https://studios.flirt4free.com/modelsignup/", "Its agreement")} bans promoting other companies’ sites.', NOPAY,
     'One account should also cover Camster, which is on HALO’s list by itself. She presses Start Chat herself.'),
    ('xlovecam', 'XLoveCam', None, 'made', 'Later. Built, never on air', 'It needs one creator’s account.',
     f'Her ID, a photo with it next to her face, and {a("https://performer.xlovecam.com/en/performer/compliance", "proof of her address")}.',
     f'{a("https://www.xlovecam.com/en/support/help/", "Allowed")}. A viewer may ask her to leave the other sites during a private show.',
     f'{a("https://performer.xlovecam.com/?p=ins_anim", "Its sign-up page")} says 95%, but not of what.',
     'A viewer can give her one Love a day. The models with the most Loves in the last hour move up the list.'),
    ('livejasmin', 'LiveJasmin', None, 'tried', 'Later. Tried on air, off now', 'On HALO’s older system 2 of 6 real shows came on, in a lower quality, because LiveJasmin has not allowed outside software on the account yet. The last was on 14 December.',
     f'Her ID and a selfie holding it. {a("https://livejasminwiki.com/studio-and-single-account-registration/", "Checked in 1 to 3 hours")}.',
     f'Allowed, but a guide for its models says she {a("https://livejasminwiki.com/visitor-handling-and-chat-behavior/", "must stay covered in free chat")}. So it needs hours of its own.',
     f'{a("https://new.modelcenter.livejasmin.com/en/", "Up to 80%")}.',
     f'An account she opened by herself {a("https://livejasminwiki.com/studio-and-single-account-registration/", "can’t be moved under a studio later")}. So ask first if she already has one.'),
    ('streamate', 'Streamate', None, 'none', 'Later. Not connected yet', 'HALO can’t send a show there today.',
     f'Her ID, front and back, and a photo holding it, on {a("https://www.streamatemodels.com/signup", "its sign-up page")}. Then a live check of her face at the start of each show.',
     f'She {a("https://streamatehelp.com/wp-content/uploads/2020/04/performer-agreement-2020-04.pdf", "may work on other sites")} but not mention them. {a("https://streamatehelp.com/wp-content/uploads/2022/05/code-of-conduct-May-2022.pdf", "Its rules of May 2022")} ban nudity below the waist in free chat, so it needs hours of its own.', NOPAY,
     'Its sister site Jerkmate is the bigger name, with 31.6M visits to Streamate’s 4.0M.'),
]
OWN_HOURS = {'livejasmin', 'streamate'}
ours = [s for t in TEN for s in family(t[0])]
extra = [s for s in ours if s['k'] in ('sister', 'label')]
seen = {c: sum(s['c'] == c for s in extra) for c in ('same', 'runs', 'sends', 'listed')}
SHORT = {'cam4': 'CAM4', 'myfreecams': 'MyFreeCams'}
fronts = lambda g: sorted((s for s in family(g) if s['k'] in ('sister', 'label')), key=lambda s: (not has_logo(s), -(s['v'] or 0)))


def lane(t):
    n = len(fronts(t[0]))
    return f'<li>{logo(t[0], t[1])}<b>{t[1]}</b><span>{f"+{n} sites" if n else "One site"}</span><em>{visits(size[t[0]])}</em></li>'


def wires():
    out = []
    for i in range(len(TEN)):
        y = (i + .5) * 100 / len(TEN)
        out.append(f'<path{"" if TEN[i][3] == "run" else " class=later"} vector-effect="non-scaling-stroke" d="M0 {50 + (y - 50) * .11:.1f}C50 {50 + (y - 50) * .11:.1f} 42 {y:g} 100 {y:g}"/>')
    return ''.join(sorted(out, key=lambda p: 'later' not in p))


def sign_in(t):
    key, name, watch, state, says, record, acct, both, pay, know = t
    L = fronts(key)
    main = next(s for s in family(key) if s['n'].lower() == name.lower())
    sis, lab = sum(s['k'] == 'sister' for s in L), sum(s['k'] == 'label' for s in L)
    kinds = ' and '.join(plural(n, w) for n, w in ((sis, 'sister site'), (lab, 'white label')) if n)
    show = [s for s in L if has_logo(s) and TWIN.get(bare(s['d'])) not in {bare(o['d']) for o in L}]
    strip = ''.join(site_logo(s, 'mini') for s in show) + (f'<span class="rest">+{len(L) - len(show)} more</span>' if len(L) > len(show) else '')
    sites_ = (f'<p><b>{kinds}</b> come with it</p><div class="strip" aria-hidden="true">{strip}</div><a class="names" href="#g-{key}">Names and visits</a>' if L
              else '<p>No sister site or white label that we know of.</p>')
    seen_ = f'<dd>{watch:,}<i style="--s:{100 * watch / 534863:.1f}"></i></dd>' if watch else '<dd class="soft">Not published</dd>'
    tag = '<span class="tag">Its own hours</span>' if key in OWN_HOURS else ''
    return (f'<li id="s-{key}"><div class="who">{logo(key, name)}<h3>{name}{tag}</h3><p class="st">{ring(state)}{says}</p><p class="rec">{record}</p></div>'
            f'<dl class="meas"><div><dt>Visits a month</dt><dd>{visits(size[key])}<i style="--s:{100 * size[key] / size["stripchat"]:.1f}"></i></dd></div>'
            f'<div><dt>Watching at once</dt>{seen_}</div></dl><div class="brings">{sites_}</div>'
            f'<details><summary>Account, rules and pay<svg class="open" viewBox="0 0 24 24" aria-hidden="true"><use href="#down"/></svg></summary><dl class="facts">'
            f'<div><dt>Opening the account</dt><dd>{acct}</dd></div><div><dt>The same show on other sites</dt><dd>{both}</dd></div>'
            f'<div><dt>What the site says it pays</dt><dd>{pay}</dd></div><div><dt>Good to know</dt><dd>{know}</dd></div></dl></details></li>\n')


def climb():
    out, up = [], 0
    for t in sorted(TEN, key=lambda t: -size[t[0]]):
        add, up = part[t[0]], up + part[t[0]]
        out.append(f'<li><b>{up:.0f}</b><div style="--u:{up:.1f};--a:{add:.2f}"><i></i></div>{logo(t[0], t[1])}<span class="hid">{t[1]} adds {pct(add)}, which makes {up:.0f} of every 100 visits</span></li>')
    return ''.join(out)


SEEN = {'same': 'Same rooms', 'sends': 'Sends people on', 'runs': 'Runs on it', 'listed': 'Not confirmed'}


def big_front(s):
    top = big[0]['v']
    return (f'<li>{site_logo(s)}<b>{escape(s["n"].split(" (")[0])}</b><span>with {NET[s["g"]]}</span><i style="--s:{100 * s["v"] / top:.1f}"></i><em>{visits(s["v"])}</em></li>')


big = sorted((s for s in extra if s['v']), key=lambda s: -s['v'])[:12]

# The bench: name in sites.json, state, words, why
BENCH = [
    ('Fansly Live', 'none', 'Not connected yet', 'It gives an address and a key, so it can be done. She mostly sells to fans she already has.'),
    ('Amateur.tv', 'made', 'Built, waiting for an account', 'Bigger than XLoveCam with all its sites, so it could take that place. 87 of every 100 visits come from Spain.'),
    ('Camera Prive', 'none', 'Not started', 'As big as Streamate with all its sites. Brazilian, in Portuguese. We don’t know yet how a show gets in.'),
    ('ManyVids (MV Live)', 'none', 'Not connected', 'It gives no key for outside software. Only its own page can stream there.'),
    ('AdultWork', 'none', 'Not connected', 'Its help page says it takes no outside software.'),
    ('LoyalFans', 'none', 'Not connected yet', 'A fan site. We have not seen a stream key on a real account.'),
    ('SinParty', 'none', 'Not started', 'Guides say it takes outside software.'),
    ('FC2 Live', 'none', 'Not started', '95 of every 100 visits come from Japan, and sign-up is in Japanese.'),
    ('XCams', 'none', 'Not started', 'Small, but it would bring 23 more sites with one sign-in.'),
    ('Joystick.tv', 'made', 'Built, waiting for an account', 'Small. Its own guide explains how to be on several sites at once.'),
]


def bench(row):
    n, state, says, why = row
    s = next((s for s in sites if s['n'].lower() == n.lower()), None)
    assert s, n
    v = size['xcams'] if n == 'XCams' else s['v']
    return v, f'<li>{site_logo(s)}<b>{n.split(" (")[0]}</b><em>{visits(v)}</em><span class="st">{ring(state)}{says}</span><p>{why}</p></li>'


# HALO's state on a site, by the name in the list. Anything not named here is not started.
STATE = {'Chaturbate': 'Running now', **dict.fromkeys(['CamSoda', 'Stripchat', 'Cam4', 'LiveJasmin'], 'Tried on air, off now'),
         **dict.fromkeys(['xHamsterLive', 'SuperChatLive'], 'Seen on air in our tests'),
         **dict.fromkeys(['BongaCams', 'MyFreeCams', 'Flirt4Free', 'Camster', 'XLoveCam', 'Amateur.tv', 'Joystick.tv'], 'Built, never on air')}
assert set(STATE) <= {s['n'] for s in sites}, set(STATE) - {s['n'] for s in sites}
CLOSED = {'Cherry.tv': 'Closed on 1 November 2025', 'Webcamsex.se': 'Closed'}


def row(s):
    name, dom = s['n'].split(' (')[0], s['d'] or ''
    notes = [] if name.lower().replace(' ', '') in dom.lower() or dom.lower() in name.lower() else [dom]
    if name in STATE:
        notes.append(STATE[name])
    elif s.get('c'):
        notes.append(SEEN[s['c']])
    if name in CLOSED:
        notes.append(CLOSED[name])
    tags = ' '.join(t for t, on in (('halo', name in STATE), ('free', s.get('c') == 'same')) if on)
    q = f'{name} {dom} {NET.get(s["g"], "")}'.lower()
    return f'<li data-q="{escape(q)}" data-t="{tags}">{site_logo(s)}<b>{escape(name)}</b><em>{visits(s["v"])}</em>{f"<p>{escape(". ".join(n for n in notes if n))}</p>" if notes else ""}</li>'


RULE = {1: 'Adult shows allowed', 0: 'No adult shows', None: 'No rule found on adult shows'}
COUNTRY = {'US': 'US', 'CN': 'China', 'JP': 'Japan', 'KR': 'South Korea', 'IN': 'India', 'RU': 'Russia', 'SG': 'Singapore', 'GB': 'UK', 'ID': 'Indonesia', 'BR': 'Brazil', 'TW': 'Taiwan', 'PH': 'Philippines', 'AU': 'Australia', 'TR': 'Turkey', 'IR': 'Iran', 'PK': 'Pakistan',
           'BD': 'Bangladesh', 'CY': 'Cyprus', 'FR': 'France', 'PT': 'Portugal', 'BY': 'Belarus', 'VN': 'Vietnam', 'ZA': 'South Africa'}


def other(p):
    home = COUNTRY.get(p.get('h'), '')
    say = RULE[p['a']] + (f'. {home}' if home else '')
    return (f'<li data-q="{escape((p["n"] + " " + p["d"] + " " + home).lower())}" data-t="{"adult" if p["a"] == 1 else ""}">{logo(p["i"], p["n"], "p")}'
            f'<b>{escape(p["n"].split(" (")[0])}</b><em>{visits(p["v"])}</em><p>{say}</p></li>')


def group(gid, mark, name, about, items):
    return (f'<details id="g-{gid}"><summary>{mark}<b>{name}</b><span class="about">{about}</span><svg class="open" viewBox="0 0 24 24" aria-hidden="true"><use href="#down"/></svg></summary>'
            f'<ul class="sites">{"".join(items)}</ul></details>\n')


bysize = lambda L: sorted(L, key=lambda s: -(s['v'] if s['v'] is not None else -1))
PLACES = {'video': 'Video and film', 'gaming': 'Gaming', 'social': 'Social and talent shows', 'shopping': 'Live shopping', 'voice': 'Voice rooms', 'messenger': 'Messengers'}
mark = lambda s: f'<span class="logo no" aria-hidden="true">{s}</span>'


def groups():
    out = []
    for g in sorted(NET, key=lambda g: -size[g]):
        L = sorted(by[g], key=lambda s: (s['k'] != 'parent', -(s['v'] or 0)))
        out.append(group(g, logo(g, NET[g]) if g in PNG else site_logo(L[0]), NET[g], f'{len(L)} sites, {visits(size[g])} visits', map(row, L)))
    v = lambda g: visits(sum(s['v'] or 0 for s in by[g]))
    out.append(group('own', mark(len(by['own'])), 'Cam sites on their own', f'{v("own")} visits', map(row, bysize(by['own']))))
    out.append(group('apps', mark(len(by['apps'])), 'Paid chat and video call apps', f'{v("apps")} visits', map(row, bysize(by['apps']))))
    out.append(group('fans', mark(len(by['fans'])), 'Fan sites that can go live', 'Not counted as cam sites', map(row, bysize(by['fans']))))
    for t, name in PLACES.items():
        L = bysize([p for p in planet if p['t'] == t])
        ok, no = sum(p['a'] == 1 for p in L), sum(p['a'] == 0 for p in L)
        out.append(group(t, mark(len(L)), name, f'{no} ban adult shows' + (f', {ok} allow them' if ok else ''), map(other, L)))
    return ''.join(out)


STEPS = [
    ('Her phone sends one picture', 'She presses Go Live in a phone or laptop browser. A second site costs her phone nothing.', 'run', 'Works, in real Chaturbate shows'),
    ('HALO copies it to each site', 'With several sites on, the strictest one sets the picture for all of them. Planned: a smaller copy, only for the sites that need one.', 'tried', 'Tried with up to six rooms, 2 December'),
    ('HALO looks from outside', 'It opens her room the way a fan does, to see that she is really on.', 'tried', 'Used in the December test shows'),
    ('Chat and tips come back', 'All in one feed, on one screen. On 1 December a fan’s “Hey” reached her app from Stripchat.', 'run', 'Works on Chaturbate. Built for CamSoda, Stripchat and BongaCams'),
    ('A private show clears her other rooms', 'HALO creators don’t do private shows. If one starts anyway, her other rooms go off air, so nobody sees it for free.', 'made', 'Built. Not watched yet in two real rooms'),
    ('End means off, everywhere', 'She presses End once. CamSoda was dark in 5 to 20 seconds. CAM4 took more than two minutes.', 'tried', 'Tried on 1 and 2 December'),
]
NEXTS = [
    ('Three good Chaturbate shows in a row', 'This is the work now. On air within 30 seconds, sharp and steady, and off within a minute of End. On 24 December it stands at 0 of 3.'),
    ('One card for each site, one state for each login', 'HALO will check every login each day, so a dead one is found at noon and not when she presses Go Live.'),
    ('Two pretend sites, one broken on purpose', 'The healthy one must not lose a single picture. That shows that one site can’t hurt another.'),
    ('Chaturbate and CamSoda together', 'In our own rooms, with a real camera. Three shows of 15 minutes, and strangers see both.'),
    ('Stripchat, with xHamsterLive and SuperChatLive', 'Waits for Stripchat to take HALO’s picture directly, or for three good shows through the browser.'),
    ('BongaCams, then CAM4', 'BongaCams waits for its account to pass review, and for an answer on who may sign in.'),
    ('MyFreeCams, Flirt4Free and XLoveCam', 'Each is built, and waits for one creator’s account.'),
    ('LiveJasmin and Streamate, in hours of their own', 'LiveJasmin waits for its yes to outside software. Streamate still has to be connected.'),
]

measured = sum(s['v'] is not None for s in cam)
best = sorted([*(size[g] for g in NET), *(s['v'] or 0 for s in by['own']), *(s['v'] or 0 for s in by['apps'])], reverse=True)
reach = {n: 100 * sum(best[:n]) / total for n in (10, 20)}
steps = sorted((part[t[0]] for t in TEN), reverse=True)
share10 = sum(steps)
nologo = sum(not has_logo(s) for s in sites)
print(f'cam {len(cam)}, measured {measured}, visits {total:,}; ten: {len(ours)} sites, {len(extra)} extra {seen}, {share10:.1f}%; first three {sum(steps[:3]):.1f}, last five {sum(steps[5:]):.1f}; '
      f'ten biggest {reach[10]:.1f}, twenty {reach[20]:.1f}; planet {len(planet)}; no logo {nologo}')
logos_css = ''.join(f'.l-{k}{{background-image:url({data(HERE / "logos" / f"{k}.png", "image/png")})}}' for k in PNG)
logos_css += ''.join(f'.{k}{{background-image:url({data(HERE / f, "image/webp")});background-size:2000% {ROWS[k] * 100}%}}' for k, f in (('c', 'logos-cams.webp'), ('p', 'logos-planet.webp')))
fills = {
    'FIGTREE': data(CB / 'fonts/figtree.woff2', 'font/woff2'), 'MONTSERRAT': data(CB / 'fonts/montserrat.woff2', 'font/woff2'), 'LOGOS': logos_css,
    'PHONE': (f'<picture><source media="(prefers-color-scheme: light)" srcset="{data(CB / "img/live-a-phone-light.webp", "image/webp")}">'
              f'<img class="shot" src="{data(CB / "img/live-a-phone-dark.webp", "image/webp")}" width="390" height="844" alt="Her phone during a show, with her picture, chat and tips on one screen"></picture>'),
    'LANES': ''.join(map(lane, TEN)), 'WIRES': wires(), 'SIGNINS': ''.join(map(sign_in, TEN)), 'CLIMB': climb(), 'BIG': ''.join(map(big_front, big)), 'BENCH': ''.join(b for _, b in sorted(map(bench, BENCH), reverse=True)),
    'NTEN': str(len(ours)), 'NEXTRA': str(len(extra)), 'P10': f'{share10:.0f}', 'P3': f'{sum(steps[:3]):.0f}', 'PLAST': f'{sum(steps[5:]):.0f}', 'PBEST': f'{reach[10]:.0f}', 'P20': f'{reach[20]:.0f}',
    'SAME': str(seen['same']), 'OPENED': str(seen['same'] - 2), 'RUNS': str(seen['runs']), 'SENDS': str(seen['sends']), 'LISTED': str(seen['listed']),
    'NCAM': str(len(cam)), 'NNET': str(len(NET)), 'NFANS': str(len(by['fans'])), 'NPLANET': str(len(planet)), 'NALL': str(len(sites) + len(planet)), 'NOFIG': str(len(cam) - measured), 'BILLION': f'{total / 1e9:.2f}',
    'GROUPS': groups(),
    'STEPS': ''.join(f'<li><h3>{h}</h3><p>{b}</p><p class="st">{ring(s)}{c}</p></li>' for h, b, s, c in STEPS),
    'NEXTS': ''.join(f'<li{" class=first" if not i else ""}><b>{h}</b><p>{b}</p></li>' for i, (h, b) in enumerate(NEXTS)),
}
page = (HERE / 'page.html').read_text()
for k, v in fills.items():
    assert f'/*{k}*/' in page, k
    page = page.replace(f'/*{k}*/', v)
(HERE.parent / 'index.html').write_text(page)
print(f'{len(page) / 1024:.0f} KB')
