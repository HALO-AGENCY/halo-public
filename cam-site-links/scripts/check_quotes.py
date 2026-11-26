"""Check that every quote a reader gave is, word for word, in a page this script saved.

usage: python3 -I check_quotes.py <data root> <decisions.tsv>...
A quote passes when, with whitespace and curly quotes normalised, it is inside the text of the file it names; if not,
inside any saved page of that site. Prints each miss and the totals; exits 1 on any miss.
"""
import csv, os, re, sys

ALIAS = {'xhamsterlive': ['xhamsterlive', 'stripchat'], 'stripchat': ['stripchat', 'xhamsterlive']}


def norm(s):
    for a, b in (('’', "'"), ('‘', "'"), ('“', '"'), ('”', '"'), (' ', ' '), ('–', '-'), ('—', '-')):
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip().lower()


root, files = sys.argv[1], sys.argv[2:]
cache, total, bad, loose = {}, 0, 0, 0


def site_texts(site):
    if site not in cache:
        out = {}
        for s in ALIAS.get(site, [site]):
            td = os.path.join(root, s, 'text')
            for f in os.listdir(td) if os.path.isdir(td) else []:
                out[f[:-4]] = norm(open(os.path.join(td, f), encoding='utf-8').read())
        cache[site] = out
    return cache[site]


for path in files:
    for r in csv.DictReader(open(path, encoding='utf-8'), delimiter='\t'):
        q = norm(r.get('quote') or '')
        if not q:
            continue
        total += 1
        T = site_texts(r['site'])
        if q in T.get((r.get('file') or '').strip(), ''):
            continue
        if any(q in t for t in T.values()):
            loose += 1
            continue
        bad += 1
        print(f"MISS {r['site']} {r['question']}: {r['quote'][:120]}")
print(f'{total - bad} of {total} quotes found word for word ({loose} in a different page of the same site than named)')
sys.exit(1 if bad else 0)
