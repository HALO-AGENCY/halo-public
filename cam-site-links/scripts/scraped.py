"""Sum up what was scraped per site, for the page's "What we read" dropdowns, and write each site's page list.

usage: python3 -I scraped.py <data root> <decisions dir> <out dir>
Writes <out dir>/scraped.json and <out dir>/pages-<site>.tsv (url, found_by, method, status, chars, fetched_utc).
"""
import collections, csv, json, os, sys

root, dd, out = sys.argv[1:4]
FOUND = {'zendesk': 'help-centre article list', 'seed': 'fixed address', 'sitemap': 'sitemap', 'link': 'link on a read page'}
res = {}
for site in sorted(os.listdir(root)):
    mf = os.path.join(root, site, 'manifest.tsv')
    if not os.path.exists(mf):
        continue
    rows = list(csv.DictReader(open(mf, encoding='utf-8'), delimiter='\t'))
    ok = [r for r in rows if r['status'] == '200' and int(r['text_chars'] or 0) > 0]
    dec = list(csv.DictReader(open(os.path.join(dd, site + '.tsv'), encoding='utf-8'), delimiter='\t'))
    cited = collections.Counter(r['url'] for r in dec if r['url'])
    title = {r['url']: r['first_line'] for r in csv.DictReader(open(os.path.join(root, site, 'pages.tsv'), encoding='utf-8'), delimiter='\t')}
    bad = collections.Counter(r['status'] for r in rows if r['status'] != '200')
    res[site] = dict(
        tried=len(rows), read=len(ok),
        found={FOUND.get(k, k): v for k, v in collections.Counter(r['found_by'].split(':')[0] for r in ok).most_common()},
        browser=sum(r['method'] == 'chromium' for r in ok),
        failed={k: v for k, v in bad.most_common()},
        sentences=sum(1 for _ in open(os.path.join(root, site, 'passages.tsv'), encoding='utf-8')) - 1,
        decisions=len(dec),
        window=[min(r['fetched_utc'] for r in rows), max(r['fetched_utc'] for r in rows)],
        deciding=[dict(url=u, n=n, title=title.get(u, '')[:90]) for u, n in cited.most_common()],
    )
    with open(os.path.join(out, f'pages-{site}.tsv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['url', 'found_by', 'method', 'status', 'chars', 'fetched_utc'])
        for r in sorted(rows, key=lambda r: r['url']):
            w.writerow([r['url'], FOUND.get(r['found_by'].split(':')[0], r['found_by']), r['method'], r['status'],
                        r['text_chars'], r['fetched_utc']])
json.dump(res, open(os.path.join(out, 'scraped.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for s, v in res.items():
    print(s, v['tried'], v['read'], v['found'], v['browser'], v['failed'], len(v['deciding']))
