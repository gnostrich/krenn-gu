#!/usr/bin/env python3
"""Support-relaxation (n6-d4 style) SAT attack on the Krenn-Gu EqSystemN, with CEGAR.

Boolean variable x[u,v,a,b] (u<v) <=> W(mkEdge u v a b) != 0   (corpus orientation: u<v,
a = colour of u, b = colour of v).

Sound consequences of EqSystemN N D W over an integral domain K (see method.md):
  (MONO)   for every constant colouring c: some perfect matching has all its edge weights nonzero.
  (NOUNIQ) for every non-constant colouring: the number of fully supported matchings is != 1.
  (FULL)   [KitaKen1 exists_fullColumnAt_domain, kernel-checked, any domain, N>=?]:
           for every root r and colour c there is a neighbour u != r such that in the D x D slice
           (rootColour, nbrColour) -> W_{r,u}, column c is nonzero and every other column is zero.
  (SYM)    WLOG (vertex relabelling fixing 0; anchors at a root are injective) the anchor of colour c
           at root 0 is vertex c+1  (requires D <= N-1).
If the CNF is UNSAT, no W exists over any integral domain.  If SAT, the relaxation is inconclusive.

NOUNIQ is added lazily (CEGAR): solve, scan all D^N colourings against the model, add the violated ones.
"""
import itertools, sys, time, json, argparse
import numpy as np
from pysat.solvers import Solver


def perfect_matchings(vs):
    if not vs:
        yield []
        return
    a = vs[0]
    for i in range(1, len(vs)):
        b = vs[i]
        rest = vs[1:i] + vs[i + 1:]
        for m in perfect_matchings(rest):
            yield [(a, b)] + m


class Enc:
    def __init__(self, N, D, sym=True, full=True, full_roots=None, compact=False):
        self.compact = compact
        self.N, self.D = N, D
        self.edges = [(u, v) for u in range(N) for v in range(u + 1, N)]
        self.eidx = {e: i for i, e in enumerate(self.edges)}
        self.matchings = list(perfect_matchings(list(range(N))))
        self.nx = len(self.edges) * D * D
        self.top = self.nx
        self.clauses = []
        self.labels = []
        self.sym, self.full = sym, full
        self.full_roots = list(range(N)) if full_roots is None else full_roots
        self.pvars = {}

    def x(self, u, v, a, b):  # 1-based DIMACS var
        if u > v:
            u, v, a, b = v, u, b, a
        return self.eidx[(u, v)] * self.D * self.D + a * self.D + b + 1

    def new(self):
        self.top += 1
        return self.top

    def add(self, cl):
        self.clauses.append(cl)
        return cl

    def full_at(self, r, c, u, sel):
        g = [] if sel is None else [-sel]
        out = [self.add(g + [self.x(r, u, a, c) for a in range(self.D)])]
        for a in range(self.D):
            for b in range(self.D):
                if b != c:
                    out.append(self.add(g + [-self.x(r, u, a, b)]))
        return out

    def base(self):
        N, D = self.N, self.D
        if self.full:
            for r in self.full_roots:
                for c in range(D):
                    if self.sym and r == 0 and D <= N - 1:
                        self.full_at(0, c, c + 1, None)
                    else:
                        sels = []
                        for u in range(N):
                            if u != r:
                                s = self.new(); sels.append(s)
                                self.full_at(r, c, u, s)
                        self.add(sels)
                    self.labels.append(('full', r, c))
        for c in range(D):
            self.coloring((c,) * N, mono=True)

    def coloring(self, col, mono):
        ps = []
        for m in self.matchings:
            p = self.new(); ps.append(p)
            ins = [self.x(u, v, col[u], col[v]) for (u, v) in m]
            for i in ins:
                self.add([-p, i])
            self.add([p] + [-i for i in ins])
        if mono:
            self.add(ps)
        elif not self.compact:
            for k, p in enumerate(ps):
                self.add([-p] + ps[:k] + ps[k + 1:])
        else:
            # "not exactly one": p_k -> (some p_j, j<k) or (some p_j, j>k), via prefix/suffix-or chains
            n = len(ps)
            pre = [None] * n; suf = [None] * n
            for k in range(1, n):          # pre[k] -> OR_{j<k} p_j
                pre[k] = self.new()
                self.add([-pre[k], ps[k - 1]] + ([pre[k - 1]] if pre[k - 1] else []))
            for k in range(n - 2, -1, -1):  # suf[k] -> OR_{j>k} p_j
                suf[k] = self.new()
                self.add([-suf[k], ps[k + 1]] + ([suf[k + 1]] if suf[k + 1] else []))
            for k in range(n):
                self.add([-ps[k]] + [q for q in (pre[k], suf[k]) if q])
        self.labels.append(('mono' if mono else 'nonmono', list(col)))
        self.pvars[tuple(col)] = ps
        return ps


class Checker:
    """Vectorised scan of all colourings: number of fully supported matchings."""
    def __init__(self, enc):
        N, D = enc.N, enc.D
        self.enc = enc
        self.cols = np.array(list(itertools.product(range(D), repeat=N)), dtype=np.int64)
        self.nonconst = ~(self.cols == self.cols[:, :1]).all(axis=1)

    def counts(self, S):  # S: array [E, D, D] bool
        enc = self.enc
        cnt = np.zeros(len(self.cols), dtype=np.int32)
        for m in enc.matchings:
            t = np.ones(len(self.cols), dtype=bool)
            for (u, v) in m:
                t &= S[enc.eidx[(u, v)], self.cols[:, u], self.cols[:, v]]
            cnt += t
        return cnt


