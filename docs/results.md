> Working log of the session that produced the result (2026-11-25/26), kept as written. It records the
> phase-1 attempts that failed and the phase-2 proof. Paths such as `runs/`, `cases/` and `progress.txt` refer to
> the original working directory and were not copied. The code is now in `src/`, and commands are run as
> `python3 src/<script>.py` from the repository root. See `README.md` for the current summary.

# Krenn–Gu open cases (8,6) / (8,3): co-proof transfer attempt — results

Date 2026-11-25, budget ≈45 min, 4 cores. Code: `krenn_sat.py` (support CNF + CEGAR), `binomial.py`
(binomial-parity strengthening), `realise.py` (numerical realisability of SAT patterns), `certify.sh`
(kissat → DRAT → drat-trim → LRAT → lrat-check). Method: `method.md`. Log: `progress.txt`.

## Sanity (must reproduce known results first)

| case | known | this encoding | details |
|---|---|---|---|
| (4,2), (4,3), (6,2) | solutions exist | SAT (correct) | model supports numerically realisable (LM residual ~1e-16) |
| (6,4) | no solution over any domain (KitaKen1 n6-d4) | **UNSAT** | 16 CEGAR rounds, 483 non-mono colourings; CNF 7645 vars / 37841 clauses; kissat 0.4 s; DRAT 46125 lines (0 RAT lemmas in core) — drat-trim VERIFIED; LRAT 6549 lines — lrat-check VERIFIED |
| (6,3) | no solution over C (algal certificate), support-only proof unknown | relaxation SAT, also with binomial parity | SAT pattern numerically NOT realisable (best LM residual 1.0 over 10 starts) |

## Open cases

| case | status before | verdict | details |
|---|---|---|---|
| (8,7) | known (sharp bound, D=N−1) | PROVEN again (method sanity at N=8) | 9 CEGAR rounds, 784 non-mono colourings; CNF 247842 vars / 675773 clauses (sha256 3a80904c…d42709); kissat 14.8 s; DRAT 891427 lines / 22 MB, drat-trim VERIFIED, 0 RAT lemmas; LRAT 45857 lines / 20 MB, lrat-check VERIFIED. Files too large to commit: regenerate with `python3 krenn_sat.py 8 7 --compact --batch 512 --out runs/n8_7 && ./certify.sh runs/n8_7` (CEGAR is deterministic for fixed seed 0; hashes in `cert_n8_7.txt`). |
| **(8,6)** | OPEN (absent from corpus; boundary D=N−2) | **TIMEOUT** (support relaxation undecided) | 3 independent CEGAR runs (compact encoding: plain / pre-loaded all ≤2-colour colourings / pre-loaded colourings with a colour on ≥6 vertices), ≈20–25 min each: after 11–18 rounds, 5–9k non-mono colourings, 1.3–1.7M vars, 3.5–5.9M clauses, each solver call minutes, and every model still violates 126–524 colourings with a sparse support (30–40 of 1008 cells). No UNSAT, no SAT. Earlier long-clause encoding (run A): 20 rounds/390 s, then stopped. |
| (8,6) route (i) | — | ARGUMENT SKETCH FAILS at N=8 | n10-d8 needs (§3–4) `N−4 > (2N−4)/3 ⇔ N>8` and (§6–8) `D−N/2 ≥ 3 ⇔ N ≥ 10`. At N=8 both are tight (4 vs 4; 2 clean colours). Residual sub-case: two clean colour matchings forming a single Hamiltonian 8-cycle, plus the unpaired-pair configuration with exactly 4 common isolated colours. See method.md §5. |
| **(8,3)** | OPEN | **RELAXATION SAT (inconclusive)** | SAT after 2 rounds (0.1 s). Pattern is dense: 13 of 28 edges fully supported 3×3, every colouring has ≥5 supported matchings, so binomial parity has nothing to use. Support reasoning alone cannot see a D=3 obstruction (already at (6,3) the relaxation is SAT although (6,3) is true over C). This is NOT a counterexample: a numerical realisability test (complex LM) of the pattern did not finish within 300 s; for the (6,3) pattern it gave best residual 1.0 (not realisable numerically). |
| (8,4), (8,5) | OPEN | not attempted separately | implied by (8,3) via colour monotonicity; (8,3) unresolved. Support relaxation for (8,4)/(8,5) has even more freedom per anchor than (8,6) has, so not promising. |

## What is proven here

Nothing new about open cases. Reproduced with independently checked certificates: (6,4) and (8,7)
(both already known), each over every integral domain (the support conditions are consequences of
`EqSystemN` over any commutative ring without zero divisors, given KitaKen1's kernel-checked
`exists_fullColumnAt_domain`). For a Lean version one would combine that lemma with the
semantic adapter (support ⇒ CNF) and Mathlib's `lrat_proof`, as in the n6-d4 repo.

## Assessment

