#!/usr/bin/env python3
"""Solve + certify one (8,6) e-class: encoding = krenn_case base (C1-C4) + fibre (C6) + exceptional-pair slice
tops (C5).  Solve with CaDiCaL 1.9.5 (pysat) logging a DRAT proof; on UNSAT write CNF + DRAT, check with
drat-trim (optionally emit LRAT and check with lrat-check), record sha256 hashes and sizes, delete big files.
If the static instance is SAT, fall back to the CEGAR loop of krenn_case.run (no certificate in that branch).

Usage: python3 src/cert_case.py <idx> [<idx> ...] [--keep] [--lrat] [--outdir DIR]
Default DIR is <repo>/certs.  The record for each class goes to DIR/caseNNN.result.json and replaces any line
with the same idx in DIR/summary.txt.  drat-trim and lrat-check are taken from <repo>/tools/ (override with
the TOOLS environment variable)."""
import sys, os, json, time, hashlib, subprocess, fcntl
from pysat.solvers import Solver
import emaps, krenn_case as KC, fibre

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TOOLS = os.environ.get('TOOLS', os.path.join(ROOT, 'tools'))
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def build(e):
    enc = KC.Case(8, 6, e); enc.base_case(); fibre.add_fibre(enc)
    for u in range(8):
        v = e[u]
        for c in range(6):
            for i in range(6):
                for j in range(6):
                    col = [c] * 8; col[u] = i; col[v] = j
                    enc.add_top(col)
    return enc

def main(idx, lrat=False, keep=False, outdir=None):
    outdir = outdir or os.path.join(ROOT, 'certs')
    out = f'{outdir}/case{idx:03d}'
    os.makedirs(outdir, exist_ok=True)
    if os.path.exists(out + '.result.json'):
        return
    e = emaps.realise(emaps.digraphs(8)[idx])
    t0 = time.time()
    enc = build(e)
    s = Solver(name='cd195', with_proof=True, bootstrap_with=enc.clauses)
    sat = s.solve()
    tsolve = time.time() - t0
    rec = dict(idx=idx, e=e, vars=enc.top, clauses=len(enc.clauses), tops=len(enc.top_added), solve_s=round(tsolve, 1))
    if sat:
        s.delete()
        info = KC.run(e, tlimit=2400, out=out + '.cegar', verbose=False)
        rec.update(result='STATIC-SAT, CEGAR:' + info['result'], cegar=info)
    else:
        proof = s.get_proof(); s.delete()
        with open(out + '.cnf', 'w') as f:
            f.write(f'p cnf {enc.top} {len(enc.clauses)}\n')
            for cl in enc.clauses:
                f.write(' '.join(map(str, cl)) + ' 0\n')
        with open(out + '.drat', 'w') as f:
            f.write('\n'.join(proof) + '\n')
        del proof
        rec.update(cnf_sha=sha(out + '.cnf'), drat_sha=sha(out + '.drat'), drat_bytes=os.path.getsize(out + '.drat'))
        t1 = time.time()
        args = [f'{TOOLS}/drat-trim', out + '.cnf', out + '.drat', '-t', '50000'] + (['-L', out + '.lrat'] if lrat else [])
        r = subprocess.run(args, capture_output=True, text=True)
        txt = r.stdout + r.stderr
        rec['drat_trim'] = 'VERIFIED' if '\ns VERIFIED' in '\n' + txt else 'NOT VERIFIED'
        rec['drat_trim_lines'] = [l for l in txt.splitlines() if 'core' in l or 'VERIFIED' in l or 'RAT' in l]
        rec['drat_trim_s'] = round(time.time() - t1, 1)
        if lrat and os.path.exists(out + '.lrat'):
            rec['lrat_sha'] = sha(out + '.lrat')
            r2 = subprocess.run([f'{TOOLS}/lrat-check', out + '.cnf', out + '.lrat'], capture_output=True, text=True)
            rec['lrat_check'] = 'VERIFIED' if 'c VERIFIED' in r2.stdout + r2.stderr and 'NOT VERIFIED' not in r2.stdout + r2.stderr else 'NOT VERIFIED'
        rec['result'] = 'UNSAT'
        if not keep:
            for ext in ('.cnf', '.drat', '.lrat'):
                if os.path.exists(out + ext):
                    os.remove(out + ext)
    rec['total_s'] = round(time.time() - t0, 1)
    json.dump(rec, open(out + '.result.json', 'w'))
    summ = f'{outdir}/summary.txt'
    with open(summ, 'a+') as f:          # lock: parallel workers (run_certs.py) share this file
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        lines = [l for l in f if l.strip() and json.loads(l)['idx'] != idx]
        lines.append(json.dumps({k: rec[k] for k in rec if k not in ('drat_trim_lines', 'cegar')}) + '\n')
        f.seek(0); f.truncate(); f.writelines(lines)

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('idx', type=int, nargs='+', help='index into emaps.digraphs(8), 0..290')
    ap.add_argument('--keep', action='store_true', help='keep CNF/DRAT/LRAT files')
    ap.add_argument('--lrat', action='store_true', help='also emit LRAT with drat-trim and check it with lrat-check')
    ap.add_argument('--outdir', default=None)
    a = ap.parse_args()
    for i in a.idx:
        main(i, lrat=a.lrat, keep=a.keep, outdir=a.outdir)
