# Krenn–Gu at N = 8, D = 6: no solution

A computer-assisted proof that the Krenn–Gu equation system `EqSystemN 8 6` has no solution over ℂ, or over
any other integral domain. It is the equality case D = N − 2 of the bound D ≤ N − 2, at N = 8.

**Status.** This is a computer-assisted proof, not a formally verified one. The SAT certificates are checked
by independent proof checkers, but the Python code that turns the mathematics into SAT instances is not
verified. There is no Lean proof of the (8,6) result. The trust boundary is set out [below](#trust-boundary).

## The statement

The definitions are those of `FormalConjectures/Paper/MonochromaticQuantumGraph.lean` in
[google-deepmind/formal-conjectures](https://github.com/google-deepmind/formal-conjectures).

- The weights `W(u, v, a, b)` are unknowns, one for each pair of vertices `u < v` in `{0..N−1}` and each
  pair of colours `a, b` in `{0..D−1}`.
- For a colouring `ι : V → Fin D`, `pmSumN W ι` is the sum over all perfect matchings `M` of `K_N` of
  `∏_{uv ∈ M} W(u, v, ι u, ι v)`.
- `EqSystemN N D W` means `pmSumN W ι = 1` if `ι` is constant and `0` otherwise, for every `ι`.

**Theorem.** Let K be an integral domain, that is, a nonzero commutative ring without zero divisors.
Then no `W : WeightsN 8 6 K` satisfies `EqSystemN 8 6 W`. In particular there is none over ℂ, ℝ or ℤ.

### Context

- **Sharp bound.** KitaKen1's sharp-bound development, proved in Lean, shows D ≤ N − 2 for even N ≥ 6
  over any integral domain.
- **N ≥ 10.** KitaKen1's n10-d8 hand argument excludes D = N − 2 for even N ≥ 10; only N = 10 is
  formalised. Its steps §2, §4, §6 and §8 fail at N = 8 (`docs/method.md` §5 and §7), so it does not give
  this case.
- **Not in the corpus.** The (8,6) case does not appear in formal-conjectures. A literature check found no
  source that settles it (`docs/review_sonnet.md`).
- **Consequence.** With the sharp bound, there is no solution at N = 8 for D ≥ 6. With the N ≥ 10 hand
  argument (informal for N ≥ 12), the D = N − 2 case is closed for every even N ≥ 8, so D ≤ N − 3.
- **Still open.** (8,3), (8,4) and (8,5). By colour monotonicity, (8,3) would imply the other two.

## Proof structure

1. **FULL anchors** (input, not re-proved here). This is KitaKen1's lemma `exists_fullColumnAt_domain`,
   kernel-checked in Lean, for N ≥ 4, D ≥ 3 and any integral domain. For every root `r` and colour `c` there
   is a neighbour `u` such that the slice `(a, b) ↦ W(r, u, a, b)` is nonzero in column `c` and zero in every
   other column.
2. **Hand argument** (`docs/method.md` §8, C1–C4).
   - Two colours cannot share an anchor, so the anchors at a root are injective.
   - With D = N − 2 = 6, they fill all but one of the 7 neighbours. Call the one left over `e(r)`.
   - So `e` is a fixed-point-free map on 8 points.
   - Relabelling vertices conjugates `e`. There are 291 conjugacy classes (`src/emaps.py`, OEIS A001373;
     the enumeration is cross-checked by brute force for n ≤ 6).
   - A global colour permutation sorts the anchors at vertex 0.
   - Both normalisations preserve `EqSystemN`, so it is enough to refute 291 cases.
3. **Encoding.** For each class, `src/cert_case.py:build` writes a CNF over the support variables
   `x(u, v, a, b) = [W(u, v, a, b) ≠ 0]` and auxiliaries. Every clause holds for the support of any solution
   in that class (paper argument in `docs/method.md` §2, §6 and §8 C5–C6):
   - exact anchor clauses (C2–C4; `src/krenn_case.py`);
   - hierarchical constraints (C5; `src/krenn_hier.py`). A nonzero sub-hafnian has a nonzero term in every
     Laplace expansion, and a zero one never has exactly one. These are applied to the 6 constant colourings
     and to every "slice" colouring: all vertices but `u` and `e(u)` share one colour, and `u` and `e(u)`
     are coloured arbitrarily;
   - the fibre block (C6; `src/fibre.py`). Over the full fibre, every perfect matching whose edges each have
     exactly one nonzero cell must have a second supported matching at the colouring it induces, unless
     that colouring is constant.

   Over an integral domain a product is nonzero exactly when every factor is. That is the only fact about K
   that is used, so the result holds over every integral domain.
4. **Machine part.**
   - All 291 CNFs are UNSAT. Each has 2.0–3.1 M clauses and 0.42–0.65 M variables.
   - For each class, CaDiCaL 1.9.5 (via pysat) wrote a DRAT proof, and
     [drat-trim](https://github.com/marijnheule/drat-trim) verified it: **291/291 VERIFIED**.
   - For 29 classes (every 10th, plus class 290), drat-trim also wrote an LRAT proof, and the separate checker
     `lrat-check` re-checked it: **29/29 VERIFIED**.
   - The proofs (36 GB in total) were deleted after checking. The sha256 of every CNF and DRAT is in
     `certs/summary.txt` (table: `certs/table.md`).
   - The encoder is deterministic, so any class can be regenerated and checked again. See
     [Reproducing](#reproducing).

## Trust boundary

What you must trust:

- **KitaKen1's FULL lemma**, which is kernel-checked in Lean but was not rebuilt here.
- **The hand argument in step 2**, which is on paper.
- **The Python encoder.** It is not formally verified. The evidence for it:
  - the paper argument for each constraint family (`docs/method.md`);
  - corpus witnesses: the exact supports of known solutions at (4,3), (4,2) and (6,2) satisfy every
    constraint family (`src/soundness_test.py`);
  - whole-pipeline sanity runs (`src/pipeline_sanity.py`): (6,4), which has no solution, is UNSAT in all
    40 e-classes, and (4,2), which has one, is SAT in all 6;
  - a mutation test (`src/mutation_test2.py`): random supports with numerical solutions must be accepted,
    including the critical fibre situation. The original run accepted 15 such supports at (4,2), 4 of
    them critical; a re-run with the default seed found only 3, none critical (see the reproduction check);
  - an independent adversarial review that found no hole (`docs/review_sonnet.md`);
- **drat-trim**, the DRAT checker, and for the 29 classes, **lrat-check**.

What you do not need to trust: the SAT solver. Every UNSAT answer is backed by a checked proof.

**Lean.** There is no Lean proof of the (8,6) result. Mathlib's `lrat_proof` checks our (6,4) certificate
(1.3 MB LRAT) in about 250 s. On a single core-trimmed (8,6) class (121k clauses, 36 MB LRAT) it ran out of
memory under an 11 GB limit. A Lean version needs both of these:

- a much smaller certificate;
- a verified "support ⇒ CNF" adapter, as in KitaKen1's n6-d4 development.

## Layout

| path | content |
|---|---|
| `src/emaps.py` | the 291 classes of fixed-point-free maps on 8 points (`python3 src/emaps.py` self-test) |
| `src/krenn_sat.py` | support variables, FULL clauses, plain NOUNIQ + CEGAR (used for the (6,4) sanity CNF) |
| `src/krenn_hier.py` | hierarchical (shared sub-hafnian) constraints |
| `src/krenn_case.py` | per-class encoding: anchor bijection, exception map, colour normalisation |
| `src/fibre.py` | fibre block |
| `src/cert_case.py` | build, solve with DRAT, drat-trim (+ LRAT, lrat-check) for one (8,6) class |
| `src/run_certs.py`, `src/compile_results.py` | parallel driver over many classes; rebuild `certs/table.md` |
| `src/solve_case.py` | solve-only sweep (no proof), results in `solves/summary.txt` |
| `src/certify.sh`, `src/drat_solve.py` | certify any CNF file: DRAT, drat-trim, LRAT, lrat-check |
| `src/soundness_test.py`, `src/pipeline_sanity.py`, `src/mutation_test*.py`, `src/realise.py` | encoder tests |
| `src/binomial.py` | binomial-parity strengthening (explored in phase 1, not used in the proof) |
| `certs/` | per-class records (`summary.txt`, one JSON line per class), `table.md`, class 290 certified a second time with kissat, CNF hashes from the first runner |
| `sanity/` | (6,4) CNF and LRAT, certificate logs for (6,4) and (8,7) |
| `docs/method.md` | the mathematics: support conditions, hierarchical relaxation, audit of n10-d8 at N = 8, case split |
| `docs/results.md` | the original working log (phase 1 attempts and phase 2 result), kept as written |
| `docs/review_sonnet.md` | adversarial review of the encoder |
| `lean/` | `KrennGu63.lean`: three formal-conjectures N = 6 entries marked open that follow from the solved (6,3) case (see `lean/verdict.md`). Not part of the (8,6) proof. |
| `CONTEXT.md` | handoff notes from the session that produced the result |

## Reproducing

You need Python 3.11+, git, make and a C compiler.

```sh
pip install -r requirements.txt   # python-sat 1.9.dev25 (solver 'cd195' = CaDiCaL 1.9.5), numpy

./reproduce.sh 6x4    # (6,4) sanity: regenerate the CNF, compare sha256, prove and check it (seconds)
./reproduce.sh 290    # one (8,6) class end to end, any idx in 0..290 (about 6-10 min, 1-2 GB RAM)
```

On first use, `reproduce.sh` builds `drat-trim` and `lrat-check` into `tools/`, from a pinned drat-trim
commit. For an (8,6) class it then does the following:

- rebuilds the CNF;
- solves it with CaDiCaL, writing a DRAT proof of about 100–200 MB;
- checks the proof with drat-trim, writes LRAT and checks that with lrat-check;
- compares the variable and clause counts, the CNF sha256, the result and the drat-trim verdict with the
  committed line in `certs/summary.txt`.

Everything goes to `work/`, and the proof files are deleted at the end.

Encoder checks (seconds each, except the mutation test):

```sh
python3 src/emaps.py            # class counts 1, 2, 6, 13, 40 (brute force, n <= 6) and 291 for n = 8
python3 src/soundness_test.py   # corpus witnesses satisfy every constraint family
python3 src/pipeline_sanity.py  # (4,2): 6/6 SAT; (6,4): 40/40 UNSAT
python3 src/mutation_test2.py 4 2   # numerically realised random supports are all accepted (slow: tens of minutes)
```

To redo all 291 classes, run `python3 src/run_certs.py <workers> 0,1,...,290` and then
`python3 src/compile_results.py`. This takes about 33 CPU-hours in total. Each worker needs 1–2 GB of RAM and
up to about 400 MB of disk at a time.

kissat is optional. If it is on `PATH` or in `$KISSAT`, `src/certify.sh` uses it. Otherwise it uses CaDiCaL
through pysat.

### Reproduction check (2026-11-26, fresh environment)

Re-run from this repository with pysat 1.9.dev25 and drat-trim at commit `2e3b2dc`:

| run | result |
|---|---|
| (6,4) | CNF byte-identical to `sanity/n6_4.cnf.gz` (sha256 `c78c4df3…`). Fresh DRAT: drat-trim VERIFIED. LRAT: lrat-check VERIFIED. The committed LRAT also re-checks. |
| encoder tests | `emaps.py` OK; `soundness_test.py` all True; `pipeline_sanity.py` (4,2) 6/6 SAT and (6,4) 40/40 UNSAT |
| (8,6) class 290 | UNSAT. Vars, clauses, tops and CNF sha256 (`ea0289a0…`) match. DRAT (`0d660512…`) and LRAT (`c9392959…`) are byte-identical to the committed hashes. drat-trim VERIFIED, lrat-check VERIFIED, 414 s. |
| (8,6) class 0 | UNSAT. CNF sha256 (`8a74ed15…`) and DRAT sha256 (`daabe9d2…`) match. drat-trim VERIFIED, 633 s. |
| (8,6) class 10 | Run as `./reproduce.sh 10` in a fresh clone, which also built the tools. UNSAT. Vars, clauses, tops and CNF sha256 (`b65d6a8c…`) match, and the DRAT is byte-identical. drat-trim VERIFIED, lrat-check VERIFIED, 731 s. |
| mutation test | `mutation_test2.py 4 2` (default seed): 3 realised supports in 4000 trials, all accepted, none critical. The original log reports 15 realised and 4 critical (seed not recorded), so that count was not reproduced. No rejection was seen in either run. |

## Open directions

- (8,5) and (8,4) by the same method. There each vertex has two exceptions, so the split runs over loopless
  out-degree-2 digraphs on 8 vertices, which gives far more than 291 classes.
- (8,3) needs a method that works with the actual weight values, such as Gröbner bases or Nullstellensatz
  certificates. Support-only reasoning cannot see it: its relaxation is SAT (`docs/results.md`).
- A Lean or similar formal version needs a certificate thousands of times smaller.
