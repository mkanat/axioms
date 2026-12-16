import ReasonSpace.Foundations.Questions
import ReasonProblem.Numerals

/-! Induction from the contribution of one existing individual.

The class D in the comparison theorem is *arbitrary*. It is not
declared inductively, and no sequence of previous universes is supplied.
The one structural traversal is of a written space expression. -/
namespace ReasonProblem.Contribution
open ReasonSpace ReasonSpace.Paper
variable {I : Type} [Fintype I] {a b i : I} {x y : W I}

theorem at_most_whole (h : Valid x) (i : I) : x i ≤ 1 :=
  (Finset.single_le_sum (f := x) (fun j _ => h.nn j) (Finset.mem_univ i)).trans_eq h.mass

/-- Any way of establishing P from the results for all possible removals
of an outer member with zero contribution from i. -/
def Step (i : I) (P : W I → Prop) :=
  ∀ x, Valid x → 0 < x i →
    (∀ u y, Valid u → Valid y → u ≠ y → u i = 0 → x = pair u y → P y) → P x

/-- One occurrence anywhere in t suffices. The conclusion even applies to
a different participant x, as long as it has at least this contribution. -/
theorem follow (t : Term I) (P : W I → Prop) (step : Step i P) :
    0 < weights t i → ∀ x, Valid x → weights t i ≤ x i → P x := by
  classical
  induction t with
  | point j =>
    change 0 < atom j i → ∀ x, Valid x → atom j i ≤ x i → P x
    intro pos x hx bound
    apply step x hx (pos.trans_le bound)
    intro u y _ hy _ zero e
    rw [e,pair_apply,zero] at bound
    have ij : j = i := by by_contra ne; simp [ne] at pos
    rw [ij,atom_apply,ite_eq_left rfl] at bound
    have := at_most_whole hy i
    linarith
  | joint l r left right =>
    change 0 < pair (weights l) (weights r) i →
      ∀ x, Valid x → pair (weights l) (weights r) i ≤ x i → P x
    intro pos x hx bound
    apply step x hx (pos.trans_le bound)
    intro u y _ hy _ zero e
    rw [e,pair_apply,pair_apply,zero] at bound
    rw [pair_apply] at pos
    have h₁ := (valid_weights l).nn i
    have h₂ := (valid_weights r).nn i
    rcases lt_or_ge 0 (weights l i) with hl|hl
    · exact left hl y hy (by linarith)
    · exact right (by linarith) y hy (by linarith)

theorem removal (P : W I → Prop) (step : Step i P) (hx : Valid x) (pos : 0 < x i) :
    P x := by
  obtain ⟨t,rfl⟩ := hx.finite
  exact follow t P step pos _ hx le_rfl

/-- The two local alternatives. A declared pairing must be legal. -/
def Cases (a b : I) (D : W I → Prop) :=
  ∀ x, D x → x = atom b ∨ ∃ y, D y ∧ atom a ≠ y ∧ x = pair (atom a) y

omit [Fintype I] in
theorem apart {D : W I → Prop} (cases : Cases a b D) (ab : a ≠ b) (hx : D x) : x ≠ atom a := by
  rcases cases x hx with h|⟨y,_,ne,rfl⟩
  · exact h ▸ atom_inj.ne ab.symm
  intro eq
  apply ne
  apply Numerals.cancel (a := a)
  rw [pair_self,eq]

/-- This uses no closure, no generation hypothesis and no induction on D. -/
theorem induction_rule {D : W I → Prop}
    (ab : a ≠ b) (valid : ∀ x, D x → Valid x) (cases : Cases a b D)
    (P : W I → Prop) (base : P (atom b))
    (more : ∀ y, D y → atom a ≠ y → P y → P (pair (atom a) y))
    (hx : D x) : P x := by
  classical
  have v := valid x hx
  have other : ∃ i, 0 < x i ∧ i ≠ a := by
    by_contra! no
    exact apart cases ab hx (v.single a no)
  obtain ⟨i,pos,ne⟩ := other
  suffices D x → P x from this hx
  apply removal (i := i) (fun z => D z → P z) _ v pos
  intro z _ _ ih dz
  rcases cases z dz with rfl|⟨y,dy,h,rfl⟩
  · exact base
  exact more y dy h (ih (atom a) y (atom_valid a) (valid _ dy) h
    (by simp [ne.symm]) rfl dy)

/-- Names in the original two-role grammar. -/
def Named (a b : I) (x : W I) := ∃ t, Numerals.Numeral a b t ∧ weights t = x

theorem exact_range {D : W I → Prop} (ab : a ≠ b)
    (valid : ∀ x, D x → Valid x) (base : D (atom b))
    (more : ∀ y, D y → D (pair (atom a) y)) (cases : Cases a b D) :
    ∀ x, D x ↔ Named a b x := by
  intro x
  constructor
  · refine induction_rule ab valid cases (Named a b) ⟨_,.base,rfl⟩ ?_ (x := x)
    rintro y _ _ ⟨t,h,rfl⟩
    exact ⟨_,.more h,rfl⟩
  rintro ⟨t,h,rfl⟩
  induction h with
  | base => exact base
  | more _ ih => exact more _ ih

theorem named_laws (ab : a ≠ b) :
    (∀ x, Named a b x → Valid x) ∧ Named a b (atom b) ∧
    (∀ y, Named a b y → Named a b (pair (atom a) y)) ∧ Cases a b (Named a b) := by
  refine ⟨?_,⟨_,.base,rfl⟩,?_,?_⟩
  · rintro _ ⟨t,_,rfl⟩
    exact valid_weights t
  · rintro _ ⟨_,h,rfl⟩
    exact ⟨_,.more h,rfl⟩
  rintro _ ⟨t,h,rfl⟩
  cases h with
  | base => exact .inl rfl
  | @more t h =>
    refine .inr ⟨_,⟨t,h,rfl⟩,?_,rfl⟩
    intro e
    have pos := (Numerals.contribution ab h).1
    classical
    rw [← e] at pos
    simp [ab] at pos

end ReasonProblem.Contribution
