#!/usr/bin/env python3
"""Whole-pipeline sanity check of the e-split method (method.md section 8, 'Tests') on the two smaller
equality cases D = N-2:
  (4,2): a solution exists, so no e-class may be refuted     -> expect SAT for all 6 classes;
  (6,4): no solution exists (KitaKen1 n6-d4)                  -> expect UNSAT for all 40 classes.
Each class uses the same encoding as the (8,6) run (krenn_case.run: anchors C1-C4, fibre block C6,
exceptional-pair slice colourings C5) followed by the CEGAR loop over all colourings.
Note: FULL (C1) is only a theorem for D >= 3, so at (4,2) the anchor clauses are an extra assumption; SAT
there still shows the encoding does not refute everything at D = N-2."""
import sys, collections
import emaps, krenn_case as KC

ok = True
for N, want in ((4, 'SAT'), (6, 'UNSAT')):
    dgs = emaps.digraphs(N)
    res = collections.Counter()
    for dg in dgs:
        e = emaps.realise(dg)
        r = KC.run(e, tlimit=600, verbose=False)['result']
        res[r] += 1
    good = res[want] == len(dgs)
    ok &= good
    print(f'({N},{N-2}): {len(dgs)} e-classes, results {dict(res)}, expected all {want}: {"OK" if good else "FAIL"}', flush=True)
sys.exit(0 if ok else 1)
