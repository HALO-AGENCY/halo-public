"""Make the public copy of the sweep's sites.json: no creator name, no local paths, no internal fields.

usage: python3 -I public_top50.py <sites.json> <data/top50.json>
The published page never names the creator; it says "she" / "the model".
"""
import json, re, sys

DROP = {'slice', 'pages_blocked', 'researcher_answer'}
SUBS = [(re.compile(r"\bLily's\b"), "her"), (re.compile(r"\bLily\b"), "the model"),
        (re.compile(r"/home/[^\s'\"]+"), "[local file]"), (re.compile(r"~/[A-Za-z_]+[^\s'\"]*"), "[local file]")]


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
assert not re.search(r'lily|/home/|HALO_Workspace', text, re.I), 'private text left'
open(sys.argv[2], 'w', encoding='utf-8').write(text + '\n')
print(f'{len(rows)} rows written, scrubbed')
