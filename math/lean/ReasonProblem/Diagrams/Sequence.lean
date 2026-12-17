import ReasonProblem.Diagrams.Choice

/-! Finite lists used in descriptions. All entries of a list are supplied. No
selection function is used. -/
namespace ReasonProblem.Diagrams.Extended
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Seq
variable {α β : Type} {s t : List α} {x y : α}

def Has (x : α) : List α → Prop
  | [] => False
  | a :: l => x = a ∨ Has x l

def append : List α → List α → List α
  | [],t => t
  | a :: l,t => a :: append l t

theorem join (x : α) (s t : List α) : Has x (append s t) ↔ Has x s ∨ Has x t := by
  induction s with
  | nil => exact ⟨Or.inr, fun h => h.resolve_left id⟩
  | cons a s ih =>
    refine (or_congr Iff.rfl ih).trans ?_
    exact ⟨fun h => h.elim (fun e => .inl (.inl e)) (Or.imp Or.inr id),
      fun h => h.elim (Or.imp id Or.inl) (fun e => .inr (.inr e))⟩

theorem single : Has x [y] ↔ x = y := ⟨fun h => h.resolve_right id, Or.inl⟩

def map (f : α → β) : List α → List β
  | [] => []
  | a :: s => f a :: map f s

theorem mapped (f : α → β) (b : β) (s : List α) :
    Has b (map f s) ↔ ∃ x, Has x s ∧ b = f x := by
  induction s with
  | nil => exact ⟨fun h => h.elim,fun ⟨_,h,_⟩ => h.elim⟩
  | cons a s ih =>
    constructor
    · rintro (e|h)
      · exact ⟨a,.inl rfl,e⟩
      obtain ⟨x,g,rfl⟩ := ih.mp h
      exact ⟨x,.inr g,rfl⟩
    rintro ⟨x,(rfl|h),rfl⟩
    · exact .inl rfl
    exact .inr (ih.mpr ⟨_,h,rfl⟩)

def Covers (E : α → α → Prop) (l : List α) (x : α) := ∃ y, Has y l ∧ E x y

theorem start {E : α → α → Prop} :
    Covers E (y :: s) x ↔ E x y ∨ Covers E s x := by
  constructor
  · rintro ⟨a,(rfl|h),g⟩
    · exact .inl g
    exact .inr ⟨a,h,g⟩
  rintro (h|⟨a,h,g⟩)
  · exact ⟨y,.inl rfl,h⟩
  exact ⟨a,.inr h,g⟩

theorem combined {E : α → α → Prop} :
    Covers E (append s t) x ↔ Covers E s x ∨ Covers E t x := by
  constructor
  · rintro ⟨y,h,g⟩
    exact ((join y s t).mp h).imp (fun p => ⟨y,p,g⟩) (fun p => ⟨y,p,g⟩)
  rintro (⟨y,h,g⟩|⟨y,h,g⟩)
  · exact ⟨y,(join _ _ _).mpr (.inl h),g⟩
  exact ⟨y,(join _ _ _).mpr (.inr h),g⟩

theorem finite_witnesses (P : α → β → Prop) (s : List α)
    (h : ∀ i, Has i s → ∃ b, P i b) :
    ∃ t : List β, (∀ i, Has i s → ∃ b, Has b t ∧ P i b) ∧
      ∀ b, Has b t → ∃ i, Has i s ∧ P i b := by
  induction s with
  | nil => exact ⟨[],fun _ e => e.elim,fun _ e => e.elim⟩
  | cons a s ih =>
    obtain ⟨b,k⟩ := h a (.inl rfl)
    obtain ⟨t,p,q⟩ := ih (fun i e => h i (.inr e))
    refine ⟨b :: t,?_,?_⟩
    · rintro i (rfl|e)
      · exact ⟨b,.inl rfl,k⟩
      obtain ⟨c,g,r⟩ := p _ e
      exact ⟨_,.inr g,r⟩
    rintro c (rfl|e)
    · exact ⟨_,.inl rfl,k⟩
    obtain ⟨i,g,r⟩ := q _ e
    exact ⟨_,.inr g,r⟩

end Seq

end ReasonProblem.Diagrams.Extended
