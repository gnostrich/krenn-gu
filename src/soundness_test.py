#!/usr/bin/env python3
"""Soundness test: the corpus witnesses' supports must satisfy every constraint family we use
(FULL when D>=3, hierarchical z-constraints for ALL colourings, fibre block)."""
import itertools
from pysat.solvers import Solver
import krenn_hier as H, fibre

W4_3 = [((0,1),0,0),((2,3),0,0),((0,2),1,1),((1,3),1,1),((0,3),2,2),((1,2),2,2)]
W4_2 = [((0,1),0,0),((2,3),0,0),((0,2),1,1),((1,3),1,1)]
def test(N, D, cells, full):
    e = H.Hier(N, D, sym=False, full=full)
    e.base_h()
    for col in itertools.product(range(D), repeat=N):
        e.add_top(col)
    fibre.add_fibre(e)
    supp = {e.x(u, v, a, b) for ((u, v), a, b) in cells}
    assum = [v if v in supp else -v for v in range(1, e.nx + 1)]
    s = Solver(name='cd195', bootstrap_with=e.clauses)
    print(N, D, 'witness support satisfies all constraints:', s.solve(assumptions=assum))
test(4, 3, W4_3, True)
test(4, 2, W4_2, False)
W6_2 = [((0,1),0,0),((2,3),0,0),((4,5),0,0),((0,5),1,1),((1,2),1,1),((3,4),1,1)]
test(6, 2, W6_2, False)
