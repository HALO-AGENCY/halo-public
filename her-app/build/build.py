"""Builds the flow map of the streaming app: python3 -I build.py <new folder>[,<newer first>] <before folder> [<more before> ...]
Pictures are <state>-<phone|laptop>-<light|dark>.png, taken by HALO's own picture run on a made-up creator. A later before folder wins."""
import hashlib, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE.parent
WIDTH = {'phone': 390, 'laptop': 1200}


def stages():
    out = []
    for raw in (HERE / 'map.txt').read_text().splitlines():
        if not raw.strip() or raw.startswith('#'):
            continue
        parts = [p.strip() for p in raw.lstrip('@! ').split('|')]
        if raw.startswith('@'):
            out.append({'id': parts[0], 'name': parts[1], 'line': parts[2], 'steps': []})
        else:
            out[-1]['steps'].append({'id': parts[0], 'name': parts[1], 'line': parts[2], 'wrong': raw.startswith('!'), 'has': []})
    return out


def paths(data):
    """flow.txt: which step leads to which. Every step of the map is on it exactly once."""
    at, here, done = {g['id']: g for g in data}, None, []
    for raw in (HERE / 'flow.txt').read_text().splitlines():
        if not raw.strip() or raw.startswith('#'):
            continue
        if raw.startswith('@'):
            here = at[raw[1:].strip()]
            here['paths'], own = [], set()
            continue
        head, _, rest = raw.lstrip('! ').partition('::')
        came, _, why = head.partition(':')
        body, _, end = rest.partition('=>')
        parts = [p.strip() for p in re.split(r'(-\[.*?\]-|\|)', body)]
        steps = [{'id': parts[0]}] + [{'id': s, **({'or': 1} if how == '|' else {'by': how[2:-2]})} for how, s in zip(parts[1::2], parts[2::2])]
        if came.strip() != 'start' and came.strip() not in own:
            sys.exit(f'flow.txt: {came.strip()} is not above the path that leaves it')
        own.update(s['id'] for s in steps)
        done += [s['id'] for s in steps]
        here['paths'].append({'from': came.strip(), 'why': why.strip(), 'steps': steps, **({'end': end.strip()} if end.strip() else {}), **({'wrong': 1} if raw.startswith('!') else {})})
    want = [s['id'] for g in data for s in g['steps']]
    if sorted(want) != sorted(done):
        sys.exit(f'flow.txt: missing {sorted(set(want) - set(done))}, unknown {sorted(set(done) - set(want))}, twice {sorted({d for d in done if done.count(d) > 1})}')


def main():
    afters, befores = [Path(p) for p in sys.argv[1].split(',')], [Path(p) for p in sys.argv[2:]]
    data, jobs = stages(), []
    paths(data)
    img = PAGE / 'img'
    img.mkdir(exist_ok=True)
    for stage in data:
        for step in stage['steps']:
            for size in WIDTH:
                for mode in ('dark', 'light'):
                    name = f"{step['id']}-{size}-{mode}"
                    sources = {'a': next((a / f'{name}.png' for a in afters if (a / f'{name}.png').exists()), None), 'b': next((b / f'{name}.png' for b in reversed(befores) if (b / f'{name}.png').exists()), None)}
                    for kind, src in sources.items():
                        if src is None or not src.exists():
                            continue
                        step['has'].append(f'{kind}-{size}-{mode}')
                        jobs.append((src, img / f"{step['id']}-{kind}-{size}-{mode}.webp", WIDTH[size]))
        for step in stage['steps']:
            if not any(h.startswith('a-') for h in step['has']):
                print('no new picture:', step['id'])
        stage['steps'] = [s for s in stage['steps'] if any(h.startswith('a-') for h in s['has'])]

    keep = {dst for _, dst, _ in jobs}
    for old in img.glob('*.webp'):
        if old not in keep:
            old.unlink()

    # A picture made from the same file before is kept: this note, beside the repo and never in it, says what each one was made from.
    came = PAGE.parents[1] / 'her-app-pictures-from.json'
    was = json.loads(came.read_text()) if came.exists() else {}
    now = {dst.name: hashlib.sha256(src.read_bytes()).hexdigest()[:16] for src, dst, _ in jobs}
    todo = [j for j in jobs if not j[1].exists() or was.get(j[1].name) != now[j[1].name]]

    def convert(job):
        src, dst, width = job
        subprocess.run(['magick', str(src), '-strip', '-resize', f'{width}x>', '-quality', '76', str(dst)], check=True)

    with ThreadPoolExecutor(6) as pool:
        list(pool.map(convert, todo))
    came.write_text(json.dumps(now, separators=(',', ':')))
    page = (HERE / 'page.html').read_text().replace('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    (PAGE / 'index.html').write_text(page)
    total = sum(f.stat().st_size for f in img.glob('*.webp'))
    print(len(todo), 'made anew of', len(jobs), 'pictures,', total // 1024, 'KB,', sum(len(s['steps']) for s in data), 'screens')


main()
