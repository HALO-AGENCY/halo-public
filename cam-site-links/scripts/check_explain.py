"""Check every quote in explain/<site>.json word for word against what was saved.

usage: python3 -I check_explain.py <research root> <explain json>...
Rules quotes (cells.*.rules, penalty) must be in data/<site>/text/<file>.txt (or any page of that site);
forum quotes (practice, source "acf") must be in the `text` of that pid in forums/acf/posts.tsv;
web quotes (practice, source "web") must be in forums/web/text/<ref>.txt. Exits 1 on any miss.
"""
import csv, json, os, re, sys

root, files = sys.argv[1], sys.argv[2:]
csv.field_size_limit(10 ** 8)
ALIAS = {'stripchat': ['stripchat', 'xhamsterlive'], 'xhamsterlive': ['xhamsterlive', 'stripchat']}


def norm(s):
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace(' ', ' ')
    s = s.replace('—', '-').replace('–', '-').replace('​', '')
    return re.sub(r'\s+', ' ', s.replace(' / ', ' ')).strip().lower()


posts = {r['pid']: norm(r['text']) for r in csv.DictReader(open(os.path.join(root, 'forums/acf/posts.tsv'), encoding='utf-8'), delimiter='\t')}
cache = {}


def site_text(site):
    if site not in cache:
        parts = []
        for s in ALIAS.get(site, [site]):
            d = os.path.join(root, 'data', s, 'text')
            parts += [norm(open(os.path.join(d, f), encoding='utf-8', errors='replace').read()) for f in os.listdir(d)]
        cache[site] = parts
    return cache[site]


total = bad = 0
for fn in files:
    E = json.load(open(fn, encoding='utf-8'))
    site = E['site']
    rules = [(f'{k}', q) for k, c in E['cells'].items() for q in c.get('rules', [])]
    if E.get('penalty', {}).get('quote'):
        rules.append(('penalty', E['penalty']))
    for where, q in rules:
        total += 1
        n = norm(q['quote'])
        f = os.path.join(root, 'data', site, 'text', (q.get('file') or 'x') + '.txt')
        ok = (os.path.exists(f) and n in norm(open(f, encoding='utf-8', errors='replace').read())) or any(n in t for t in site_text(site))
        if not ok:
            bad += 1
            print(f'MISS {site} {where}: {q["quote"][:100]}')
    for p in E.get('practice', []):
        total += 1
        n = norm(p['quote'])
        if p.get('source') == 'web':
            f = os.path.join(root, 'forums/web/text', p['ref'] + '.txt')
            ok = os.path.exists(f) and n in norm(open(f, encoding='utf-8', errors='replace').read())
        else:
            ok = n in posts.get(p.get('ref', ''), '')
        if not ok:
            bad += 1
            print(f'MISS {site} practice {p.get("ref")}: {p["quote"][:100]}')
    names = re.findall(r'@\w+', json.dumps(E, ensure_ascii=False))
    if names:
        print(f'NOTE {site}: handles in text {names[:5]}')
print(f'{total - bad} of {total} quotes found word for word')
sys.exit(1 if bad else 0)
