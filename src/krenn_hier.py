#!/usr/bin/env python3
"""Hierarchical ("shared sub-hafnian") support relaxation of EqSystemN, with CEGAR.

For a vertex set S (|S| even) and a colouring k of S let  H(S,k) = sum over perfect matchings of S of the
product of W(a,b,k a,k b).  For EVERY w in S (Laplace expansion of the hafnian along w):
        H(S,k) = sum_{y in S\\w} W(w,y,k w,k y) * H(S\\{w,y}, k)                        (*)
and H(V,iota) = [iota constant]  (EqSystemN).  Over an integral domain a summand is nonzero iff
W(w,y,..) != 0 and H(S\\{w,y},k) != 0.  Introduce Booleans z(S,k) := [H(S,k) != 0] (z(V,iota) is known),
t(S,k,{a,b}) := [W(a,b,..) H(S\\{a,b},k) != 0] = x_ab AND z(S\\{a,b},k).  Sound consequences of (*):
    z(S,k) = 1  ->  some t(S,k,{w,y}) (y in S\\w) is 1                (a nonzero sum has a nonzero summand)
    z(S,k) = 0  ->  NOT exactly one t(S,k,{w,y}) (y in S\\w) is 1     (a zero sum is not one nonzero summand)
for every w in S.  The SAME z(S',k') is shared by every expansion that reaches it.  This strictly
strengthens NOUNIQ (which only counts fully supported matchings) and contains the support shadow of the
n10-d8 "slice equation"  M(i,j) s_c + A_c(i) R_c(j) = [i=j=c]  (s_c, R_c(j) are shared z's).
Together with FULL (+SYM) from krenn_sat.Enc.  UNSAT => no solution over any integral domain.
Top-level colourings are added lazily (CEGAR); all sub-values they mention are encoded with them.
"""
import itertools, sys, time, json, argparse
import numpy as np
from pysat.solvers import Solver
import krenn_sat as K


class Hier(K.Enc):
    def __init__(self, N, D, sym=True, full=True):
        super().__init__(N, D, sym=sym, full=full)
        self.z = {}        # (mask, colours-tuple) -> var  (|S| >= 4, proper subsets)
        self.top_added = set()

    def zvar(self, verts, col):
        """verts: sorted tuple of vertices, col: dict v->colour. Returns var or True (empty set)."""
        if len(verts) == 0:
            return True
        if len(verts) == 2:
            a, b = verts
            return self.x(a, b, col[a], col[b])
        key = (verts, tuple(col[v] for v in verts))
        if key in self.z:
            return self.z[key]
        zv = self.new()
        self.z[key] = zv
        self.expansion(verts, col, zv)
        return zv

    def term(self, a, b, sub, col):
        xa = self.x(a, b, col[a], col[b])
        zs = self.zvar(sub, col)
        if zs is True:
            return xa
        t = self.new()
        self.add([-t, xa]); self.add([-t, zs]); self.add([t, -xa, -zs])
        return t

    def expansion(self, verts, col, zv):
        """zv: var, or ('const', 0/1) for the top level."""
        tv = {}
        for a, b in itertools.combinations(verts, 2):
            sub = tuple(v for v in verts if v != a and v != b)
            tv[(a, b)] = self.term(a, b, sub, col)
        for w in verts:
            G = [tv[(min(w, y), max(w, y))] for y in verts if y != w]
            if isinstance(zv, tuple):
                if zv[1] == 1:
                    self.add(G)
                else:
                    for k, t in enumerate(G):
                        self.add([-t] + G[:k] + G[k + 1:])
            else:
                self.add([-zv] + G)
                for k, t in enumerate(G):
                    self.add([zv, -t] + G[:k] + G[k + 1:])

    def add_top(self, iota):
        iota = tuple(int(c) for c in iota)
        if iota in self.top_added:
            return
        self.top_added.add(iota)
        mono = len(set(iota)) == 1
        col = {v: iota[v] for v in range(self.N)}
        self.expansion(tuple(range(self.N)), col, ('const', 1 if mono else 0))
        self.labels.append(('mono' if mono else 'nonmono', list(iota)))

    def base_h(self):
        # FULL (+SYM) from the parent, then monochromatic top colourings
        mono_labels = []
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
            self.add_top((c,) * N)


