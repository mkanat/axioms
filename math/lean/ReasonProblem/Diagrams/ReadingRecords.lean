import ReasonProblem.Diagrams.ReadingTransitions

/-! A record in the extra sentence means precisely a possible table in the term
model. Finite coverage and one table for all inputs have different quantifier
order. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Change
open Sign Space

open Henkin

namespace Specification

variable {N V : Type} (S : Specification N V) (em : ClassicalCases) (ρ : N → Word) (δ : V → Sign)
  (i : Sign)

include em

theorem recordAt (d r : Sign) :
    Means S.record ρ (place (place (place δ i) d) r) ↔ (S.read i ρ δ).Good d r := by
  let ε := place (place (place δ i) d) r
  unfold record Policy.Good
  apply and_congr
  · apply forall_congr'
    intro x
    apply imp_congr Iff.rfl
    apply (existsRow _ _ em _).trans
    exact exists_congr fun j => and_congr (sliceAt _ _ _ _ _)
      (S.acceptsAt (ρ := ρ) (δ := δ) (σ := place ρ x) (ε := place ε j) (f := one)
        (g := fourMore) (fun _ => rfl) (fun _ => rfl) none)
  apply and_congr (imp_congr Iff.rfl (sliceAt _ _ _ _ _))
  refine forall_congr' fun a => forall_congr' fun x => imp_congr Iff.rfl (and_congr Iff.rfl ?_)
  apply (existsRow _ _ em _).trans
  apply exists_congr
  intro j
  apply (existsRow _ _ em _).trans
  refine exists_congr fun k => and_congr (sliceAt _ _ _ _ _) (and_congr (sliceAt _ _ _ _ _) ?_)
  exact S.playsAt (ρ := ρ) (δ := δ) (σ := place (place ρ a) x)
    (ε := place (place ε j) k) (f := two) (g := fiveMore)
    (fun _ => rfl) (fun _ => rfl) (one none) (one none) none

theorem finiteAt :
    Means S.finiteInputs ρ (place δ i) ↔ ∀ x, ∃ d r, (S.read i ρ δ).Good d r ∧ Has d x := by
  unfold finiteInputs
  refine forall_congr' fun x => ?_
  apply (existsRow _ _ em _).trans
  apply exists_congr
  intro d
  apply (existsRow _ _ em _).trans
  refine exists_congr fun r => and_congr ?_ Iff.rfl
  apply Iff.trans _ (S.recordAt em ρ δ i d r)
  exact relettered S.record one id (σ := place ρ x) (ρ := ρ)
    (fun _ => rfl) (fun _ => rfl)

theorem allAt :
    Means S.allInputs ρ (place δ i) ↔ ∃ d r, (S.read i ρ δ).Good d r ∧ ∀ x, Has d x := by
  unfold allInputs
  apply (existsRow _ _ em _).trans
  apply exists_congr
  intro d
  apply (existsRow _ _ em _).trans
  exact exists_congr fun r => and_congr (S.recordAt em ρ δ i d r) Iff.rfl

theorem iterateAt : Means S.iterate ρ δ := by
  intro u i k
  let P := S.read i ρ δ
  have h : P.CanContinue := ⟨k,(S.liveAt ρ δ i em).mp u⟩
  constructor
  · apply (S.finiteAt em ρ δ i).mpr
    intro x
    obtain ⟨_,d,r,g,m,_⟩ := Policy.covers em h x
    exact ⟨d,r,g,m⟩
  intro v
  have t : P.Determined := (S.determinedAt ρ δ i).mp
    ((relettered S.determined id one (ρ := ρ) (δ := δ) (σ := ρ) (ε := place δ i)
      (fun _ => rfl) (fun _ => rfl)).mp v)
  obtain ⟨r,w,_⟩ := Policy.history em h t
  obtain ⟨d,m,f⟩ := w.entire em
  exact (S.allAt em ρ δ i).mpr ⟨d,r,m,f⟩

theorem holds (a : Block N) (b : Block V) :
    Means (S.instanceAt a b) Empty.elim Empty.elim := by
  apply (forAllTuples a b _ _ _).mpr
  intro η
  apply Iff.mpr _ (S.iterateAt em η.n η.p)
  exact relettered S.iterate Sum.inl Sum.inl (readsFront η Empty.elim Empty.elim).1
    (readsFront η Empty.elim Empty.elim).2

end Specification

end Change

end ReasonProblem.Diagrams.Reflection
