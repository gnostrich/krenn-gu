#!/usr/bin/env python3
"""Numerical realisability test of a SAT support pattern (heuristic, NOT a proof either way).

Unknowns: complex W on the supported cells only (others fixed to 0). Equations: pmSum(iota) = [iota const]
for every colouring having >= 1 supported matching (all others read 0 = 0). Complex Levenberg-Marquardt
(holomorphic Jacobian) from random starts. A residual bounded away from 0 over many starts is evidence
(not proof) that the pattern is not realisable with exactly this support; residual ~0 would be a numerical
candidate solution that would need exact verification.
"""
import sys, numpy as np
import krenn_sat as K


def system(N, D, S):
    enc = K.Enc(N, D)
    chk = K.Checker(enc)
    cnt = chk.counts(S)
    if any(cnt[i] == 0 for i in range(len(cnt)) if not chk.nonconst[i]):
        return [], np.zeros((0, N // 2), int), np.zeros(0, int), np.zeros(0, complex)  # MONO impossible
    cells = [tuple(int(q) for q in c) for c in np.argwhere(S)]
    ci = {c: i for i, c in enumerate(cells)}
    tc, te, rhs = [], [], []
    for k, idx in enumerate(np.nonzero(cnt > 0)[0]):
        col = chk.cols[idx]
        for m in enc.matchings:
            cs = [(enc.eidx[(u, v)], int(col[u]), int(col[v])) for (u, v) in m]
            if all(S[c] for c in cs):
                tc.append([ci[c] for c in cs]); te.append(k)
        rhs.append(0.0 if chk.nonconst[idx] else 1.0)
    return cells, np.array(tc), np.array(te), np.array(rhs, dtype=complex)


def lm(tc, te, rhs, n, z, iters=300):
    m = len(rhs)
    lam = 1e-2
    def F(z):
        p = np.prod(z[tc], axis=1)
        return np.bincount(te, p.real, m) + 1j * np.bincount(te, p.imag, m) - rhs, p
    r, p = F(z)
    for _ in range(iters):
        J = np.zeros((m, n), dtype=complex)
        for j in range(tc.shape[1]):
            others = np.prod(np.delete(z[tc], j, axis=1), axis=1)
            np.add.at(J, (te, tc[:, j]), others)
        A = J.conj().T @ J
        g = J.conj().T @ r
        while True:
            step = np.linalg.solve(A + lam * np.eye(n), -g)
            r2, _ = F(z + step)
            if np.linalg.norm(r2) < np.linalg.norm(r):
                z, r = z + step, r2; lam = max(lam / 3, 1e-12); break
            lam *= 4
            if lam > 1e12:
                return z, np.linalg.norm(r)
        if np.linalg.norm(r) < 1e-12:
            break
    return z, np.linalg.norm(r)


def run(N, D, S, starts=20, seed=0):
    cells, tc, te, rhs = system(N, D, S)
    n = len(cells)
    rng = np.random.default_rng(seed)
    best = np.inf
    for s in range(starts):
        z0 = rng.normal(size=n) + 1j * rng.normal(size=n)
        _, res = lm(tc, te, rhs, n, z0)
        best = min(best, res)
    return dict(cells=n, equations=len(rhs), terms=len(te), best_residual=float(best), starts=starts)


if __name__ == '__main__':
    N, D, path = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    print(run(N, D, np.load(path), starts=int(sys.argv[4]) if len(sys.argv) > 4 else 20), flush=True)