class HChecker(K.Checker):
    def __init__(self, enc):
        super().__init__(enc)
        N, D = enc.N, enc.D
        self.pw = D ** np.arange(N - 1, -1, -1)
        # matchings of V\{u,x} for every pair
        self.submatch = {}
        for (u, x) in enc.edges:
            rest = [v for v in range(N) if v != u and v != x]
            self.submatch[(u, x)] = list(K.perfect_matchings(rest))

    def violations(self, S, model_set):
        enc = self.enc
        N, D = enc.N, enc.D
        L = len(self.cols)
        zsub = {}
        for (u, x) in enc.edges:
            z = np.zeros(L, dtype=bool)
            for m in self.submatch[(u, x)]:
                t = np.ones(L, dtype=bool)
                for (a, b) in m:
                    t &= S[enc.eidx[(a, b)], self.cols[:, a], self.cols[:, b]]
                z |= t
            zsub[(u, x)] = z
        # overrides from encoded sub-values of size N-2
        for (verts, cols), var in enc.z.items():
            if len(verts) != N - 2:
                continue
            u, x = [v for v in range(N) if v not in verts]
            base = sum(int(c) * int(self.pw[v]) for v, c in zip(verts, cols))
            idx = np.array([base + i * self.pw[u] + j * self.pw[x] for i in range(D) for j in range(D)])
            zsub[(u, x)][idx] = var in model_set
        bad = np.zeros(L, dtype=bool)
        for w in range(N):
            cnt = np.zeros(L, dtype=np.int16)
            for y in range(N):
                if y == w:
                    continue
                u, x = min(w, y), max(w, y)
                cnt += (S[enc.eidx[(u, x)], self.cols[:, u], self.cols[:, x]] & zsub[(u, x)])
            bad |= np.where(self.nonconst, cnt == 1, cnt == 0)
        return np.nonzero(bad)[0]


def run(N, D, batch=256, tlimit=1800, out=None, seed=0, seeds=None, solver='cd195', sym=True, preload_major=0, prio=False):
    t0 = time.time()
    enc = Hier(N, D, sym=sym)
    enc.base_h()
    if seeds:
        for col in seeds:
            enc.add_top(col)
        print(f'seeded {len(seeds)} colourings', flush=True)
    chk = HChecker(enc)
    if preload_major:
        n0 = len(enc.top_added)
        for i in np.nonzero(chk.nonconst)[0]:
            cl = chk.cols[i].tolist()
            if max(cl.count(c) for c in set(cl)) >= preload_major:
                enc.add_top(cl)
        print(f'preloaded {len(enc.top_added)-n0} tops with a colour on >= {preload_major} vertices; '
              f'subz={len(enc.z)} cls={len(enc.clauses)}', flush=True)
    s = Solver(name=solver, bootstrap_with=enc.clauses)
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
        if prio and len(bad) > batch:
            nd = np.array([len(set(chk.cols[i].tolist())) for i in bad])
            key = nd + rng.random(len(bad))
            pick = [bad[k] for k in np.argsort(key)[:batch]]
        else:
            pick = bad if len(bad) <= batch else rng.choice(bad, batch, replace=False)
        if out:
            np.save(out + '.lastsupport.npy', S)
        for i in pick:
            enc.add_top(chk.cols[i])
        for cl in enc.clauses[nadded:]:
            s.add_clause(cl)
        nadded = len(enc.clauses)
        print(f'[{N},{D}] it={it} tops={len(enc.top_added)} subz={len(enc.z)} bad={len(bad)} supp={int(S.sum())} '
              f'vars={enc.top} cls={len(enc.clauses)} t={time.time()-t0:.0f}s', flush=True)
        if time.time() - t0 > tlimit:
            res = 'TIMEOUT'; break
    info = dict(N=N, D=D, method='hier', result=res, iterations=it, vars=enc.top, clauses=len(enc.clauses),
                tops=len(enc.top_added), subz=len(enc.z), seconds=round(time.time() - t0, 1))
    print(json.dumps(info), flush=True)
    if out:
        with open(out + '.cnf', 'w') as f:
            f.write(f'p cnf {enc.top} {len(enc.clauses)}\n')
            for cl in enc.clauses:
                f.write(' '.join(map(str, cl)) + ' 0\n')
        with open(out + '.labels.json', 'w') as f:
            json.dump(dict(info=info, tops=sorted(enc.top_added)), f)
        if res == 'SAT':
            np.save(out + '.support.npy', S)
    return res, enc


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('N', type=int); ap.add_argument('D', type=int)
    ap.add_argument('--batch', type=int, default=256); ap.add_argument('--tlimit', type=float, default=1800)
    ap.add_argument('--out'); ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--seedfile', help='labels.json from krenn_sat/krenn_hier runs to seed top colourings')
    ap.add_argument('--nosym', action='store_true'); ap.add_argument('--preload-major', type=int, default=0); ap.add_argument('--prio', action='store_true')
    a = ap.parse_args()
    seeds = None
    if a.seedfile:
        d = json.load(open(a.seedfile))
        seeds = d.get('tops') or [l[1] for l in d['labels'] if l[0] == 'nonmono']
    run(a.N, a.D, batch=a.batch, tlimit=a.tlimit, out=a.out, seed=a.seed, seeds=seeds, sym=not a.nosym, preload_major=a.preload_major, prio=a.prio)
