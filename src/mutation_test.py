#!/usr/bin/env python3
"""Mutation test for the constraint families: find NUMERICAL solutions whose supports contain multi-cell
edges (witness support + random extra cells, solved by complex LM with that support), then check that
these supports satisfy FULL (D>=3) + hierarchical constraints for ALL colourings + fibre block."""
import itertools, sys, numpy as np
from pysat.solvers import Solver
import krenn_hier as H, fibre, realise, krenn_sat as K

def check(N, D, S, full):
    e = H.Hier(N, D, sym=False, full=full); e.base_h()
    for col in itertools.product(range(D), repeat=N): e.add_top(col)
    fibre.add_fibre(e)
    assum = []
    for ei in range(len(e.edges)):
        for a in range(D):
            for b in range(D):
                v = ei * D * D + a * D + b + 1
                assum.append(v if S[ei, a, b] else -v)
    return Solver(name='cd195', bootstrap_with=e.clauses).solve(assumptions=assum)

def base_support(N, D, cells):
    e = K.Enc(N, D); S = np.zeros((len(e.edges), D, D), bool)
    for (u, v), a, b in cells: S[e.eidx[(u, v)], a, b] = True
    return S

W4_3 = [((0,1),0,0),((2,3),0,0),((0,2),1,1),((1,3),1,1),((0,3),2,2),((1,2),2,2)]
W6_2 = [((0,1),0,0),((2,3),0,0),((4,5),0,0),((0,5),1,1),((1,2),1,1),((3,4),1,1)]
if __name__ == '__main__':
  rng = np.random.default_rng(1)
  for (N, D, W, full) in [(4, 3, W4_3, True), (6, 2, W6_2, False)]:
      S0 = base_support(N, D, W); found = 0; tried = 0
      while found < 6 and tried < 200:
          tried += 1
          S = S0.copy()
          free = np.argwhere(~S0)
          for k in rng.choice(len(free), rng.integers(1, 5), replace=False):
              S[tuple(free[k])] = True
          cells, tc, te, rhs = realise.system(N, D, S)
          n = len(cells); best = None
          for st in range(4):
              z, res = realise.lm(tc, te, rhs, n, rng.normal(size=n) + 1j * rng.normal(size=n), iters=200)
              if res < 1e-10 and np.min(np.abs(z)) > 1e-3:
                  best = z; break
          if best is None: continue
          multi = sum(1 for ei in range(S.shape[0]) if S[ei].sum() > 1)
          ok = check(N, D, S, full)
          # also count fibres through multi-cell edges for single-cell matchings
          print(f'({N},{D}) numerical solution, support {int(S.sum())} cells, multi-cell edges {multi}: constraints satisfied = {ok}', flush=True)
          found += 1
          assert ok, 'SOUNDNESS BUG'
