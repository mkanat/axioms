import ReasonSpace.Ratios

/-! Selected steps of the counting arguments. The polynomial certificates
in the last theorem are hypotheses, constructed in Appendix B of the paper. -/
noncomputable section
namespace ReasonBounds
open ReasonSpace ReasonSpace.Paper

/-- Inside every open subinterval there is a promised input on which
every legal answer is small. -/
def Tiny (goal : ℝ → ℝ → Prop) : Prop :=
  ∀ a b ε : ℝ, 0 ≤ a → a < b → b ≤ 1 → 0 < ε →
    ∃ t ∈ Set.Ioo a b, ∀ y, goal t y → y < ε

/-- Work on a connected part of the small neighborhood from Appendix A.
Off the promised inputs the goal relation can allow every output. -/
theorem isolated {goal : ℝ → ℝ → Prop} (small : Tiny goal)
    {E : Type} [TopologicalSpace E] {s : Set E} (conn : IsPreconnected s)
    {t y : E → ℝ} (ct : ContinuousOn t s) {ε : ℝ} (ep : 0 < ε)
    (valid : ∀ z ∈ s, t z ∈ Set.Icc (0:ℝ) 1 ∧ goal (t z) (y z) ∧ ε ≤ y z)
    {p q : E} (hp : p ∈ s) (hq : q ∈ s) : t p = t q := by
  have le {x z : E} (hx : x ∈ s) (hz : z ∈ s) : t x ≤ t z := by
    by_contra! h
    obtain ⟨r,hr,hit⟩ := small _ _ _ (valid z hz).1.1 h (valid x hx).1.2 ep
    obtain ⟨u,hu,rfl⟩ := conn.intermediate_value hz hx ct (Set.Ioo_subset_Icc_self hr)
    exact (not_lt.mpr (valid u hu).2.2) (hit _ (valid u hu).2.1)
  exact le_antisymm (le hp hq) (le hq hp)

/-- A legal comparison on the line is determined by the two factors.
The theorem includes arbitrary permissible Collection participants. -/
theorem factors {I : Type} [Fintype I] {s : Laws I} {p : I → ℝ}
    (hp : RepresentsAll p s) {u v w : W I} (h : Ask u v w) :
    let a := mark p u - mark p v
    let b := mark p u - mark p w
    s.r u v w ↔ (a-b)*(a+b) ≤ 0 := by
  dsimp only
  rw [hp.weak h,← dist_sq_le,Real.dist_eq,Real.dist_eq,sq_abs,sq_abs,
    ← sub_nonpos,show ∀ a b : ℝ, a^2-b^2 = (a-b)*(a+b) from fun a b => by ring]

/-- Coordinates of every fixed expression interpolate with the individuals. -/
theorem interpolate {I : Type} [Fintype I] (p q : I → ℝ) (u : W I) (a : ℝ) :
    mark (fun i => (1-a)*p i+a*q i) u = (1-a)*mark p u+a*mark q u := by
  simp only [mark,smul_eq_mul,Finset.mul_sum,← Finset.sum_add_distrib]
  exact Finset.sum_congr rfl fun i _ => by ring

/-- Once the refined records separate inputs, count their padded sign pairs. -/
theorem line_count {L q : ℕ} (record : Fin L → Fin q → Fin 3 × Fin 3)
    (sep : Function.Injective record) : L ≤ 9^q := by
  simpa using Fintype.card_le_of_injective record sep

/-- One nonzero univariate polynomial for each padded read record.
The input values may occur under multiple records. -/
theorem count_roots {L r k d : ℕ}
    (t : Fin L → ℝ) (inj : Function.Injective t)
    (cert : (Fin r → Fin 3) → Polynomial ℝ)
    (ne : ∀ i, cert i ≠ 0) (deg : ∀ i, (cert i).natDegree ≤ 5^(1+d*k))
    (hit : ∀ j, ∃ i, (cert i).IsRoot (t j)) : L ≤ 3^r * 5^(1+d*k) := by
  classical
  let all := Finset.univ.prod cert
  have nz : all ≠ 0 := Finset.prod_ne_zero_iff.mpr (fun i _ => ne i)
  have sub : (Finset.univ.image t).val ⊆ all.roots := by
    intro x hx
    obtain ⟨j,_,rfl⟩ := Finset.mem_image.mp (show x ∈ Finset.univ.image t from hx)
    obtain ⟨i,hi⟩ := hit j
    apply (Polynomial.mem_roots nz).mpr
    rw [Polynomial.IsRoot.def,show all = _ from rfl,Polynomial.eval_prod]
    exact Finset.prod_eq_zero (Finset.mem_univ i) hi
  have card := Polynomial.card_le_degree_of_subset_roots sub
  rw [Finset.card_image_of_injective _ inj,Finset.card_univ,Fintype.card_fin] at card
  refine card.trans ((Polynomial.natDegree_prod_le _ _).trans ?_)
  have upper := Finset.sum_le_sum (s := Finset.univ) (fun i _ => deg i)
  simpa using upper

end ReasonBounds