* The support relaxation at (8,6) is large: 1008 cells and 1.68M colourings. The CEGAR loop keeps finding sparse
  supports that dodge the colourings added so far. This is either a hard UNSAT, or SAT with a
  sparse pattern that a full run would expose. A longer run (hours), stronger symmetry breaking (S_6 colour/vertex
  symmetry left after anchor normalisation) or KitaKen1-style structural pre-constraints (n10-d8 §1–2 facts,
  which hold for any D=N−2 but are value-level, not support-level) are the next steps.
* (N,3) is out of reach of support methods. It needs value-level certificates, such as the algal/orbit
  certificate of (6,3), Gröbner bases or Nullstellensatz.



## Hybrid route for (8,6) (after the coordinator's priority change)

* `krenn_hier.py`: hierarchical relaxation (method.md §6). It strictly strengthens NOUNIQ and contains the
  support shadow of n10-d8's slice equation and of §3. Sanity: (4,3), (6,2) SAT; (6,4) UNSAT in 3.9 s; (6,3) SAT.
* README lemma audit at N=8: method.md §7. §1, the slice equation, §2 (first bullet) and §3 were re-derived
  and hold at N=8. The §2 isolation bullet has a gap I could not close. §4, §6 and §8 fail at N=8, and
  §5 and §7 depend on §4. I therefore added no README lemma as a separate SAT constraint: the hierarchical
  relaxation already implies the support shadow of the lemmas that hold, and nothing unverified entered the CNF.
* Runs (4 cores, 15 GB): see the RUNS_STATUS block below and progress.txt.
* Case split on the exception-map skeleton (coordinator step 3) was not started. The exception map `e` is a
  fixed-point-free functional digraph on 8 vertices, giving several hundred isomorphism classes (rough
  estimate, not counted), each of which would be a separate CEGAR run. That does not fit this session.

### RUNS_STATUS (snapshot 2026-11-25 22:17 UTC)

| run | setup | state |
|---|---|---|
| H-a | hier, unseeded | killed (memory) at round 7, 1740 tops, 800 violated colourings left |
| H-b | hier, preload 240 tops (a colour on ≥7 vertices) | killed (memory) at round 9, 2532 tops, 567 left |
| H-c | hier, preload 4440 tops (a colour on ≥6 vertices) | **still running** (1 h limit): round 7, 5528 tops, 160k shared sub-values, 10.5M clauses; models have support 28–37 cells; 99–241 violated colourings per round |
| H-d | hier, preload ≥7 + prefer fewest-colour violations | **still running** (1 h limit): round 11, 2708 tops, 7.1M clauses, 142 left |
| static | hier with all tops having a colour on ≥6 vertices or ≤2 colours (7170 tops, 9.45M clauses), kissat | **SAT** within minutes ⇒ those colourings alone do not refute (8,6) |

`autocert.sh` is still watching H-c and H-d. On UNSAT it runs `certify.sh` (DRAT → drat-trim → LRAT → lrat-check)
and appends the result to progress.txt. Disk is tight (≈7 GB free), so a large DRAT may not fit.

### The surviving structure (what blocks (8,6))

