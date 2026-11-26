# Krenn-Gu N=6: three corpus-open members from the solved (6,3) case — Lean check

Corpus: google-deepmind/formal-conjectures, `FormalConjectures/Paper/MonochromaticQuantumGraph.lean`.
Solved statement used as explicit hypothesis (proof external, algal/krenn-gu-6x3-certificate):
`eqSystem6_no_solution_d3 : ¬ ∃ W : WeightsN 6 3 ℂ, EqSystemN 6 3 W`  (category research solved).

Not part of the (8,6) proof. Checked in the original environment (the `run.sh` there is not included because
its paths do not exist here). To re-check, elaborate `KrennGu63.lean` after the corpus file in a Mathlib project.

Setup: one Lean process, Mathlib v4.35 imported at `.exported` level, preprocessed corpus file elaborated
(errors=0), then `KrennGu63.lean` (errors=0). Log: `check_log.txt`.

Lemmas, proved for the corpus's own definitions (`EdgeN`, `pmSumListAux`, `allEqual`, `EqSystemN`):
- (b) ring transfer `eqSystemN_map`: for any `f : α →+* β`, `EqSystemN N D W → EqSystemN N D (f ∘ W)`
  (via `pmSumListAux_map`, induction on the fuel); specialised to `Complex.ofRealHom` (`real_to_complex`).
- (a) colour monotonicity `eqSystemN_restrict`: for `D' ≤ D`, restricting `W` to edges whose endpoint
  colours lie in `Fin.castLE` of `Fin D'` gives `EqSystemN N D' (restrict W)`; key facts: the
  perfect-matching sum of the restriction at `ι` equals that of `W` at `castLE ∘ ι`, and `allEqual` is
  invariant under the injective `castLE`. Hence `no_solution_mono`.
The report's reading matched the definitions: `D` indexes the colour set `Fin D` of edge-endpoint labels,
no nonzero-weight requirement, colours enter only via `ι` in `mkEdge v u (ι v) (ι u)` and `allEqual ι`.

`#print axioms` for all three derived theorems: `[propext, Classical.choice, Quot.sound]` (no `sorryAx`);
`h63` is an explicit argument. `type_of%` examples confirm each conclusion is definitionally the corpus
statement (and `h63` the type of `eqSystem6_no_solution_d3`).

| corpus statement | verdict |
|---|---|
| `eqSystem6_no_solution_ge3` (ℂ, N=6, all D ≥ 3) | VERIFIED: follows from solved (6,3) via (a) |
| `eqSystem6_no_solution_d3_real` (ℝ, N=6, D=3) | VERIFIED: follows from solved (6,3) via (b) |
| `eqSystem6_no_solution_ge3_real` (ℝ, N=6, all D ≥ 3) | VERIFIED: follows from solved (6,3) via (b) then (a) |
