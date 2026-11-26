#!/usr/bin/env python3
"""Solve a DIMACS CNF with CaDiCaL 1.9.5 (pysat 'cd195') and write a DRAT proof if it is UNSAT.
Usage: python3 drat_solve.py in.cnf out.drat   -> prints 's UNSATISFIABLE' or 's SATISFIABLE'."""
import sys
from pysat.formula import CNF
from pysat.solvers import Solver
cnf, drat = sys.argv[1], sys.argv[2]
with Solver(name='cd195', with_proof=True, bootstrap_with=CNF(from_file=cnf).clauses) as s:
    if s.solve():
        print('s SATISFIABLE'); sys.exit(10)
    with open(drat, 'w') as f:
        f.write('\n'.join(s.get_proof()) + '\n')
    print('s UNSATISFIABLE'); sys.exit(20)
