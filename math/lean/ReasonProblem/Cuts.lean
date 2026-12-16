import ReasonProblem.Ratios
import ReasonProblem.Patterns
import Mathlib.Analysis.Real.Cardinality
import Mathlib.Algebra.Order.Archimedean.Real.Basic

/-! The order completion by rational questions. The first construction
of a least upper bound uses union of predicates on rationals. -/
namespace ReasonProblem.Numbers
noncomputable section

structure Cut where
  below : Set ℚ
  some : below.Nonempty
  missing : ∃ q, q ∉ below
  lower : ∀ {p q}, p < q → q ∈ below → p ∈ below
  openEnd : ∀ q ∈ below, ∃ r ∈ below, q < r

theorem below_inj : Function.Injective Cut.below := by
  rintro ⟨a,_,_,_,_⟩ ⟨b,_,_,_,_⟩ h
  change a = b at h
  cases h
  rfl

theorem lub (F : Set Cut) (nonempty : F.Nonempty)
    (upper : ∃ U : Cut, ∀ c ∈ F, c.below ⊆ U.below) :
    ∃ L : Cut, (∀ c ∈ F, c.below ⊆ L.below) ∧
      ∀ U : Cut, (∀ c ∈ F, c.below ⊆ U.below) → L.below ⊆ U.below := by
  obtain ⟨U,hu⟩ := upper
  obtain ⟨c,hc⟩ := nonempty
  obtain ⟨x,hx⟩ := c.some
  obtain ⟨z,hz⟩ := U.missing
  let L : Cut := {
    below := {q | ∃ a ∈ F, q ∈ a.below}
    some := ⟨x,c,hc,hx⟩
    missing := ⟨z,by rintro ⟨a,h,m⟩; exact hz (hu a h m)⟩
    lower := by rintro p q lt ⟨a,h,m⟩; exact ⟨a,h,a.lower lt m⟩
    openEnd := by
      rintro p ⟨a,h,m⟩
      obtain ⟨q,n,e⟩ := a.openEnd p m
      exact ⟨q,⟨a,h,n⟩,e⟩ }
  exact ⟨L, fun a h _ m => ⟨a,h,m⟩, by rintro V hv q ⟨a,h,m⟩; exact hv a h m⟩

/-- The reals first enter here, for comparison. -/
def lowerCut (r : ℝ) : Cut where
  below := {q | (q : ℝ) < r}
  some := exists_rat_lt r
  missing := by
    obtain ⟨q,h⟩ := exists_rat_gt r
    exact ⟨q,h.not_gt⟩
  lower := fun {p q} h m => lt_trans (Rat.cast_lt.mpr h) (show (q : ℝ) < r from m)
  openEnd := by
    intro q h
    obtain ⟨t,a,b⟩ := exists_rat_btwn (show (q : ℝ) < r from h)
    exact ⟨t,b,Rat.cast_lt.mp a⟩

theorem recognizes_order (r s : ℝ) :
    (lowerCut r).below ⊆ (lowerCut s).below ↔ r ≤ s := by
  refine ⟨fun sub => le_of_not_gt ?_, fun h q m => lt_of_lt_of_le (show (q : ℝ) < r from m) h⟩
  intro lt
  obtain ⟨q,h,g⟩ := exists_rat_btwn lt
  exact h.not_gt (sub (show q ∈ (lowerCut r).below from g))

theorem real_line : Function.Bijective lowerCut := by
  constructor
  · intro r s eq
    apply le_antisymm
    · exact (recognizes_order _ _).mp (by rw [eq])
    · exact (recognizes_order _ _).mp (by rw [eq])
  intro c
  let S : Set ℝ := (fun q : ℚ => (q : ℝ)) '' c.below
  have ne : S.Nonempty := c.some.image _
  have bd : BddAbove S := by
    obtain ⟨q,hq⟩ := c.missing
    refine ⟨(q : ℝ), ?_⟩
    rintro _ ⟨p,m,rfl⟩
    exact Rat.cast_le.mpr (le_of_not_gt fun h => hq (c.lower h m))
  refine ⟨sSup S, below_inj (Set.ext fun q => ?_)⟩
  change (q : ℝ) < sSup S ↔ _
  constructor
  · intro h
    obtain ⟨_,⟨p,m,rfl⟩,lt⟩ := exists_lt_of_lt_csSup ne h
    exact c.lower (Rat.cast_lt.mp lt) m
  intro m
  obtain ⟨p,h,lt⟩ := c.openEnd q m
  exact lt_of_lt_of_le (Rat.cast_lt.mpr lt) (le_csSup bd ⟨p,h,rfl⟩)

theorem finite_questions (a b : Cut) :
    a = b ↔ ∀ x : Ratio, value x ∈ a.below ↔ value x ∈ b.below := by
  refine ⟨by rintro rfl; simp, fun h => below_inj (Set.ext fun q => ?_)⟩
  simpa using h (write q)

/-- For any indexing of the rational questions, one coherent pattern
determines each cut. This does not assert a program for that pattern. -/
def observations (e : ℚ ≃ ℕ) (c : Cut) :=
  HF.all_patterns {i | e.symm i ∈ c.below}

theorem read_cut (e : ℚ ≃ ℕ) (c : Cut) (q : ℚ) :
    HF.Mem (e q) ((observations e c).code (e q + 1)) ↔ q ∈ c.below := by
  change e q ∈ HF.all_patterns.symm (HF.all_patterns {i | e.symm i ∈ c.below}) ↔ _
  simp

theorem cut_index : Nonempty (ℚ ≃ ℕ) := by
  let _ := Encodable.ofCountable ℚ
  let _ : Denumerable ℚ := Denumerable.ofEncodableOfInfinite ℚ
  exact ⟨Denumerable.eqv ℚ⟩

theorem unnameable {D : Type*} [Countable D] (decode : D → Cut) :
    ¬ Function.Surjective decode := by
  intro h
  have : Countable Cut := h.countable
  exact not_countable (Function.Injective.countable real_line.1)

end
end ReasonProblem.Numbers
