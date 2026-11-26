"""Check every <blockquote> and every "quoted" phrase on the public page against the saved pages, word for word.

usage: python3 -I check_page.py <data root> <page.html> [<forums dir>]
Prints FOUND <site> or MISSING for each; exits 1 on any miss.
"""
import html, os, re, sys

root, page = sys.argv[1:3]
src = open(page, encoding='utf-8').read()


def norm(s):
    s = html.unescape(s)
    s = s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')
    s = s.replace('—', '-').replace('–', '-').replace(' ', ' ')
    return re.sub(r'\s+', ' ', s).strip().lower()


texts = {}
for site in sorted(os.listdir(root)):
    d = os.path.join(root, site, 'text')
    if not os.path.isdir(d):
        continue
    texts[site] = ' '.join(norm(open(os.path.join(d, f), encoding='utf-8', errors='replace').read())
                           for f in os.listdir(d))
if len(sys.argv) > 3:  # optional forums dir: forum posts and the saved articles count as sources too
    import csv
    csv.field_size_limit(10 ** 8)
    fd = sys.argv[3]
    texts['forum'] = ' '.join(norm(r['text'].replace(' / ', ' ')) for r in
                              csv.DictReader(open(os.path.join(fd, 'acf/posts.tsv'), encoding='utf-8'), delimiter='\t'))
    wd = os.path.join(fd, 'web/text')
    texts['web'] = ' '.join(norm(open(os.path.join(wd, f), encoding='utf-8').read()) for f in os.listdir(wd))

quotes = [re.sub(r'<[^>]+>', '', q) for q in re.findall(r'<blockquote>(.*?)</blockquote>', src, re.S)]
LABELS = {'Not said', 'OnlyFans'}  # the page's own labels and bare names, not quotes
segments = re.split(r'<[^>]+>', re.sub(r'<blockquote>.*?</blockquote>', '', src.split('<body>')[1], flags=re.S))
inline = [q for seg in segments for q in re.findall(r'"([^"]*)"', html.unescape(seg)) if len(q) >= 6 and q not in LABELS]
miss = 0
for kind, items in (('quote', quotes), ('inline', inline)):
    for q in items:
        n = norm(q)
        hit = [s for s, t in texts.items() if n in t]
        miss += not hit
        print(f"{'FOUND  ' if hit else 'MISSING'} {kind:6s} {','.join(hit)[:40]:40s} {q[:90]}")
print(f'{len(quotes) + len(inline) - miss} of {len(quotes) + len(inline)} found')
sys.exit(1 if miss else 0)
