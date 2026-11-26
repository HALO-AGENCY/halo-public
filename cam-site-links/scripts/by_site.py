"""Split forums/acf/posts.tsv into one file per site, keeping posts that name the site (or sit on its board) and that themselves talk
about OnlyFans, links, socials, promotion, other sites or link penalties.

usage: python3 -I by_site.py <research root>
Writes forums/acf/by-site/<site>.tsv (same columns as posts.tsv) and prints the counts.
"""
import csv, os, re, sys

R = sys.argv[1]
csv.field_size_limit(10 ** 8)
STRONG = re.compile(r"only ?fans|(?-i:\bOF\b)|fansly|loyalfans|manyvids|\blinks?\b|linktree|allmylinks|beacons|\bbio\b|social media"
                    r"|instagram|\binsta\b|twitter|tiktok|snapchat|promot|advertis|off.?site|other sites?|other platforms?"
                    r"|multi.?stream|cross.?promo|exclusive|\bQR\b|url", re.I)
GROUP = {'xhamsterlive': 'stripchat'}
rows = list(csv.DictReader(open(os.path.join(R, 'forums/acf/posts.tsv'), encoding='utf-8'), delimiter='\t'))
out = os.path.join(R, 'forums/acf/by-site')
os.makedirs(out, exist_ok=True)
sites = ['chaturbate', 'bongacams', 'camsoda', 'stripchat', 'myfreecams', 'cam4', 'livejasmin', 'flirt4free']
for s in sites:
    keep = []
    for r in rows:
        tags = {GROUP.get(t, t) for t in r['sites'].split(',') if t} | {r['board']}
        if s in tags and STRONG.search(r['text']) and len(r['text']) >= 40:
            keep.append(r)
    with open(os.path.join(out, s + '.tsv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter='\t')
        w.writeheader()
        w.writerows(sorted(keep, key=lambda r: r['post_date'], reverse=True))
    print(s, len(keep), sum(len(r['text']) for r in keep))
