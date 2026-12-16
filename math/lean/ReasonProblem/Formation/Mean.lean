import ReasonProblem.Approximation.Inequality
import ReasonSpace.Foundations.Regrouping

/-! A test on written terms, before identifying descriptions by regrouping.
Use only the already verified arithmetic on spellings. In particular the
arithmetic used here never presupposes that two terms name distinct
participants. -/
namespace ReasonProblem.Formation
open ReasonSpace ReasonSpace.Paper Term Current Ratio CollectionRatioSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def halfUnit := eps (next zero)
def mean (x y : Ratio) := halfUnit *ᵣ (x +ᵣ y)
variable {x y u v : Ratio}

theorem twice : halfUnit +ᵣ halfUnit ≃ᵣ one := same_of_cross rfl

theorem doubled (x y : Ratio) : mean x y +ᵣ mean x y ≃ᵣ x +ᵣ y :=
  (left_mul _ _ _).flip.link ((twice.mul (same _)).link (one_mul _))

theorem smaller (h : x +ᵣ x ≤ᵣ y +ᵣ y) : x ≤ᵣ y :=
  Le.of_not_lt fun s => (s.add s.le).not_le h

theorem no_smaller (h : x +ᵣ x <ᵣ y +ᵣ y) : x <ᵣ y :=
  Lt.of_not_le fun s => h.not_le (s.add s)

theorem sum_iff : mean x y ≤ᵣ mean u v ↔ x +ᵣ y ≤ᵣ u +ᵣ v :=
  ⟨fun h => (doubled _ _).2.chain ((h.add h).chain (doubled _ _).1),
    fun h => (Ratio.refl _).mul h⟩

theorem combine (h : x ≃ᵣ u) (k : y ≃ᵣ v) : mean x y ≃ᵣ mean u v :=
  (same _).mul (h.add k)

theorem middle (h : x <ᵣ y) : x <ᵣ mean x y ∧ mean x y <ᵣ y :=
  ⟨no_smaller (((Ratio.refl x).add_lt h).then_le (doubled _ _).2),
    no_smaller ((doubled _ _).1.then_lt (h.add (Ratio.refl y)))⟩

theorem unchanged (x : Ratio) : mean x x ≃ᵣ x :=
  ⟨smaller (doubled _ _).1,smaller (doubled _ _).2⟩

theorem swap (x y : Ratio) : mean x y ≃ᵣ mean y x :=
  (same _).mul (flip_add _ _)

theorem exchange (x y u v : Ratio) :
    mean (mean x y) (mean u v) ≃ᵣ mean (mean x u) (mean y v) :=
  (same _).mul ((right_mul _ _ _).flip.link
    (((same _).mul (four x y u v)).link (right_mul _ _ _)))

theorem cancel (h : mean x y ≃ᵣ mean x v) : y ≃ᵣ v :=
  ⟨(sum_iff.mp h.1).remove_left,(sum_iff.mp h.2).remove_left⟩

end ReasonProblem.Formation
