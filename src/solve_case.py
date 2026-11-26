#!/usr/bin/env python3
"""Solve-only sweep for one e-class (no proof logging): static instance (C1-C6 as in cert_case.build);
if static SAT, run the CEGAR loop of krenn_case to decide the relaxation."""
import sys, os, json, time
from pysat.solvers import Solver
import emaps, krenn_case as KC
from cert_case import build
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root
def main(idx):
    os.makedirs(f'{HERE}/solves', exist_ok=True)
    out = f'{HERE}/solves/case{idx:03d}'
    if os.path.exists(out + '.json'): return
    e = emaps.realise(emaps.digraphs(8)[idx]); t0 = time.time()
    enc = build(e)
    s = Solver(name='cd195', bootstrap_with=enc.clauses); sat = s.solve(); s.delete()
    rec = dict(idx=idx, e=e, clauses=len(enc.clauses), static='SAT' if sat else 'UNSAT', solve_s=round(time.time() - t0, 1))
    if sat:
        info = KC.run(e, tlimit=3600, out=out + '.cegar', verbose=True)
        rec['cegar'] = info['result']; rec['cegar_info'] = info
    rec['result'] = rec.get('cegar', rec['static'])
    json.dump(rec, open(out + '.json', 'w'))
    with open(f'{HERE}/solves/summary.txt', 'a') as f:
        f.write(json.dumps({k: v for k, v in rec.items() if k != 'cegar_info'}) + '\n')
if __name__ == '__main__':
    for a in sys.argv[1:]: main(int(a))
