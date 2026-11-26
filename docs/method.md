# Co-proof transfer: support-relaxation SAT method for Krenn–Gu `EqSystemN`

## 1. The corpus statement (exactly)

[google-deepmind/formal-conjectures](https://github.com/google-deepmind/formal-conjectures), `FormalConjectures/Paper/MonochromaticQuantumGraph.lean`:

* `EdgeN N D = {u v : Fin N, i j : Fin D}`, `WeightsN N D α = EdgeN N D → α`.
* `pmSumN N D W ι` = recursive matching sum on `[0,…,N-1]`: the head `v` is paired with each later `u`,
  the factor is `W (mkEdge v u (ι v) (ι u))`. So only edges with `u < v` are used, the first colour index
  belongs to the smaller vertex, and the weights for `u < v` are `N(N-1)/2 · D²` independent unknowns
  (no symmetry is imposed or needed).
* `EqSystemN N D W := ∀ ι : Fin N → Fin D, pmSumN N D W ι = if allEqual ι then 1 else 0`.

Writing `W_{uv}` for the `D×D` matrix `(a,b) ↦ W(u,v,a,b)` (`u<v`; `W_{vu} := W_{uv}ᵀ`):
`pmSumN W ι = Σ_{M perfect matching} Π_{uv∈M} W_{uv}(ι u, ι v)`.

Symmetries used: vertex permutations (KitaKen1 `relabelWeights_eqSystem`, with re-orientation of the
matrices), global colour permutations, ring homomorphisms (`EqSystemN.mapWeights`), and colour
restriction (`Fin D' ↪ Fin D` maps a `D`-solution to a `D'`-solution, so "no solution at `(N,D')`"
implies "no solution at `(N,D)` for all `D ≥ D'`").

## 2. Support conditions (n6-d4 method, read from the Lean4Web structured source)

Over an integral domain `K`, let `x(u,v,a,b) := [W(u,v,a,b) ≠ 0]` (Boolean). A matching product is nonzero
iff all its factors are nonzero (no zero divisors). Hence a solution forces:

* **MONO** (`hasMatching`): for each constant colouring, `pmSum = 1 ≠ 0`, so some perfect matching is
  fully supported.
* **NOUNIQ** (`noUniqueMatching`): for each non-constant colouring, `pmSum = 0`, so the number of fully
  supported matchings is not exactly 1 (one nonzero summand alone cannot vanish).
* **FULL** (`exists_fullColumnAt_domain`, kernel-checked in KitaKen1's repos, hypotheses `N ≥ 4`,
  `D ≥ 3`, any `CommRing`+`IsDomain`): for every root `r` and colour `c` there is a neighbour `u ≠ r` such
  that in `(rootColour, nbrColour) ↦ W_{ru}` column `c` is nonzero and all other columns vanish.
  (Proof idea: contract the equations against a generic moment vector at `r` and kernel vectors at the
  other vertices; the matching side vanishes, the GHZ side does not unless such a column exists.)
  Two colours cannot share the anchor neighbour, so anchors at a root are injective (`D ≤ N-1`).
* **SYM**: by a vertex permutation fixing 0, WLOG the anchor of colour `c` at root 0 is vertex `c+1`.

CNF (identical in shape to KitaKen1's `encodeLabel`): one variable per support cell; per colouring one
auxiliary `p_M ↔ ∧ x` for each of the `(N-1)!!` matchings; MONO = `∨ p_M`; NOUNIQ = `p_M → ∨_{M'≠M} p_{M'}`
for each `M`; FULL = selector per neighbour, `sel → ∨_a x(r,u,a,c)` and `sel → ¬x(r,u,a,b)` (`b≠c`),
`∨ sel`.

**Soundness**: any solution's support pattern (plus the induced `p`, selector values) satisfies every
clause. So UNSAT ⇒ no solution over any integral domain (C, R, Z, every field). **SAT is inconclusive**:
NOUNIQ only says "0 or ≥2 supported terms"; a model need not be realisable by actual weights.

For `N=8` there are `D^8` colourings × 105 matchings, too many to encode at once for `D=6`
(1.68M colourings), so NOUNIQ is added lazily (CEGAR): solve, scan all colourings against the model
(numpy), add the violated colourings, repeat. The final CNF contains only the colourings used, exactly as
KitaKen1's 189-label core does.

## 3. Sanity reproduction (`runs/`)

| case | expected | result |
|---|---|---|
| (4,2), (4,3), (6,2) | solutions exist (corpus witnesses) ⇒ must be SAT | SAT |
| (6,4) | KitaKen1 proved UNSAT (189 labels, 5244 clauses) | **UNSAT**, 16 CEGAR rounds, 483 non-mono colourings, 0.4 s |
| (6,3) | true over C (algal certificate), but needs more than supports | relaxation SAT |

## 4. Binomial-parity strengthening (new, sound over C/R and any domain of char ≠ 2)

In a support model, a monochromatic colouring with exactly one supported matching gives
`Π_M W = 1`; a non-monochromatic colouring with exactly two supported matchings gives
`Π_{M1} W = −Π_{M2} W`. These are binomial equations `x^{a_k} = (−1)^{b_k}` in nonzero unknowns. If some
integer vector `n` has `Σ n_k a_k = 0` and `Σ n_k b_k` odd, multiplying them gives `1 = −1`. This is
decided exactly (HNF of `[A | I]` over Z gives a basis of the integer left kernel) in `binomial.py`, and used as
a further lazy constraint: block "these colourings have exactly these supported sets".
(Remark: the parity contradiction needs char ≠ 2; FULL/MONO/NOUNIQ alone work in every domain.)

## 5. Route (i): extending the n10-d8 equality-case argument to (8,6)

The n10-d8 README argument (D = N−2, one exceptional neighbour `e(u)` per vertex) has two counting steps:

* §3–4: two unpaired vertices share ≥ `D−2 = N−4` isolated colours, while the digraph bound gives
  `|S| ≤ 2(N−2)/3`. Contradiction needs `N−4 > (2N−4)/3 ⇔ N > 8`. **At N=8: 4 ≤ 4, no contradiction.**
* §6: `|B| ≤ q + k/2 = N/2` bad colours, so clean colours `≥ D − N/2 = N/2 − 2`; §8 needs 3 clean colours
  `⇔ N ≥ 10`. **At N=8 only 2 clean colours are guaranteed.** With 2 clean colours §8 still works when the
  two clean matchings form ≥2 alternating cycles, but fails when they form one Hamiltonian 8-cycle.

So the hand argument does not transfer verbatim; N=8 is exactly the boundary where both counts are tight.
That is why the README restricts to N ≥ 10.

## 6. Hierarchical (shared sub-hafnian) relaxation — `krenn_hier.py` (hybrid route, coordinator request)

For `S ⊆ V` (`|S|` even) and a colouring `κ` of `S`, put `H(S,κ)` = sum over perfect matchings of `S`.
**Laplace expansion along any `w ∈ S`:** `H(S,κ) = Σ_{y∈S∖w} W(w,y,κw,κy)·H(S∖{w,y},κ)`. This holds because
the corpus `pmSumN` equals the plain sum over perfect matchings: group the matchings by the partner of `w`.
Booleans `z(S,κ) = [H(S,κ) ≠ 0]` are shared by every expansion that reaches `(S,κ)`. Over a domain:
`z=1 ⇒` some summand of each expansion is nonzero; `z=0 ⇒` no expansion has exactly one nonzero summand;
top level `z(V,ι) = [ι constant]`. This strictly strengthens NOUNIQ (§2). It contains the support shadow of
every two-vertex slice identity `P_κ(i,j) = W_{uv}(i,j)·H(V∖{u,v},κ) + Σ_x W_{ux}(i,κx)·H(V∖{u,x},κ[v↦j])`,
in particular n10-d8's `M(i,j)s_c + A_c(i)R_c(j) = [i=j=c]` with `s_c` and `R_c(j)` as shared `z`'s. That shadow
gives the rank-1 rectangle law for cells: `[M(i,j)∧s] ⇔ [A(i)∧R(j)]` off the target. It also contains the
§3 digraph lemma, given the two colourings it uses.
Sanity: (4,3), (6,2) SAT (witnesses exist); (6,4) UNSAT (3.9 s); (6,3) still SAT.

## 7. Audit of the n10-d8 README lemmas at N = 8, D = 6 (done by hand here)

| README step | N-dependence | status at (8,6) |
|---|---|---|
| §1 full columns, exception map `e(u)` | `exists_fullColumnAt_domain` needs N≥4, D≥3; one unselected neighbour because D = N−2 | valid (and implied by the FULL clauses) |
| §1 slice equation | any N; uses only FULL at `u` and `v = e(u)` | valid (re-derived) |
| §2 unpaired `u`: `M` vanishes outside row `r_u` | any N (FULL at `v`) | valid |
| §2 "every `c ≠ r_u` isolated at `u`" | slice at colour `c' ≠ r_u` gives `A_{c'}(c) = 0` (via `R_{c'}(c') ≠ 0`). For `c' = r_u`, `R_{r_u} ≡ 0` is not excluded by the slice alone; the README cites the priority rule | **not re-derived** (gap in my reconstruction; not used as a SAT constraint) |
| §3 common isolated colours: `x_c ≠ y_c`, digraph paths ≤ 2 edges, `|S| ≤ ⌊2(N−2)/3⌋` | any N | valid (re-derived: uses the constant-`c` colouring and the recolouring `u,y_c ↦ d`, `v,x_c ↦ f`; both factor through isolated entries and the same `H(V∖{u,v,x_c,y_c}, c) ≠ 0`). At N=8: `|S| ≤ 4`, equality ⇔ two disjoint 2-edge paths on the 6 other vertices |
| §4 two unpaired vertices impossible | needs `N−4 > ⌊2(N−2)/3⌋` | **fails at N=8** (4 vs 4). Everything later that cites §4 is unavailable at N=8: "e(u) paired for unpaired u", "selected columns at unpaired vertices pure", "distinct exceptional rows" |
| §5 mutual pairs (≤2 bad colours, ≥1 bad colour, exchange type) | algebra is N-free, but the "≥1 bad colour" case analysis ends with "every colour occurs twice among the 8 vertices of U" (N=10 specific); the "other type" uses §4 consequences | partially N-free; the case analysis must be redone at N=8 |
| §6 `|B| ≤ q + k/2` | uses §4–5 | clean colours ≥ `D − N/2 = 2` at N=8 (the README needs 3) |
| §7 clean-colour rules | uses §4 (unpaired structure) and an N-specific parity count ("involution on 7 vertices") | at N=8 the analogous count is on `N−3 = 5` vertices, still odd, so the step plausibly survives, but it rests on §4 |
| §8 three clean matchings ⇒ mixed matching | needs 3 clean colours | with 2 clean colours it fails exactly when the two clean matchings form one Hamiltonian 8-cycle |

So route (i) at N=8 needs two new hand arguments: the §4 equality configuration and the §8 Hamiltonian
8-cycle. It also needs the §2/§5 steps redone without the §4 consequences. I add no README lemma as a
SAT constraint beyond what the hierarchical relaxation already implies. Each lemma I re-derived is a
consequence of `EqSystemN` whose support shadow `krenn_hier` encodes automatically once the relevant colourings
are in the CNF, so nothing unverified enters the CNF.

## 8. Phase 2: exception-map case split + fibre block (`emaps.py`, `krenn_case.py`, `fibre.py`)

Every constraint below is a consequence of `EqSystemN 8 6 W` over an integral domain, plus the two
symmetry normalisations.

**(C1) FULL** (KitaKen1 `exists_fullColumnAt_domain`, kernel-checked, N ≥ 4, D ≥ 3).

**(C2) Anchor bijection and exception map (D = N−2).** Two colours cannot share a full-column neighbour at a root
(column `c` nonzero vs. column `c` zero). So at each root `r` the 6 colours have 6 distinct full-column
neighbours among the 7. Fix one such choice `a_r` per root; `e(r)` is the unselected neighbour. Encoded exactly:
`sel[r,c,u]` for `u ∈ V∖{r,e(r)}`, exactly one `u` per colour and exactly one colour per `u`, and
`sel[r,c,u] → (column c of W_{ru} nonzero ∧ other columns zero)`. Edges that are doubly selected become single-cell
by these clauses alone. We do NOT forbid `e(r)` from also being full-column (it can be when one `F_r(c)` has
2 elements).

**(C3) Case split / vertex symmetry.** Relabelling vertices maps solutions to solutions (KitaKen1
`relabelWeights_eqSystem`) and conjugates `e`. So it suffices to treat one representative of each conjugacy class of
fixed-point-free maps `e:[8]→[8]`: 291 classes (`emaps.py`). The canonical-form enumeration is cross-checked by
brute force for n ≤ 6 (1, 2, 6, 13, 40), and 291 matches OEIS A001373 for n=8 (recalled).

**(C4) Colour symmetry.** Permuting colours globally maps solutions to solutions, preserves `e`, and sends `a_r(c)` to
`a_r(τ⁻¹c)`. So WLOG `a_0(c)` = the c-th element of `sorted(V∖{0,e(0)})`.

**(C5) Hierarchical constraints** (§6) for: the 6 constant colourings; the "slice" colourings at the exceptional
pairs (all vertices except `u, e(u)` coloured `c`; `u, e(u)` arbitrary), 8·6·36 before deduplication; and
any further colourings added by CEGAR.

**(C6) Fibre block (`fibre.py`) = NOUNIQ for every colouring induced by an all-single-cell matching.** If every
edge of a perfect matching `M` has exactly one nonzero cell, `M` is supported at exactly one colouring `ι_M`. If
`ι_M` is non-constant, `pmSum(ι_M) = 0`, and the summand of `M` is nonzero, so some other matching `M'` must also be
supported at `ι_M`. **The encoding ranges over the full fibre.** `sup[M',M]` is defined for EVERY matching
`M' ≠ M` (all 104), and requires for each edge `uw ∈ M'∖M` only that some cell `(p,q)` of `uw` is present
(`x(u,w,p,q)`, any of the 36 cells, so multi-cell edges count) with `p = ι_M(u)`, `q = ι_M(w)`. Edges of `M'` that lie
in `M` are supported at `ι_M` by definition. So `OR_{M'} sup[M',M]` is exactly "another matching is supported at `ι_M`".
Auxiliaries: `one[e]` and `g[M]` carry full or lower-bound semantics (the guard fires whenever `M` is single-cell),
and all others are upper bounds (`colv`, `ok`, `sup`, `const`). The true values of any solution therefore satisfy
every clause.

**Tests.**
* Corpus witnesses (4,3), (4,2), (6,2): their exact supports satisfy FULL + hierarchical constraints for ALL colourings + fibre.
* Whole pipeline at (4,2) (D = N−2 with a known solution): every one of the 6 e-classes is SAT, i.e. not refuted.
* Whole pipeline at (6,4) (known no solution): all 40 e-classes UNSAT.
* Mutation test (`mutation_test2.py`): random supports with single-, multi- and zero-cell edges, realised by numerical
  complex solutions (LM residual < 1e-10, all supported values bounded away from 0). Each must be accepted. The test
  records whether a support exercises the critical situation: an all-single-cell matching whose fibre partners
  ALL use a multi-cell edge.

  A first run flagged a "bug" that turned out to be a test artefact: `realise.system` had dropped
  monochromatic equations with no supported matching, so the "solution" was not one. After the fix, every
  realised support was accepted, including one critical instance at (4,2).
* Mutation test result: at (4,2), 15 numerically realised random supports (zero/single/multi-cell edges, LM residual < 1e-10),
  4 of them exhibiting the critical situation — all accepted by hier + fibre (FULL not applicable at D=2). At (4,3) and (6,2) the random
  generator found no realisable mutated support in the time given (tests inconclusive there, no rejection observed).
