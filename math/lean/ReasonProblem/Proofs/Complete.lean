import ReasonProblem.Proofs.Pages
import ReasonProblem.Proofs.Sound

/-! Any proof in the given presentation is covered. Consequently a
single test on a proposed table length suffices for proof existence. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open ClassicalProof Derivation
namespace Complete
variable {R : Count → Prop} (h : ∀ r, Table.book.closed r R)
variable {V : Type} {s : Kind} {p : Claim Closed V s}
include h

theorem compute (a : Scope V) {x y : Expr V} (e : Equation x y) :
    P R a.length (equal (term a x) (term a y)) := by
  cases e with
  | addBase y => exact (base h (terms h a y)).2.2.1
  | mulBase y => exact (base h (terms h a y)).2.2.2
  | addStep x y => exact (equations h (terms h a x) (terms h a y)).2.1
  | mulStep x y => exact (equations h (terms h a x) (terms h a y)).2.2

theorem initial (a : Scope V) (e : Initial p) : P R a.length (claim a p) := by
  cases e with
  | @retain _ p _ q => exact (pair h (claims h a p) (claims h a q)).1
  | @distribute _ p _ q _ r => exact (three h (claims h a p) (claims h a q) (claims h a r)).1
  | @pair _ p _ q => exact (pair h (claims h a p) (claims h a q)).2.1
  | @left _ p _ q => exact (pair h (claims h a p) (claims h a q)).2.2.1
  | @right _ p _ q => exact (pair h (claims h a p) (claims h a q)).2.2.2.1
  | @first _ p _ q => exact (pair h (claims h a p) (claims h a q)).2.2.2.2.1
  | @second _ q _ p => exact (pair h (claims h a p) (claims h a q)).2.2.2.2.2
  | @cases _ p _ r _ q => exact (three h (claims h a p) (claims h a q) (claims h a r)).2
  | @falsehood _ p => exact (unary h (claims h a p)).1
  | universal p x =>
    have k := ((quantified h a.length (claim a.more p) (term a x) zero
      (claims h a.more p)).2.2 (terms h a x)).1
    rw [instanceAt] at k
    exact k
  | existential p x =>
    have k := ((quantified h a.length (claim a.more p) (term a x) zero
      (claims h a.more p)).2.2 (terms h a x)).2.1
    rw [instanceAt] at k
    exact k
  | @distributeAll _ q _ p =>
    have k := ((quantified h a.length (claim a.more p) (claim a q) zero
      (claims h a.more p)).2.1 (claims h a q)).1
    rw [weakened] at k
    exact k
  | @discharge _ p _ q =>
    have k := ((quantified h a.length (claim a.more p) (claim a q) zero
      (claims h a.more p)).2.1 (claims h a q)).2
    rw [weakened] at k
    exact k
  | refl x => exact (base h (terms h a x)).1
  | replace p x y =>
    have k := ((quantified h a.length (claim a.more p) (term a x) (term a y)
      (claims h a.more p)).2.2 (terms h a x)).2.2 (terms h a y)
    rw [instanceAt,instanceAt] at k
    exact k
  | equation d => exact compute h a d
  | @separate x => exact (base h (terms h a x)).2.1
  | @injective x y => exact (equations h (terms h a x) (terms h a y)).1
  | induction p =>
    have k := (quantified h a.length (claim a.more p) zero zero (claims h a.more p)).1
    rw [show start = term a .base from rfl,instanceAt,inductionAt] at k
    exact k

theorem includes (a : Scope V) (d : PA p) : P R a.length (claim a p) := by
  induction d with
  | initial e => exact initial h a e
  | remove q => exact (unary h (claims h a q)).2
  | @apply _ _ _ q r _ _ f g =>
    exact applyAt h (claims h a q) (claims h a r) (f a) (g a)
  | @close _ _ q _ f => exact close h a.length (claim a.more q) (f a.more)

end Complete

theorem proof_iff {V : Type} (a : Scope V) {s : Kind} (p : Claim Closed V s) :
    Table.book.Derived (line .proved a.length (claim a p)) ↔ Nonempty (PA p) :=
  ⟨Sound.accepts a p,fun ⟨d⟩ => (Table.book.exact Typing.all_rows).mpr
    fun _ h => Complete.includes h a d⟩

end ReasonProblem.Numbering
