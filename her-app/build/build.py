"""Builds the flow map of the streaming app: python3 -I build.py <after folder> <before folder> [<more before> ...]
Pictures are <state>-<phone|laptop>-<light|dark>.png, taken by HALO's own picture run on a made-up creator. A later before folder wins."""
import json, subprocess, sys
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


def main():
    after, befores = Path(sys.argv[1]), [Path(p) for p in sys.argv[2:]]
    data, jobs = stages(), []
    img = PAGE / 'img'
    img.mkdir(exist_ok=True)
    for old in img.glob('*.webp'):
        old.unlink()
    for stage in data:
        for step in stage['steps']:
            for size in WIDTH:
                for mode in ('dark', 'light'):
                    name = f"{step['id']}-{size}-{mode}"
                    sources = {'a': after / f'{name}.png', 'b': next((b / f'{name}.png' for b in reversed(befores) if (b / f'{name}.png').exists()), None)}
                    for kind, src in sources.items():
                        if src is None or not src.exists():
                            continue
                        step['has'].append(f'{kind}-{size}-{mode}')
                        jobs.append((src, img / f"{step['id']}-{kind}-{size}-{mode}.webp", WIDTH[size]))
        for step in stage['steps']:
            if not any(h.startswith('a-') for h in step['has']):
                print('no new picture:', step['id'])
        stage['steps'] = [s for s in stage['steps'] if any(h.startswith('a-') for h in s['has'])]

    def convert(job):
        src, dst, width = job
        subprocess.run(['magick', str(src), '-strip', '-resize', f'{width}x>', '-quality', '76', str(dst)], check=True)

    with ThreadPoolExecutor(6) as pool:
        list(pool.map(convert, jobs))
    page = (HERE / 'page.html').read_text().replace('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    (PAGE / 'index.html').write_text(page)
    total = sum(f.stat().st_size for f in img.glob('*.webp'))
    print(len(jobs), 'pictures,', total // 1024, 'KB,', sum(len(s['steps']) for s in data), 'screens')


main()