The static model, and the H-c models with support 28, are **one cell per edge**. Six colour classes of
diagonal cells form perfect matchings `M_0..M_5` of K8. The seventh matching `{02,13,45,67}` carries
off-diagonal cells. This is a 1-factorisation of K8 in which every two colour matchings form a Hamiltonian
8-cycle (a perfect 1-factorisation; K8 has one because 7 is prime). It is exactly the configuration where the
README's §8 "switch on one alternating cycle" argument fails at N=8. Such a pattern violates plain NOUNIQ on
99 colourings (types 4+2+2, 4+2+1+1, 5+2+1, 2+2+2+2), so it is not itself consistent, and CEGAR removes it.
But the solver then moves on to the next perfect-1-factorisation labelling, or adds a few cells. Each
round costs minutes, because the solver has to refute the perfect 1-factorisation family one labelling at a time.
**Precise blocker:** neither route has yet ruled out "near perfect 1-factorisation" supports for D = N−2 = 6.
Next step: a hand lemma for the P1F configuration. With all clean-colour matchings pairwise Hamiltonian, use
the 7th matching (here the analogue of the README's third matching/chord) to build a non-constant colouring
with a unique supported matching. Alternatively, a case split that fixes the P1F skeleton (K8 has 6
1-factorisations up to isomorphism, only one of them perfect) and lets SAT handle each case.

# PHASE 2: (8,6) by exception-map case split + hierarchical/fibre support relaxation

## Claim (status: PROVEN modulo the stated trust boundary; all 291 classes machine-certified)

**There is no `W : WeightsN 8 6 K` with `EqSystemN 8 6 W`, for any commutative ring `K` without zero divisors
(integral domain): in particular for K = C, R, Z, any field.**

This is the equality case D = N−2 at N = 8. It appears neither in the corpus nor in KitaKen1's
n10-d8 (which covers N ≥ 10, and formalises only N = 10). By colour monotonicity it implies nothing about smaller D.

## Proof structure

1. **FULL** (input, not re-proved here): KitaKen1 `exists_fullColumnAt_domain`, kernel-checked in their Lean
   repos (N ≥ 4, D ≥ 3, any integral domain). For each root `r` and colour `c` there is a neighbour whose slice
   `W_{r,·}` has only column `c` nonzero.
2. **Hand (method.md §8, C2–C4):** anchors at a root are injective. Since D = N−2, they form a bijection `a_r` onto
   `V∖{r,e(r)}`, which defines the exception map `e`. Vertex relabelling (conjugating `e`) and global colour
   permutation preserve `EqSystemN`, so WLOG `e` is one of the **291** canonical fixed-point-free maps
   (`emaps.py`, enumeration cross-checked by brute force for n ≤ 6) and `a_0` is sorted.
3. **Encoding semantics (paper argument, method.md §2, §6, §8 C5–C6):** for a solution in class `e`, the Boolean
   support of `W`, together with the true values of every auxiliary variable, satisfies the class CNF:
   - exact anchor clauses;
   - hierarchical "nonzero sub-hafnian" constraints for the 6 constant colourings and the ≤1290
     exceptional-pair slice colourings;
   - the fibre block (NOUNIQ for every all-single-cell matching, over the full fibre).

   Tests: corpus witnesses accepted, mutation test with numerical solutions, the pipeline at (4,2) is SAT for
   all classes, and at (6,4) it is UNSAT for all 40 classes.
4. **Machine:** each of the 291 CNFs is UNSAT.
   - **Solve sweep:** CaDiCaL 1.9.5 via pysat, no proof logging, for every class.
   - **Certification:** CaDiCaL logs a DRAT proof, which drat-trim checks (VERIFIED). Every 10th class also gets
     an LRAT proof from drat-trim, which lrat-check re-checks independently.
   - **Files:** proofs are deleted after checking; CNF and DRAT sha256 hashes are kept.
   - **Regenerate:** `python3 cert_case.py <idx> --keep` regenerates any class deterministically. The CNF hash is
     reproducible: case290 gave the same hash in two runs.

## Trust boundary / what remains for a Lean formalisation
* Unverified code: the Python encoder (`krenn_case.py`, `krenn_hier.py`, `fibre.py`). Its soundness rests on the
  paper argument in method.md plus the tests above. A Lean version would need a semantic adapter
  (support ⇒ CNF), as in the n6-d4 repo, for three things: the hierarchical expansion, the fibre block and
  the exact-anchor clauses.
* The certificates are large (DRAT ≈ 100–170 MB and LRAT ≈ 80 MB per class, 291 classes). Checking them with
  Mathlib's `lrat_proof` is impractical as they stand. A Lean proof would first need core trimming (the case290
  core is 156k of 2.85M clauses) or a smarter split.
* FULL is taken from KitaKen1's kernel-checked Lean development; I did not rebuild that Lean proof.

## Per-class table
See `certs/table.md` (generated by `compile_results.py`): e-class, sizes, result, drat-trim/lrat-check status and hashes.
`solves/summary.txt` holds the solve-only sweep results.

## Not done
(8,5) and (8,4): with D = N−3 each vertex has a 2-element exception set, so the case split runs over
out-degree-2 loopless digraphs on 8 vertices. That is far more classes than 291, and I did not attempt it.
(8,3) remains open: the relaxation is SAT (Phase 1).

## Certification summary (2026-11-26 10:40 UTC)
| item | value |
|---|---|
| e-classes | 291 (all) |
| static instance UNSAT (CaDiCaL 1.9.5) | 291/291. None needed CEGAR; none SAT or TIMEOUT |
| DRAT proof checked by drat-trim | **291/291 VERIFIED** |
| LRAT (from drat-trim) re-checked by lrat-check | 29/29 VERIFIED (every 10th class plus case290) |
| CNF size per class | 2.02M – 3.14M clauses (fibre block 135,051 clauses; remainder anchors + hierarchical tops) |
| DRAT size | up to 204 MB per class, 36.1 GB in total (deleted after verification; sha256 in `certs/summary.txt`) |
| CPU | ≈ 32.8 h for certification (solve + proof + drat-trim), ≈ 15 h for the solve-only sweep |
| reproducibility | CNF sha256 for classes 0–4 and 290 identical across two independent runs (the pysat CEGAR runner and `cert_case.py`) |
| Lean | not used. The certificates are too large for Mathlib `lrat_proof` without core trimming |

## Lean feasibility probe (2026-11-26)
- Mathlib `lrat_proof` on (6,4), our encoding: 37,841 clauses, 1.3 MB LRAT. Checked in about 250 s with standard axioms only.
- One (8,6) class (246), core-trimmed and variables renumbered: 121k clauses, 36 MB LRAT. **Out of memory** under an 11 GB limit after 73 s.
- Conclusion: a Lean or Palomar version needs a much smaller certificate, through a coarser hand split or a value-level argument, or a native LRAT checker, which adds a non-standard axiom.
