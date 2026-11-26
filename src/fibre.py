#!/usr/bin/env python3
"""Compact 'fibre' form of NOUNIQ for matchings whose edges are all single-cell.

If every edge of a perfect matching M has exactly one nonzero cell, M is supported at exactly one
colouring iota_M (colour of u = u-side colour of the cell of edge u M(u)).  If iota_M is non-constant,
NOUNIQ at iota_M demands another matching M' supported at iota_M.  Encoded for all (N-1)!! matchings
at once (no enumeration of colourings):
   one[e]   <-> edge e has exactly one cell         (sequential counter, full equivalence)
   g[M]     <-  AND_{e in M} one[e]
   colv[u,w,p] -> OR_q x(u,w,p,q)                    (u-side colour p present on edge uw)
   ok[u,w,mu,mw] -> OR_{p,q} (colv[u,mu,p] & colv[w,mw,q] & x(u,w,p,q))
   sup[M',M] -> AND_{uw in M' \\ M} ok[u,w,M(u),M(w)]
   const[M] -> OR_c AND_u colv[u,M(u),c]
   clause:  -g[M] | const[M] | OR_{M' != M} sup[M',M]
Every auxiliary is only an upper bound of its meaning except one/g (lower bound), so the actual
values of a solution satisfy all clauses: sound over any integral domain (it is NOUNIQ).
"""
import itertools


def add_fibre(enc):
    N, D = enc.N, enc.D
    one = {}
    for (u, v) in enc.edges:
        cells = [enc.x(u, v, a, b) for a in range(D) for b in range(D)]
        s_prev = d_prev = None
        for c in cells:
            s = enc.new(); d = enc.new()
            if s_prev is None:
                enc.add([-s, c]); enc.add([s, -c])          # s <-> c
                enc.add([-d])                               # d false
            else:
                enc.add([-s, s_prev, c]); enc.add([s, -s_prev]); enc.add([s, -c])
                # d <-> d_prev | (s_prev & c)
                enc.add([-d, d_prev, s_prev]); enc.add([-d, d_prev, c])
                enc.add([d, -d_prev]); enc.add([d, -s_prev, -c])
            s_prev, d_prev = s, d
        o = enc.new()
        enc.add([-o, s_prev]); enc.add([-o, -d_prev]); enc.add([o, -s_prev, d_prev])
        one[(u, v)] = o
    colv = {}
    def cv(u, w, p):
        k = (u, w, p)
        if k not in colv:
            z = enc.new(); colv[k] = z
            enc.add([-z] + [enc.x(u, w, p, q) for q in range(D)])
        return colv[k]
    ok = {}
    def okv(u, w, mu, mw):
        k = (u, w, mu, mw)
        if k not in ok:
            z = enc.new(); ok[k] = z
            ts = []
            for p in range(D):
                for q in range(D):
                    t = enc.new(); ts.append(t)
                    enc.add([-t, cv(u, mu, p)]); enc.add([-t, cv(w, mw, q)]); enc.add([-t, enc.x(u, w, p, q)])
            enc.add([-z] + ts)
        return ok[k]
    Ms = enc.matchings
    partner = []
    for M in Ms:
        P = {}
        for (a, b) in M:
            P[a] = b; P[b] = a
        partner.append(P)
    nclauses0 = len(enc.clauses)
    for i, M in enumerate(Ms):
        P = partner[i]
        g = enc.new()
        enc.add([g] + [-one[e] for e in M])
        cst = enc.new()
        ks = []
        for c in range(D):
            k = enc.new(); ks.append(k)
            for u in range(N):
                enc.add([-k, cv(u, P[u], c)])
        enc.add([-cst] + ks)
        sups = []
        Mset = set(M)
        for j, M2 in enumerate(Ms):
            if j == i:
                continue
            sp = enc.new(); sups.append(sp)
            for (u, w) in M2:
                if (u, w) in Mset:
                    continue
                enc.add([-sp, okv(u, w, P[u], P[w])])
        enc.add([-g, cst] + sups)
    return len(enc.clauses) - nclauses0
