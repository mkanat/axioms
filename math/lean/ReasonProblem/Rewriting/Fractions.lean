import ReasonProblem.Rewriting.Arrange

/-! The contribution of a name is computed with the ratio arithmetic
of Collection numerals. No field, quotient or real-valued list.
Even the names absent from the spelling are accounted for. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

open Ratio CollectionRatioSyntax
variable [DecidableEq I]

def portion (i : I) : Term I → Ratio
  | .point a => whole (mark a i)
  | .joint l r => Formation.mean (portion i l) (portion i r)

theorem invariant (e : Regroup t u) (i : I) : portion i t ≃ᵣ portion i u := by
  induction e with
  | refl => exact same _
  | symm _ h => exact h.flip
  | trans _ _ a b => exact a.link b
  | inside _ _ h k => exact Formation.combine h k
  | keep => exact Formation.unchanged _
  | swap => exact Formation.swap _ _
  | exchange => exact Formation.exchange _ _ _ _

def scale := Attach.iterate one (fun q => q +ᵣ q)

theorem tally (i : I) (h : Level t n) :
    whole (hits i t) ≃ᵣ scale n *ᵣ portion i t := by
  induction t generalizing n with
  | point j =>
    have z : n = zero := h
    subst n
    exact (one_mul _).flip
  | joint l r a b =>
    obtain ⟨k,rfl,s,u⟩ := h
    apply (plus_whole _ _).flip.link
    apply ((a s).add (b u)).link
    apply (right_mul _ _ _).flip.link
    apply ((same _).mul (Formation.doubled _ _).flip).link
    exact (right_mul _ _ _).link (left_mul _ _ _).flip

theorem complete (h : ∀ i, portion i t ≃ᵣ portion i u) : Regroup t u := by
  obtain ⟨_,x,l,p⟩ := expand t
  obtain ⟨_,y,r,q⟩ := expand u
  obtain ⟨a,b,f,g,v,w⟩ := together p q
  refine (l.trans f).trans ((arrange v w ?_).trans (r.trans g).symm)
  intro i
  have j := (invariant (l.trans f) i).flip.link ((h i).link (invariant (r.trans g) i))
  have k := (tally i v).link (((same _).mul j).link (tally i w).flip)
  exact ((whole_le _ _).mp k.1).same ((whole_le _ _).mp k.2)

theorem criterion : Regroup t u ↔ ∀ i, portion i t ≃ᵣ portion i u := ⟨invariant,complete⟩

def Occurs (i : I) : Term I → Prop
  | .point j => j = i
  | .joint l r => Occurs i l ∨ Occurs i r

omit [DecidableEq I] in
theorem path (h : Regroup t u) (i : I) : Occurs i t ↔ Occurs i u := by
  induction h with
  | refl => exact Iff.rfl
  | symm _ a => exact a.symm
  | trans _ _ a b => exact a.trans b
  | inside _ _ a b => exact or_congr a b
  | keep => exact ⟨fun h => Or.elim h id id, .inl⟩
  | swap => exact or_comm
  | exchange =>
    constructor <;> rintro ((s|p)|(w|z))
    · exact .inl (.inl s)
    · exact .inr (.inl p)
    · exact .inl (.inr w)
    · exact .inr (.inr z)
    · exact .inl (.inl s)
    · exact .inr (.inl p)
    · exact .inl (.inr w)
    · exact .inr (.inr z)

theorem absent (h : ¬Occurs i t) : portion i t ≃ᵣ Ratio.none := by
  induction t with
  | point j =>
    rw [portion,mark,ite_eq_right (show j ≠ i from h)]
    exact same _
  | joint l r a b =>
    exact (Formation.combine (a fun p => h (.inl p)) (b fun p => h (.inr p))).link
      (Formation.unchanged _)

theorem occurs (h : Occurs i t) : Ratio.none <ᵣ portion i t := by
  induction t with
  | point j =>
    rw [portion,mark,ite_eq_left (show j = i from h)]
    exact one_pos
  | joint l r a b =>
    have f : Ratio.none <ᵣ portion i l +ᵣ portion i r :=
      Or.elim h (fun k => (a k).then_le (grow _ _)) (fun k => (b k).then_le (grow_right _ _))
    exact Formation.no_smaller ((none_add _).1.then_lt (f.then_le (Formation.doubled _ _).2))

end ReasonProblem.Rewriting
