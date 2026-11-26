#!/usr/bin/env python3
"""Compile certs/summary.txt into certs/table.md and check coverage of all 291 e-classes."""
import json, collections, os
import emaps
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
dgs = emaps.digraphs(8)
recs = {}
for line in open('certs/summary.txt'):
    r = json.loads(line); recs[r['idx']] = r
missing = [i for i in range(len(dgs)) if i not in recs]
status = collections.Counter(r['result'] + ('/' + r.get('drat_trim', '-')) for r in recs.values())
lrat = [i for i, r in recs.items() if r.get('lrat_check') == 'VERIFIED']
with open('certs/table.md', 'w') as f:
    f.write('| idx | e | vars | clauses | tops | result | drat-trim | lrat-check | CNF sha256 | DRAT sha256 | DRAT bytes |\n|---|---|---|---|---|---|---|---|---|---|---|\n')
    for i in sorted(recs):
        r = recs[i]
        f.write(f"| {i} | {r['e']} | {r['vars']} | {r['clauses']} | {r['tops']} | {r['result']} | {r.get('drat_trim','-')} | {r.get('lrat_check','-')} | {r.get('cnf_sha','-')} | {r.get('drat_sha','-')} | {r.get('drat_bytes','-')} |\n")
print(f'classes {len(dgs)}, done {len(recs)}, missing {len(missing)}; status {dict(status)}; lrat-checked {len(lrat)}')
print('total CPU-ish seconds', round(sum(r.get('total_s', 0) for r in recs.values())))
if missing: print('missing:', missing[:40], '...' if len(missing) > 40 else '')
