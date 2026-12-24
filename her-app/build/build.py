"""Builds the flow map page: python3 -I build.py <map.json> [--new <folder>[,<newer first>]] [--before <folder>[,<newer first>]]
map.json is the public part of the map: stages, screens and paths, and nothing else. It is made where the app is made.
Pictures are <screen>-<phone|laptop>-<dark|light>.png, taken of a made-up creator. Without folders, the pictures already here are used."""
import argparse, hashlib, json, subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGE = HERE.parent
WIDTH = {'phone': 390, 'laptop': 1200}
VIEWS = [(size, mode) for size in WIDTH for mode in ('dark', 'light')]


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument('map', type=Path)
    ask.add_argument('--new', default='')
    ask.add_argument('--before', default='')
    said = ask.parse_args()
    data, img, jobs = json.loads(said.map.read_text()), PAGE / 'img', []
    ids = {s['id'] for g in data for s in g['steps']}
    for kind, folders in (('a', said.new), ('b', said.before)):
        for step in sorted(ids) if folders else ():
            for size, mode in VIEWS:
                src = next((p for p in (Path(f) / f'{step}-{size}-{mode}.png' for f in folders.split(',')) if p.exists()), None)
                if src:
                    jobs.append((src, img / f'{step}-{kind}-{size}-{mode}.webp', WIDTH[size]))

    # This note, beside the repo and never in it, says what each picture was made from: the same file is not made twice.
    came = PAGE.parents[1] / 'her-app-pictures-from.json'
    was = json.loads(came.read_text()) if came.exists() else {}
    now = {dst.name: hashlib.sha256(src.read_bytes()).hexdigest()[:16] for src, dst, _ in jobs}
    todo = [j for j in jobs if not j[1].exists() or was.get(j[1].name) != now[j[1].name]]

    def convert(job):
        src, dst, width = job
        subprocess.run(['magick', str(src), '-strip', '-resize', f'{width}x>', '-quality', '76', str(dst)], check=True)

    with ThreadPoolExecutor(6) as pool:
        list(pool.map(convert, todo))
    if jobs:
        came.write_text(json.dumps({**was, **now}, separators=(',', ':')))

    here = {f.stem for f in img.glob('*.webp')}
    for g in data:
        for s in g['steps']:
            s['has'] = [f'{kind}-{size}-{mode}' for size, mode in VIEWS for kind in 'ab' if f"{s['id']}-{kind}-{size}-{mode}" in here]
    for name in sorted(n for n in here if not any(n.startswith(f'{i}-{k}-') for i in ids for k in 'ab')):
        print('a picture of no screen on the map:', name)
    bare = [s['id'] for g in data for s in g['steps'] if not any(h.startswith('a-') for h in s['has'])]
    if bare:
        raise SystemExit(f'no picture of {bare}')
    page = (HERE / 'page.html').read_text().replace('/*DATA*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    (PAGE / 'index.html').write_text(page)
    print(len(todo), 'made anew of', len(jobs), 'pictures;', len(ids), 'screens')


main()
