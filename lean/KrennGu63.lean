/-
Three corpus-OPEN members of MonochromaticQuantumGraph.lean follow from the corpus-SOLVED
`eqSystem6_no_solution_d3` (¬ ∃ W : WeightsN 6 3 ℂ, EqSystemN 6 3 W), taken here as an explicit
hypothesis `h63` (its proof is external: algal/krenn-gu-6x3-certificate).
Elaborated after the corpus file (definitions EdgeN, WeightsN, mkEdge, vertices, allEqualList,
allEqual, pmSumListAux, pmSumList, pmSumN, EqSystemN are the corpus's own).
-/
namespace KrennGuCheck
open MonochromaticQuantumGraph

/-! ## (b) ring transfer -/

theorem pmSumListAux_map {α β : Type} [Semiring α] [Semiring β] (f : α →+* β) {N D : Nat}
    (W : WeightsN N D α) (ι : V N → Fin D) :
    ∀ (n : Nat) (L : List (V N)),
      pmSumListAux (fun e => f (W e)) ι n L = f (pmSumListAux W ι n L) := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    intro L
    match n, L with
    | 0, _ => simp [pmSumListAux]
    | 1, _ => simp [pmSumListAux]
    | _ + 2, [] => simp [pmSumListAux]
    | _ + 2, [_] => simp [pmSumListAux]
    | m + 2, v :: w :: ws =>
      simp only [pmSumListAux, map_list_sum, List.map_map]
      congr 1
      apply List.map_congr_left
      intro u _
      simp [ih m (by omega)]

theorem eqSystemN_map {α β : Type} [Semiring α] [Semiring β] (f : α →+* β) {N D : Nat}
    (W : WeightsN N D α) (h : EqSystemN N D W) : EqSystemN N D (fun e => f (W e)) := by
  intro ι
  have := congrArg f (h ι)
  unfold pmSumN pmSumList at *
  rw [pmSumListAux_map]
  rw [this]
  split <;> simp

theorem real_to_complex {N D : Nat} :
    (∃ W : WeightsN N D ℝ, EqSystemN N D W) → ∃ W : WeightsN N D ℂ, EqSystemN N D W :=
  fun ⟨W, hW⟩ => ⟨_, eqSystemN_map Complex.ofRealHom W hW⟩

/-! ## (a) colour monotonicity -/

/-- restrict a `D`-colour weighting to the first `D'` colours -/
def restrict {α : Type} {N D D' : Nat} (hD : D' ≤ D) (W : WeightsN N D α) : WeightsN N D' α :=
  fun e => W ⟨e.u, e.v, Fin.castLE hD e.i, Fin.castLE hD e.j⟩

theorem pmSumListAux_restrict {α : Type} [Semiring α] {N D D' : Nat} (hD : D' ≤ D)
    (W : WeightsN N D α) (ι : V N → Fin D') :
    ∀ (n : Nat) (L : List (V N)),
      pmSumListAux (restrict hD W) ι n L = pmSumListAux W (fun v => Fin.castLE hD (ι v)) n L := by
  intro n
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    intro L
    match n, L with
    | 0, _ => simp [pmSumListAux]
    | 1, _ => simp [pmSumListAux]
    | _ + 2, [] => simp [pmSumListAux]
    | _ + 2, [_] => simp [pmSumListAux]
    | m + 2, v :: w :: ws =>
      simp only [pmSumListAux]
      congr 1
      apply List.map_congr_left
      intro u _
      rw [ih m (by omega)]
      rfl

theorem allEqual_castLE {N D D' : Nat} (hD : D' ≤ D) (ι : V N → Fin D') :
    allEqual (fun v => Fin.castLE hD (ι v)) ↔ allEqual ι := by
  unfold allEqual allEqualList
  have : (fun v w : V N => Fin.castLE hD (ι v) = Fin.castLE hD (ι w)) =
      (fun v w : V N => ι v = ι w) := by
    funext v w
    exact propext (Fin.castLE_inj)
  rw [this]

theorem eqSystemN_restrict {α : Type} [Semiring α] {N D D' : Nat} (hD : D' ≤ D)
    (W : WeightsN N D α) (h : EqSystemN N D W) : EqSystemN N D' (restrict hD W) := by
  intro ι
  have := h (fun v => Fin.castLE hD (ι v))
  unfold pmSumN pmSumList at *
  rw [pmSumListAux_restrict, this]
  simp only [allEqual_castLE]

theorem no_solution_mono {α : Type} [Semiring α] {N D' : Nat}
    (h : ¬ ∃ W : WeightsN N D' α, EqSystemN N D' W) :
    ∀ D : Nat, D ≥ D' → ¬ ∃ W : WeightsN N D α, EqSystemN N D W :=
  fun _ hD ⟨W, hW⟩ => h ⟨_, eqSystemN_restrict hD W hW⟩

/-! ## The three corpus-open statements, from the solved (6,3) over ℂ -/

theorem eqSystem6_no_solution_ge3_of_h63
    (h63 : ¬ ∃ W : WeightsN 6 3 ℂ, EqSystemN 6 3 W) :
    ∀ D : Nat, D ≥ 3 →
      ¬ ∃ W : WeightsN 6 D ℂ, EqSystemN 6 D W :=
  no_solution_mono h63

theorem eqSystem6_no_solution_d3_real_of_h63
    (h63 : ¬ ∃ W : WeightsN 6 3 ℂ, EqSystemN 6 3 W) :
    ¬ ∃ W : WeightsN 6 3 ℝ, EqSystemN 6 3 W :=
  fun hR => h63 (real_to_complex hR)

theorem eqSystem6_no_solution_ge3_real_of_h63
    (h63 : ¬ ∃ W : WeightsN 6 3 ℂ, EqSystemN 6 3 W) :
    ∀ D : Nat, D ≥ 3 →
      ¬ ∃ W : WeightsN 6 D ℝ, EqSystemN 6 D W :=
  no_solution_mono (eqSystem6_no_solution_d3_real_of_h63 h63)

/-! statement-identity checks: the conclusions are syntactically the corpus statements -/
example (h63 : ¬ ∃ W : WeightsN 6 3 ℂ, EqSystemN 6 3 W) :
    type_of% @MonochromaticQuantumGraph.eqSystem6_no_solution_ge3 :=
  eqSystem6_no_solution_ge3_of_h63 h63
example (h63 : type_of% @MonochromaticQuantumGraph.eqSystem6_no_solution_d3) :
    type_of% @MonochromaticQuantumGraph.eqSystem6_no_solution_d3_real :=
  eqSystem6_no_solution_d3_real_of_h63 h63
example (h63 : type_of% @MonochromaticQuantumGraph.eqSystem6_no_solution_d3) :
    type_of% @MonochromaticQuantumGraph.eqSystem6_no_solution_ge3_real :=
  eqSystem6_no_solution_ge3_real_of_h63 h63

end KrennGuCheck

#print axioms KrennGuCheck.eqSystem6_no_solution_ge3_of_h63
#print axioms KrennGuCheck.eqSystem6_no_solution_d3_real_of_h63
#print axioms KrennGuCheck.eqSystem6_no_solution_ge3_real_of_h63
#print axioms KrennGuCheck.no_solution_mono
#print axioms KrennGuCheck.real_to_complex
