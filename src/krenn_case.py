#!/usr/bin/env python3
"""(8,6) exception-map case split: hierarchical relaxation with the exception map e fixed.

Soundness (see method.md section 8): FULL gives, for every root r and colour c, a neighbour with a full
column c; distinct colours need distinct neighbours, so for D = N-2 a choice of anchors is a bijection
a_r : colours -> V \\ {r, e(r)} for a unique e(r).  Fix one such choice for a solution; relabel vertices
so that e is the canonical representative of its isomorphism class (vertex relabelling preserves
EqSystemN), then permute colours so that a_0(c) = c-th element of sorted(V \\ {0, e(0)}) (colour
permutations preserve EqSystemN and do not change e).  Encoded exactly:
    sel[r,c,u] (u in V\\{r,e(r)}): bijection colours <-> V\\{r,e(r)};
    sel[r,c,u] -> column c of W_{ru} (r-side rows) nonzero, all other columns zero.
Plus the hierarchical constraints of krenn_hier (all valid over any integral domain).
"""
import sys, json, time, argparse
import numpy as np
from pysat.solvers import Solver
import krenn_sat as K
import krenn_hier as H
import emaps
import fibre


class Case(H.Hier):
    def __init__(self, N, D, e):
        super().__init__(N, D, sym=False, full=False)
        self.e = e

    def base_case(self, colour_sym=True):
        N, D, e = self.N, self.D, self.e
        self.sel = {}
        for r in range(N):
            U = [u for u in range(N) if u != r and u != e[r]]
            assert len(U) == D
            for c in range(D):
                for u in U:
                    self.sel[(r, c, u)] = self.new()
            for c in range(D):  # exactly one u per colour
                vs = [self.sel[(r, c, u)] for u in U]
                self.add(vs)
                for i in range(len(vs)):
                    for j in range(i + 1, len(vs)):
                        self.add([-vs[i], -vs[j]])
            for u in U:  # exactly one colour per u
                vs = [self.sel[(r, c, u)] for c in range(D)]
                self.add(vs)
                for i in range(len(vs)):
                    for j in range(i + 1, len(vs)):
                        self.add([-vs[i], -vs[j]])
            for c in range(D):
                for u in U:
                    self.full_at(r, c, u, self.sel[(r, c, u)])
        if colour_sym:
            U0 = [u for u in range(N) if u != 0 and u != e[0]]
            for c, u in enumerate(U0):
                self.add([self.sel[(0, c, u)]])
        for c in range(D):
            self.add_top((c,) * N)


def run(e, tlimit=1200, batch=256, seed=0, preload_slices=True, out=None, verbose=True, use_fibre=True):
    N, D = len(e), len(e) - 2
    t0 = time.time()
    enc = Case(N, D, e)
    enc.base_case()
    if use_fibre:
        nf = fibre.add_fibre(enc)
        if verbose:
            print(f'fibre block: {nf} clauses', flush=True)
    chk = H.HChecker(enc)
    if preload_slices:
        # slice colourings at the exceptional pairs: all vertices but u, e(u) coloured c
        for u in range(N):
            v = e[u]
            for c in range(D):
                for i in range(D):
                    for j in range(D):
                        col = [c] * N; col[u] = i; col[v] = j
                        enc.add_top(col)
    s = Solver(name='cd195', bootstrap_with=enc.clauses)
    nadded = len(enc.clauses)
    rng = np.random.default_rng(seed)
    it = 0
    while True:
        it += 1
        if not s.solve():
            res = 'UNSAT'; break
        model = s.get_model()
        ms = set(l for l in model if l > 0)
        S = K.model_support(enc, model)
        bad = chk.violations(S, ms)
        bad = [i for i in bad if tuple(int(c) for c in chk.cols[i]) not in enc.top_added]
        if not bad:
            res = 'SAT'; break
        if len(bad) > batch:
            nd = np.array([len(set(chk.cols[i].tolist())) for i in bad])
            pick = [bad[k] for k in np.argsort(nd + rng.random(len(bad)))[:batch]]
        else:
            pick = bad
        for i in pick:
            enc.add_top(chk.cols[i])
        for cl in enc.clauses[nadded:]:
            s.add_clause(cl)
        nadded = len(enc.clauses)
        if verbose:
            print(f'it={it} tops={len(enc.top_added)} bad={len(bad)} supp={int(S.sum())} cls={len(enc.clauses)} '
                  f't={time.time()-t0:.0f}s', flush=True)
        if time.time() - t0 > tlimit:
            res = 'TIMEOUT'; break
    info = dict(e=e, result=res, iterations=it, vars=enc.top, clauses=len(enc.clauses),
                tops=len(enc.top_added), seconds=round(time.time() - t0, 1))
    if out:
        if res == 'UNSAT':
            with open(out + '.cnf', 'w') as f:
                f.write(f'p cnf {enc.top} {len(enc.clauses)}\n')
                for cl in enc.clauses:
                    f.write(' '.join(map(str, cl)) + ' 0\n')
        if res == 'SAT':
            np.save(out + '.support.npy', S)
        with open(out + '.json', 'w') as f:
            json.dump(dict(info=info, tops=sorted(enc.top_added)), f)
    print(json.dumps(info), flush=True)
    return info


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('idx', type=int, help='index into emaps.digraphs(8)')
    ap.add_argument('--tlimit', type=float, default=1200)
    ap.add_argument('--batch', type=int, default=256)
    ap.add_argument('--noslices', action='store_true')
    ap.add_argument('--outdir', default='cases'); ap.add_argument('--nofibre', action='store_true')
    a = ap.parse_args()
    dgs = emaps.digraphs(8)
    e = emaps.realise(dgs[a.idx])
    run(e, tlimit=a.tlimit, batch=a.batch, preload_slices=not a.noslices, out=f'{a.outdir}/case{a.idx:03d}', use_fibre=not a.nofibre)
