# Handoff: Krenn–Gu (8,6) — set up the new repo

Paste this file as the first message of the next session, or put it in the new repo's root as `CONTEXT.md`.

## Your job

1. **Set up a clean, standalone repo** from the Krenn–Gu material in Thync.
   - **Source:** `gnostrich/Thync`, branch `claude/focused-bell-mc9jas`, folder `krenn-gu/`. Every other part of
     Thync is already archived on the Thync branch `archive/thync-full-2026-11-26`.
   - **Copy, don't move.** Leave Thync as it is. Don't delete, rewrite or force-push any Thync branch.
   - **Bring over only the mathematics:**
     - the encoder;
     - the certification scripts;
     - the docs (`results.md`, `method.md`, `review_sonnet.md`, `certs/`, `solves/`);
     - `KrennGu63.lean`.
   - **Leave behind:** Thync's machinery (kernel, markets, harness, secretary integration and so on) and stray
     logs. None of it is needed.
2. **Make the repo self-explanatory** for an outside mathematician such as Rishikesh Gajjala:
   - a README with the claim, the proof structure, the trust boundary and how to reproduce;
   - a `requirements.txt`;
   - one script that regenerates and checks a single class end to end.
3. **Sanity-check that it reproduces.** Build the tools, regenerate the (6,4) run and one (8,6) class, and make sure
   the drat-trim result and CNF sha256 match `certs/summary.txt`. Don't re-run all 291 classes (about 33 CPU-hours).

Keep the work minimal: no new frameworks, no CI unless asked, no admin overhead.

## The result

- **Claim:** there is no `W` with `EqSystemN 8 6 W` over any commutative ring without zero divisors, ℂ included.
  This is the equality case D = N−2 of the sharp bound D ≤ N−2, at N = 8.
- **Prior work:**
  - KitaKen1's hand argument covers even N ≥ 10, but its §2, §4, §6 and §8 fail at N = 8.
  - The case is not in google-deepmind/formal-conjectures.
- **Consequence:** combined with the known result, D ≤ N−3 for all even N ≥ 8.
- **Not covered:** (8,3), (8,4) and (8,5) are still open.

## Proof structure

1. **FULL anchors** (input): KitaKen1's kernel-checked Lean lemma `exists_fullColumnAt_domain`. For each root `r`
   and colour `c`, some neighbour's weight slice is nonzero only in column `c`.
2. **Hand argument** (`method.md` §8, C1–C4):
   - anchors are injective;
   - with D = N−2, exactly one neighbour `e(r)` is left over;
   - so `e` is a fixed-point-free map on 8 points;
   - WLOG `e` is one of **291** canonical classes (conjugation, `emaps.py`, OEIS A001373), and `a_0` is sorted by a
     colour permutation.
3. **Encoding** (`krenn_case.py`, `krenn_hier.py`, `fibre.py`; paper argument in `method.md` §2, §6, §8). Per class:
   - exact anchor clauses;
   - hierarchical "nonzero partial sum / no unique nonzero term" constraints for the 6 constant colourings and the
     exceptional-pair slice colourings;
   - the fibre block: NOUNIQ over the full fibre of every all-single-cell matching.
4. **Machine part:**
   - all 291 CNFs are UNSAT;
   - CaDiCaL 1.9.5 (via pysat) wrote a DRAT proof per class;
   - drat-trim: **291/291 VERIFIED**;
   - drat-trim → LRAT → lrat-check: 29/29 VERIFIED;
   - proofs were deleted after checking; the sha256 of every CNF and DRAT is in `certs/summary.txt`.

## Trust boundary (state it honestly everywhere)

- **Python encoder:** not formally verified. It is backed by:
  - the paper argument;
  - sanity runs: (6,4) is UNSAT in all 40 classes, and (4,2) is SAT;
  - corpus witnesses satisfying every constraint;
  - a mutation test;
  - an independent adversarial review (`review_sonnet.md`, no hole found).
- **No Lean proof.** Mathlib's `lrat_proof` checks (6,4) (1.3 MB LRAT) in about 250 s, but runs out of memory on a
  single trimmed (8,6) class (121k clauses, 36 MB LRAT).
- **Wording:** call it a "computer-assisted proof". Never "formally verified" or "Lean-proved".

## Reproducing

- **Python:** 3.11+ with `python-sat` (pysat 1.9.dev25 was used; solver name `cd195`) and `numpy`.
- **Tools:** build `drat-trim` and `lrat-check` from https://github.com/marijnheule/drat-trim (`make`). Put them in
  `attack/tools/` (`cert_case.py` expects that path).
- **kissat** is optional. `certify.sh` used it for the (6,4) and (8,7) sanity runs; change its hard-coded path.
- **Commands:**
  - one class: `python3 cert_case.py <idx> --keep [--lrat]`;
  - the per-class table: `compile_results.py`.
  - About 6 minutes and about 1–2 GB RAM per class; the DRAT is about 100 MB, so leave disk room.
- **Fixes needed when copying:**
  - Hard-coded paths: grep for `/home/user/krenn/attack` and `/usr/local/lib/python3.13` and make them relative.
  - Re-running a class appends a duplicate line to `certs/summary.txt`.

## Open next steps (only if the user asks)

- Short arXiv note on the (8,6) result.
- (8,5) and (8,4) by the same method. Each vertex then has 2 exceptions, so the split runs over loopless
  out-degree-2 digraphs on 8 vertices: far more classes than 291.
- (8,3) needs an algebraic method that works on the actual weights (Gröbner or Nullstellensatz). Support-only
  reasoning provably can't see it: the relaxation is SAT.
- A Lean or Palomar version needs a certificate thousands of times smaller.
- Optional: a formal-conjectures PR adding three mislabelled Krenn–Gu entries, proved in `KrennGu63.lean` from the
  solved (6,3) case.

## Rules

- **Don't post anything** (tweets, PRs, issues, Zulip) without the user's explicit OK.
- **External repos are read-only:** KitaKen1, google-deepmind/formal-conjectures, Palomar.
- **No secrets in files.**
- **Style:** plain short English, direct, no hedging filler, quick turnarounds. Be honest about novelty and limits.
