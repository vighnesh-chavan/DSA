"""Authoring check for scenes.

  python3 src/check.py a_a            lint every lesson in the group
  python3 src/check.py a_a 1 206      lint chosen lessons and print their storyboards
  python3 src/check.py all            lint everything (summary only)
"""
import importlib, json, pathlib, sys, traceback
import scene as sc
from lessons import LESSONS
from study_examples import apply_examples
ROOT = pathlib.Path(__file__).parent
group, ids = sys.argv[1], [int(x) for x in sys.argv[2:]]
roadmap = json.loads((ROOT / 'roadmap.json').read_text())
apply_examples(LESSONS)
for f in sorted((ROOT / 'scenes').glob('?_?.py')):
    if group in ('all', f.stem): importlib.import_module('scenes.' + f.stem)
apply_examples(LESSONS, sc.EXAMPLES)
errors = warnings = missing = 0
for r in roadmap:
    if group != 'all' and f"{r['sheet'][0]}_{r['group'][-1]}".lower() != group: continue
    id = r['id']
    if ids and id not in ids: continue
    for kind in ('brute', 'fast'):
        name = f'{id} {kind} · {r["title"]}'
        if (id, kind) not in sc.SCENES: missing += 1; print('MISSING', name); continue
        L = LESSONS[id]
        gone = []
        try: data = sc.frames(id, kind, L[kind], L['args'], L['expected'], audit=gone)
        except Exception as ex:
            errors += 1; tb = traceback.extract_tb(ex.__traceback__); at = [t for t in tb if 'scenes' in t.filename]
            print('ERROR  ', name, '|', type(ex).__name__, ex, '|', f'{pathlib.Path(at[-1].filename).name}:{at[-1].lineno}' if at else ''); continue
        found = sc.lint(id, kind, data)
        for i, runs, text in gone:
            if not text: found.append(('E', f'frame {i}: {len(runs)} loop passes ran before it and are neither drawn nor mentioned: ' + '; '.join(f'{a[:34]} {b}' for a, b in runs[:4]) + (' ...' if len(runs) > 4 else '')))
        errors += sum(a == 'E' for a, _ in found); warnings += sum(a == 'W' for a, _ in found)
        if group != 'all' or found: print('ok     ' if not found else 'CHECK  ', name, f'· {len(data["frames"])} frames')
        for a, t in found[:8]: print('   ', 'ERROR' if a == 'E' else 'warn ', t)
        if ids:
            print('    input:', json.dumps(L['args'], ensure_ascii=False)[:200])
            raw = {i: runs for i, runs, _ in gone}
            for k, why in sc.SCENES[id, kind]['routine'].items(): print(f'    routine: {k} — {why}')
            for i, f in enumerate(data['frames']):
                if f.get('gap'): print(f'       (not drawn) {f["gap"]}   <- ' + '; '.join(f'{b}' for a, b in raw.get(i, [])[:12]))
                print(f'    {i:>2} [{f.get("tone", "-")[:4]:<4}|{f.get("plan", "-")}] {f["title"]}  «{f.get("calc", "")}»  {f["say"]}' + ('   {' + ', '.join(f'{a}={b}' for a, b, _ in f['facts']) + '}' if f.get('facts') else ''))
print(f'{errors} errors, {warnings} warnings, {missing} missing')
sys.exit(1 if errors else 0)