def model_support(enc, model):
    mv = set(l for l in model if l > 0)
    S = np.zeros((len(enc.edges), enc.D, enc.D), dtype=bool)
    for ei in range(len(enc.edges)):
        for a in range(enc.D):
            for b in range(enc.D):
                S[ei, a, b] = (ei * enc.D * enc.D + a * enc.D + b + 1) in mv
    return S


def run(N, D, sym=True, full=True, batch=64, maxit=100000, tlimit=1800, solver='cd195', out=None, seed=0, binom=False, compact=False, preload=0):
    t0 = time.time()
    enc = Enc(N, D, sym=sym, full=full, compact=compact)
    enc.base()
    chk = Checker(enc)
    if preload:
        for i in np.nonzero(chk.nonconst)[0]:
            cl = chk.cols[i].tolist()
            if (preload > 0 and len(set(cl)) <= preload) or (preload < 0 and max(cl.count(c) for c in set(cl)) >= -preload):
                enc.coloring(tuple(int(c) for c in chk.cols[i]), mono=False)
        print(f'preloaded colourings with <= {preload} colours: {sum(1 for l in enc.labels if l[0]=="nonmono")}', flush=True)
    s = Solver(name=solver, bootstrap_with=enc.clauses)
    nadded = len(enc.clauses)
    rng = np.random.default_rng(seed)
    it = 0
    nbin = 0
    while True:
        it += 1
        sat = s.solve()
        if not sat:
            res = 'UNSAT'
            break
        S = model_support(enc, s.get_model())
        cnt = chk.counts(S)
        bad = np.nonzero((cnt == 1) & chk.nonconst)[0]
        if len(bad) == 0:
            if not binom:
                res = 'SAT'
                break
            import binomial
            rows = binomial.binomial_rows(enc, chk, S, cnt)
            nv = binomial.find_obstruction(rows)
            if nv is None:
                res = 'SAT'
                break
            nbin += 1
            blk = []
            for k, c in enumerate(nv):
                if c == 0:
                    continue
                ci = rows[k][2]
                col = tuple(int(q) for q in chk.cols[ci])
                if col not in enc.pvars:
                    enc.coloring(col, mono=not bool(chk.nonconst[ci]))
                ps = enc.pvars[col]
                supp = [j for j, m in enumerate(enc.matchings)
                        if all(S[enc.eidx[(u, v)], col[u], col[v]] for (u, v) in m)]
                blk += [-ps[j] for j in supp] + [ps[j] for j in range(len(ps)) if j not in supp]
            enc.add(blk)
            enc.labels.append(('binomial', [rows[k][2] for k, c in enumerate(nv) if c], sum(1 for c in nv if c)))
            for cl in enc.clauses[nadded:]:
                s.add_clause(cl)
            nadded = len(enc.clauses)
            print(f'[{N},{D}] it={it} binomial block #{nbin} (|n|={sum(1 for c in nv if c)}, rows={len(rows)})', flush=True)
            continue
        pick = bad if len(bad) <= batch else rng.choice(bad, batch, replace=False)
        for i in pick:
            enc.coloring(tuple(int(c) for c in chk.cols[i]), mono=False)
        for cl in enc.clauses[nadded:]:
            s.add_clause(cl)
        nadded = len(enc.clauses)
        if it % 10 == 0:
            print(f'[{N},{D}] it={it} nonmono={sum(1 for l in enc.labels if l[0]=="nonmono")} '
                  f'bad={len(bad)} supp={int(S.sum())} vars={enc.top} cls={len(enc.clauses)} t={time.time()-t0:.0f}s',
                  flush=True)
        if it >= maxit or time.time() - t0 > tlimit:
            res = 'TIMEOUT'
            break
    info = dict(N=N, D=D, sym=sym, full=full, compact=compact, result=res, iterations=it, vars=enc.top,
                clauses=len(enc.clauses), nonmono=sum(1 for l in enc.labels if l[0] == 'nonmono'),
                seconds=round(time.time() - t0, 1), binomial_blocks=nbin)
    print(json.dumps(info), flush=True)
    if out:
        with open(out + '.cnf', 'w') as f:
            f.write(f'p cnf {enc.top} {len(enc.clauses)}\n')
            for cl in enc.clauses:
                f.write(' '.join(map(str, cl)) + ' 0\n')
        with open(out + '.labels.json', 'w') as f:
            json.dump(dict(info=info, labels=enc.labels), f)
        if res == 'SAT':
            np.save(out + '.support.npy', S)
    return res, enc, (S if res == 'SAT' else None)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('N', type=int); ap.add_argument('D', type=int)
    ap.add_argument('--nosym', action='store_true'); ap.add_argument('--nofull', action='store_true')
    ap.add_argument('--batch', type=int, default=64); ap.add_argument('--tlimit', type=float, default=1800)
    ap.add_argument('--out', default=None); ap.add_argument('--seed', type=int, default=0); ap.add_argument('--binom', action='store_true'); ap.add_argument('--compact', action='store_true'); ap.add_argument('--preload', type=int, default=0)
    a = ap.parse_args()
    run(a.N, a.D, sym=not a.nosym, full=not a.nofull, batch=a.batch, tlimit=a.tlimit, out=a.out, seed=a.seed, binom=a.binom, compact=a.compact, preload=a.preload)
