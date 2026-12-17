import ReasonProblem.Diagrams.VariableChanges

/-! Bind an arbitrary finite block of writing slots or predicate slots by
consecutive primitive quantifiers. Left slots are new, and right slots keep
their original meaning. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

inductive Block : Type → Type 1 where
  | nil : Block Empty
  | more {I} (b : Block I) : Block (Option I)

variable {I J A B N V : Type}
open Sum

def noneLeft {N : Type} : Empty ⊕ N → N := Sum.elim Empty.elim id

def optionLeft {I N : Type} : Option I ⊕ N → Option (I ⊕ N)
  | .inl none => none
  | .inl (some i) => some (.inl i)
  | .inr n => some (.inr n)

def blockN : {I : Type} → Block I → Sentence (I ⊕ N) V → Sentence N V
  | _,.nil,p => reletter noneLeft id p
  | _,.more b,p => blockN b (.allN (reletter optionLeft id p))

def blockP : {J : Type} → Block J → Sentence N (J ⊕ V) → Sentence N V
  | _,.nil,p => reletter id noneLeft p
  | _,.more b,p => blockP b (.allP (reletter id optionLeft p))

def tail {I Z : Type} (u : Option I → Z) (i : I) := u (some i)

theorem front {I N Z : Type} (x : Z) (v : I → Z) (ρ : N → Z) :
    ∀ i, place (Sum.elim v ρ) x (optionLeft i) = Sum.elim (place v x) ρ i := by
  rintro ((_ | i) | j) <;> rfl

theorem frontAll {I N Z : Type} (u : Option I → Z) (ρ : N → Z) :
    ∀ i, place (Sum.elim (tail u) ρ) (u none) (optionLeft i) = Sum.elim u ρ i := by
  rintro ((_ | i) | j) <;> rfl

theorem blockSigns (b : Block I) (p : Sentence (I ⊕ N) V) (ρ : N → Word) (δ : V → Sign) :
    Means (blockN b p) ρ δ ↔ ∀ x : I → Word, Means p (Sum.elim x ρ) δ := by
  induction b with
  | nil =>
    have e (x : Empty → Word) : Means (blockN .nil p) ρ δ ↔ Means p (Sum.elim x ρ) δ := by
      apply relettered p noneLeft id _ (fun _ => rfl)
      rintro (i|j)
      · exact i.elim
      exact rfl
    exact ⟨fun h x => (e x).mp h,fun h => (e Empty.elim).mpr (h _)⟩
  | more b ih =>
    apply (ih (.allN (reletter optionLeft id p))).trans
    constructor
    · intro h x
      exact (relettered p optionLeft id (frontAll x ρ) (fun _ => rfl)).mp
        (h (tail x) (x none))
    intro h y t
    exact (relettered p optionLeft id (front t y ρ) (fun _ => rfl)).mpr (h (place y t))

theorem blockPredicates (b : Block J) (p : Sentence N (J ⊕ V)) (ρ : N → Word)
    (δ : V → Sign) : Means (blockP b p) ρ δ ↔ ∀ x : J → Sign, Means p ρ (Sum.elim x δ) := by
  induction b with
  | nil =>
    have e (x : Empty → Sign) : Means (blockP .nil p) ρ δ ↔ Means p ρ (Sum.elim x δ) := by
      apply relettered p id noneLeft (fun _ => rfl)
      rintro (i|j)
      · exact i.elim
      exact rfl
    exact ⟨fun h x => (e x).mp h,fun h => (e Empty.elim).mpr (h _)⟩
  | more b ih =>
    apply (ih (.allP (reletter id optionLeft p))).trans
    constructor
    · intro h x
      exact (relettered p id optionLeft (fun _ => rfl) (frontAll x δ)).mp
        (h (tail x) (x none))
    intro h y t
    exact (relettered p id optionLeft (fun _ => rfl) (front t y δ)).mpr (h (place y t))

end Henkin

end ReasonProblem.Diagrams.Reflection
