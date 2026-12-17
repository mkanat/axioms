import ReasonProblem.Diagrams.AllButFoundation

/-! Case splits at the objects of the old model follow from its
own sentences, using the two-set deduction. Use a formula for a transposition
to obtain a value without choosing one of its names. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

variable {U : Universe} {V : Type}

def objects (U : Universe) : Candidate := ⟨Obj U,Equal,Mem⟩

theorem objectLaws (U : Universe) : Deduction.Equality (objects U) :=
  ⟨Equal.refl,Equal.symm,Equal.trans,fun _ _ e _ => ⟨memEq e (.refl _),memEq (.refl _) e⟩⟩

theorem Full.casesAt (h : Full U) (p : Formula V) (ρ : V → Obj U) :
    Holds Equal Mem p ρ ∨ ¬Holds Equal Mem p ρ :=
  Splits.internally (objectLaws U) h p ρ

theorem Full.eqCases (h : Full U) (x y : Obj U) : x ≈ᵛ y ∨ ¬x ≈ᵛ y :=
  h.casesAt (.equal (some none) none) (place (place Empty.elim x) y)

structure Switch (U : Universe) where
  l : Obj U
  r : Obj U
  apart : ¬l ≈ᵛ r
  full : Full U

namespace Switch

variable (S : Switch U)

def Changes (x y : Obj U) :=
  x ≈ᵛ S.l ∧ y ≈ᵛ S.r ∨ x ≈ᵛ S.r ∧ y ≈ᵛ S.l ∨
    (¬x ≈ᵛ S.l ∧ ¬x ≈ᵛ S.r) ∧ y ≈ᵛ x

theorem unique (x : Obj U) : Unique (S.Changes x) := by
  constructor
  · rcases S.full.eqCases x S.l with l|l
    · exact ⟨_,.inl ⟨l,.refl _⟩⟩
    rcases S.full.eqCases x S.r with r|r
    · exact ⟨_,.inr (.inl ⟨r,.refl _⟩)⟩
    exact ⟨_,.inr (.inr ⟨⟨l,r⟩,.refl _⟩)⟩
  rintro a b (⟨l,u⟩|⟨r,u⟩|⟨⟨l,r⟩,u⟩) (⟨g,v⟩|⟨k,v⟩|⟨⟨g,k⟩,v⟩)
  · exact u.trans v.symm
  · exact (S.apart (l.symm.trans k)).elim
  · exact (g l).elim
  · exact (S.apart (g.symm.trans r)).elim
  · exact u.trans v.symm
  · exact (k r).elim
  · exact (l g).elim
  · exact (r k).elim
  exact u.trans v.symm

def swap (x : Obj U) := describe _ (S.unique x)

theorem formula : Relation S.Changes := by
  intro C f g u v
  have l := u.eq (.param S.l)
  have r := u.eq (.param S.r)
  exact (l.and (v.eq (.param S.r))).or ((r.and (v.eq (.param S.l))).or
    ((l.not.and r.not).and (v.eq u)))

end Switch

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
