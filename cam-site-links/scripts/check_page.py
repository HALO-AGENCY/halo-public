"""Check every <blockquote> and every "quoted" phrase on the public page against the saved pages, word for word.

usage: python3 -I check_page.py <data root> <page.html>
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

quotes = [re.sub(r'<[^>]+>', '', q) for q in re.findall(r'<blockquote>(.*?)</blockquote>', src, re.S)]
LABELS = {'Not said'}  # the page's own answer labels, not quotes
segments = re.split(r'<[^>]+>', re.sub(r'<blockquote>.*?</blockquote>', '', src.split('<body>')[1], flags=re.S))
inline = [q for seg in segments for q in re.findall(r'"([^"]*)"', seg) if len(q) >= 6 and q not in LABELS]
miss = 0
for kind, items in (('quote', quotes), ('inline', inline)):
    for q in items:
        n = norm(q)
        hit = [s for s, t in texts.items() if n in t]
        miss += not hit
        print(f"{'FOUND  ' if hit else 'MISSING'} {kind:6s} {','.join(hit)[:40]:40s} {q[:90]}")
print(f'{len(quotes) + len(inline) - miss} of {len(quotes) + len(inline)} found')
sys.exit(1 if miss else 0)
