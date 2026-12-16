import ReasonProblem.Signed.Product

/-! An executable reciprocal uses a finite sign witness. The program
is independent of which witness establishes the separation. -/
namespace ReasonProblem.Measure.Balance
open Current CollectionRatioSyntax MeasureNotation BalanceNotation
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Credit (x : Balance) where
  i : Count
  j : Count
  gap : x.debit.hi i <ᵣ x.credit.lo j

variable {x y u v : Balance}

theorem credit_iff (x : Balance) : Nonempty (Credit x) ↔ nil <ₛ x :=
  ⟨fun ⟨h⟩ => (positive _).mpr ⟨_,_,h.gap⟩,
   fun e => let ⟨i,j,h⟩ := (positive x).mp e; ⟨⟨i,j,h⟩⟩⟩

namespace Credit
variable (h : Credit x)

def precision := Ratio.between (x.debit.hi h.i) (x.credit.lo h.j)

include h in
theorem request :
    x.debit.hi (Ratio.half h.precision) <ᵣ x.credit.lo (Ratio.half h.precision) := by
  let k := Ratio.half h.precision
  apply Ratio.Lt.of_not_le
  intro e
  have a : x.debit.hi k ≤ᵣ x.debit.hi h.i +ᵣ Ratio.eps k :=
    (x.debit.narrow k).chain ((x.debit.overlap _ _).add (Ratio.refl _))
  have b := (x.credit.overlap h.j k).chain
    ((x.credit.narrow k).chain ((e.chain a).add (Ratio.refl _)))
  exact (Ratio.gap h.gap).not_le (b.chain ((Ratio.assoc_add _ _ _).1.chain
    ((Ratio.refl _).add (Ratio.two_parts _).1)))

def sign : Name.Positive (x.credit -ₘ x.debit) :=
  ⟨h.precision,Ratio.sub_pos h.request⟩

def inverse := embed h.sign.reciprocal

theorem identity : x *ₛ h.inverse ≃ₛ unit :=
  let p := (credit_iff x).mp ⟨h⟩
  ((to_positive p.le).mul (same _)).link
    ((embed_mul _ _).link ((embed_same _ _).mpr h.sign.identity))

end Credit

inductive Nonzero (x : Balance) where
  | plus (p : Credit x)
  | minus (p : Credit x.neg)

theorem nonzero_iff (x : Balance) :
    Nonempty (Nonzero x) ↔ nil <ₛ x ∨ x <ₛ nil := by
  constructor
  · rintro ⟨p⟩
    cases p with
    | plus h => exact .inl ((credit_iff _).mp ⟨h⟩)
    | minus h => exact .inr ((neg_pos x).mp ((credit_iff _).mp ⟨h⟩))
  rintro (e|e)
  · obtain ⟨h⟩ := (credit_iff _).mpr e
    exact ⟨.plus h⟩
  obtain ⟨h⟩ := (credit_iff _).mpr ((neg_pos x).mpr e)
  exact ⟨.minus h⟩

def Nonzero.reciprocal : Nonzero x → Balance
  | .plus p => p.inverse
  | .minus p => p.inverse.neg

theorem Nonzero.identity (p : Nonzero x) : x *ₛ p.reciprocal ≃ₛ unit := by
  cases p with
  | plus h => exact h.identity
  | minus h => exact (neg_both x.neg h.inverse).link h.identity

theorem inverse_unique (h : x ≃ₛ y) (a : x *ₛ u ≃ₛ unit) (b : y *ₛ v ≃ₛ unit) : u ≃ₛ v :=
  (mul_unit _).flip.link (((same u).mul b.flip).link
    ((assoc_mul _ _ _).flip.link ((((flip_mul u y).link
      ((h.flip.mul (same u)).link a)).mul (same v)).link
        ((flip_mul _ _).link (mul_unit _)))))

theorem Nonzero.independent (p : Nonzero x) (q : Nonzero y) (h : x ≃ₛ y) :
    p.reciprocal ≃ₛ q.reciprocal := inverse_unique h p.identity q.identity

theorem divide (p : Nonzero x) (y : Balance) : (y *ₛ p.reciprocal) *ₛ x ≃ₛ y :=
  (assoc_mul _ _ _).link (((same _).mul ((flip_mul _ _).link p.identity)).link (mul_unit _))

end ReasonProblem.Measure.Balance
