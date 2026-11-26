#!/usr/bin/env python3
"""Mutation test 2: random supports with mixed single/multi-cell edges, realised numerically by complex LM.
For each realised support check (a) all constraint families accept it, and (b) whether it exercises the
critical situation: an all-single-cell matching M with non-constant iota_M whose fibre partners M' all
use at least one multi-cell edge (so a fibre encoding that ignored multi-cell edges would wrongly reject)."""
import itertools, numpy as np, sys
import krenn_sat as K, realise
from mutation_test import check

def critical(N, D, S, e):
    single = {ei: S[ei].sum() == 1 for ei in range(len(e.edges))}
    hits = 0
    for M in e.matchings:
        if not all(single[e.eidx[ed]] for ed in M): continue
        iota = {}
        for (u, v) in M:
            a, b = map(int, np.argwhere(S[e.eidx[(u, v)]])[0]); iota[u] = a; iota[v] = b
        if len(set(iota.values())) == 1: continue
        partners = [M2 for M2 in e.matchings if M2 != M and all(S[e.eidx[ed], iota[ed[0]], iota[ed[1]]] for ed in M2)]
        if partners and all(any(not single[e.eidx[ed]] for ed in M2) for M2 in partners): hits += 1
    return hits

rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 0)
N, D = int(sys.argv[1]), int(sys.argv[2]); full = D >= 3
e = K.Enc(N, D); found = crit = 0
for trial in range(int(sys.argv[4]) if len(sys.argv) > 4 else 4000):
    S = np.zeros((len(e.edges), D, D), bool)
    for ei in range(len(e.edges)):
        k = rng.choice([0, 1, 1, 1, 2, 2, 3])
        for idx in rng.choice(D * D, k, replace=False): S[ei, idx // D, idx % D] = True
    for c in range(D):  # make MONO possible: plant a random perfect matching of (c,c) cells
        M = e.matchings[rng.integers(len(e.matchings))]
        for (u, v) in M: S[e.eidx[(u, v)], c, c] = True
    cells, tc, te, rhs = realise.system(N, D, S)
    if len(rhs) == 0: continue
    n = len(cells); ok = False
    for st in range(3):
        z, res = realise.lm(tc, te, rhs, n, rng.normal(size=n) + 1j * rng.normal(size=n), iters=150)
        if res < 1e-10 and np.min(np.abs(z)) > 1e-3: ok = True; break
    if not ok: continue
    found += 1; c = critical(N, D, S, e); crit += c > 0
    acc = check(N, D, S, full)
    print(f'({N},{D}) trial {trial}: realised support {int(S.sum())} cells, critical single-cell matchings {c}, accepted {acc}', flush=True)
    assert acc, 'SOUNDNESS BUG'
    if found >= 15 and crit >= 3: break
print(f'realised {found}, with critical situation {crit}')
