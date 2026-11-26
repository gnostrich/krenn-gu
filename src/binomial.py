#!/usr/bin/env python3
"""Binomial-parity strengthening of the support relaxation (sound over C, and over any domain where
the multiplicative argument below applies -- see method.md section 4).

Given a support pattern S (from a SAT model), every colouring with exactly ONE supported matching M gives
   mono:     prod_{e in M} W_e = 1          (nonmono with one supported matching is already excluded)
and every NON-monochromatic colouring with exactly TWO supported matchings M1, M2 gives
   prod_{M1} W_e = - prod_{M2} W_e.
All W_e in the products are nonzero, so these are binomial equations  x^{a_k} = (-1)^{b_k}  on the torus.
If an integer vector n has  sum n_k a_k = 0  and  sum n_k b_k odd, multiplying the equations with
exponents n_k gives 1 = -1: contradiction in any field of characteristic != 2 (in particular C, R).
We search such n exactly: the integer left kernel of the exponent matrix A is computed by HNF of [A | I].
"""
import numpy as np
import flint


def binomial_rows(enc, chk, S, cnt):
    """Return list of (a: dict var->exp, b: 0/1, colouring_index) for the support pattern S."""
    rows = []
    idx1 = np.nonzero(cnt == 1)[0]
    idx2 = np.nonzero((cnt == 2) & chk.nonconst)[0]
    def supported(ci):
        col = chk.cols[ci]
        out = []
        for k, m in enumerate(enc.matchings):
            if all(S[enc.eidx[(u, v)], col[u], col[v]] for (u, v) in m):
                out.append(k)
        return out
    def mono_vec(ci, k):
        col = chk.cols[ci]
        return [enc.x(u, v, int(col[u]), int(col[v])) for (u, v) in enc.matchings[k]]
    for ci in idx1:
        (k,) = supported(ci)
        a = {}
        for v in mono_vec(ci, k):
            a[v] = a.get(v, 0) + 1
        rows.append((a, 0, int(ci)))
    for ci in idx2:
        k1, k2 = supported(ci)
        a = {}
        for v in mono_vec(ci, k1):
            a[v] = a.get(v, 0) + 1
        for v in mono_vec(ci, k2):
            a[v] = a.get(v, 0) - 1
        a = {v: e for v, e in a.items() if e}
        rows.append((a, 1, int(ci)))
    return rows


def find_obstruction(rows):
    """Integer n with sum n_k a_k = 0 and sum n_k b_k odd, or None."""
    if not rows:
        return None
    vs = sorted({v for a, _, _ in rows for v in a})
    vi = {v: i for i, v in enumerate(vs)}
    m, n = len(rows), len(vs)
    M = [[0] * (n + m) for _ in range(m)]
    for k, (a, b, _) in enumerate(rows):
        for v, e in a.items():
            M[k][vi[v]] = e
        M[k][n + k] = 1
    H = flint.fmpz_mat(M).hnf()
    Hl = H.tolist()
    for r in Hl:
        if all(int(x) == 0 for x in r[:n]):
            nv = [int(x) for x in r[n:]]
            if sum(nv[k] * rows[k][1] for k in range(m)) % 2:
                # verify
                tot = {}
                for k, c in enumerate(nv):
                    if c:
                        for v, e in rows[k][0].items():
                            tot[v] = tot.get(v, 0) + c * e
                assert all(e == 0 for e in tot.values())
                return nv
    return None
