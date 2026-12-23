#!/usr/bin/env python3
"""Refreshes data/ from a checkout of the Rep app: python3 sync.py ../Rep"""
import json, re, shutil, sys
from pathlib import Path
app = Path(sys.argv[1]); data = Path(__file__).parent / 'data'
seed = (app / 'app/src/main/java/app/rep/data/Seed.kt').read_text()
out = {
    'meta': {m[0]: m[1:] for m in re.findall(r'"(\w+)" to Meta\("([^"]+)", "([^"]+)", "([^"]+)"\)', seed)},
    'swaps': {k: re.findall(r'"(\w+)"', v) for k, v in re.findall(r'"(\w+)" to listOf\(([^)]*)\)', seed)},
    'days': re.findall(r'PlanDay\((\d), \d, "([^"]+)", "(\w+)", "([^"]+)", \d\)', seed),
    'program': {d: [[a, *map(int, r)] for a, *r in re.findall(r'listOf\("(\w+)", (\d+), (\d+), (\d+), (\d+)\)', body)]
                for d, body in re.findall(r'(\d)L to listOf\((.*?)\n        \)', seed, re.S)},
}
assert len(out['meta']) == 31 and len(out['program']) == 6, 'Seed.kt changed shape'
(data / 'program.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
shutil.copy(app / 'data/exercises.json', data / 'exercises.json')
print('synced', len(out['meta']), 'exercises')
