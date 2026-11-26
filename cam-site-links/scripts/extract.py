"""Pull every sentence that touches links, other sites, promotion or penalties out of one site's saved pages.

usage: python3 -I extract.py <data root> <site>
Writes <site>/pages.tsv (one row per saved page with text) and <site>/passages.tsv (each matching sentence once, with the
number of pages it appears on and the first page it came from). A script picks the sentences; a reader decides.
"""
import csv, os, re, sys

WORDS = re.compile(
    r'onlyfans|only fans|fansly|loyal ?fans|manyvids|clips4sale|justfor\.?fans|\bjff\b|\bmym\b|fanvue|fan ?club|'
    r'subscription (site|platform|service)|\blinks?\b|linking|\burls?\b|\bbio\b|about me|instagram|twitter|tiktok|'
    r'snapchat|telegram|whatsapp|discord|reddit|bluesky|social (media|network)|socials\b|linktree|link.in.bio|allmylinks|'
    r'beacons|websites?|web site|domain|promot|advertis|third.party|other (sites?|platforms?|websites?|cam)|'
    r'competi(tor|ng)|off.?(site|platform)|outside (the|of)|elsewhere|external|redirect|solicit|contact (info|details)|'
    r'qr code|watermark|logo|username|display name|room (subject|topic|title)|penalt|\bfine[sd]?\b|suspen|\bban|'
    r'terminat|exclusive|multi.?stream|simultaneous|wish ?list|tip menu', re.I)
X = re.compile(r'\bX\b')
SPLIT = re.compile(r'(?<=[.!?])\s+(?=[A-Z"“(\d])')


def main():
    root, site = sys.argv[1:3]
    d = os.path.join(root, site)
    man = list(csv.DictReader(open(os.path.join(d, 'manifest.tsv'), encoding='utf-8'), delimiter='\t'))
    pages, found = [], {}
    for r in man:
        p = os.path.join(d, 'text', r['file'] + '.txt')
        if r['status'] != '200' or not os.path.exists(p):
            continue
        text = open(p, encoding='utf-8').read()
        if not text.strip():
            continue
        title = text.split('\n', 1)[0][:120]
        pages.append(dict(file=r['file'], url=r['url'], method=r['method'], chars=len(text), first_line=title))
        here = set()
        for line in text.split('\n'):
            for s in SPLIT.split(line):
                s = s.strip()
                if 15 <= len(s) <= 1500 and (WORDS.search(s) or X.search(s)) and s not in here:
                    here.add(s)
                    if s in found:
                        found[s][1] += 1
                    else:
                        found[s] = [r, 1]
    with open(os.path.join(d, 'pages.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['file', 'url', 'method', 'chars', 'first_line'], delimiter='\t')
        w.writeheader()
        w.writerows(pages)
    with open(os.path.join(d, 'passages.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t')
        w.writerow(['pid', 'pages', 'file', 'url', 'sentence'])
        for i, (s, (r, n)) in enumerate(found.items(), 1):
            w.writerow([f'{site[:3]}{i:05d}', n, r['file'], r['url'], s.replace('\t', ' ')])
    print(f'{site}: {len(pages)} pages with text, {len(found)} sentences')


if __name__ == '__main__':
    main()
