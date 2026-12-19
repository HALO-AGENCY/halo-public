"""Make the public copy of the sweep's sites.json: no creator name, no local paths, no internal fields.

usage: python3 -I public_top50.py <sites.json> <data/top50.json>
The published page never names the creator; it says "she" / "the model".
The creator's name comes from PRIVATE_NAMES (comma-separated, never committed): PRIVATE_NAMES=<name> python3 -I ...
"""
import json, os, re, sys

NAMES = [n.strip() for n in os.environ.get('PRIVATE_NAMES', '').split(',') if n.strip()]
if not NAMES:
    sys.exit('set PRIVATE_NAMES to the creator name(s) to scrub')

DROP = {'slice', 'pages_blocked', 'researcher_answer'}
SUBS = [p for n in NAMES for p in ((re.compile(rf"\b{re.escape(n)}'s\b"), "her"), (re.compile(rf"\b{re.escape(n)}\b"), "the model"))]
SUBS += [(re.compile(r"/(?:home|Users)/[^\s'\"]+"), "[local file]"), (re.compile(r"~/[A-Za-z_]+[^\s'\"]*"), "[local file]")]


def scrub(x):
    if isinstance(x, dict):
        return {k: scrub(v) for k, v in x.items() if k not in DROP}
    if isinstance(x, list):
        return [scrub(v) for v in x]
    if isinstance(x, str):
        for pat, rep in SUBS:
            x = pat.sub(rep, x)
    return x


rows = scrub(json.load(open(sys.argv[1], encoding='utf-8')))
text = json.dumps(rows, indent=1, ensure_ascii=False)
PRIVATE = re.compile('|'.join([re.escape(n) for n in NAMES] + [r'/home/', r'/Users/', r'_Workspace']), re.I)
assert not PRIVATE.search(text), 'private text left'
open(sys.argv[2], 'w', encoding='utf-8').write(text + '\n')
print(f'{len(rows)} rows written, scrubbed')
