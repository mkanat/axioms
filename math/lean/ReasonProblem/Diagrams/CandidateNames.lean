import ReasonProblem.Diagrams.TestedAxioms

/-! Representing the descriptions of an arbitrary candidate by predicate
letters suffices. The relation giving the names can be many-to-many, subject to
the displayed uniqueness up to interpreted equality. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

open Target SetProof

namespace Candidate

structure Names (B : Candidate) where
  describes : Sign → B.D → Prop
  onto : ∀ x, ∃ i, describes i x
  respects : ∀ {i j x}, Agree i j → describes i x → describes j x
  only : ∀ {i x y}, describes i x → describes i y → B.eq x y
  valid : Express1 (fun i => ∃ x, describes i x)
  incidence : Express2 (fun i j => ∃ x y, describes i x ∧ describes j y ∧ B.mem x y)

namespace Names
variable {B : Candidate} (N : B.Names) (h : B.Sound)

def names (i : Sign) (x : Obj (B.universeOf h)) :=
  ∃ a, N.describes i a ∧ read h a ≈ᵛ x

theorem atOne (i : Sign) :
    (∃ a, N.describes i a) ↔ ∃ x, N.names h i x := by
  refine ⟨fun ⟨a,k⟩ => ⟨_,a,k,.refl _⟩,?_⟩
  rintro ⟨_,a,k,_⟩
  exact ⟨a,k⟩

theorem atTwo (i j : Sign) :
    (∃ a b, N.describes i a ∧ N.describes j b ∧ B.mem a b) ↔
      ∃ x y, N.names h i x ∧ N.names h j y ∧ x ∈ᵛ y := by
  constructor
  · rintro ⟨a,b,p,q,e⟩
    exact ⟨_,_,⟨a,p,.refl _⟩,⟨b,q,.refl _⟩,(memberAt h a b).mp e⟩
  rintro ⟨x,y,⟨a,p,m⟩,⟨b,q,n⟩,e⟩
  exact ⟨a,b,p,q,(memberAt h a b).mpr (e.change m.symm n.symm)⟩

def chart : Chart (B.universeOf h) where
  code := N.names h
  cover := by
    intro x
    obtain ⟨a,e⟩ := represents h x
    obtain ⟨i,p⟩ := N.onto a
    exact ⟨i,a,p,e⟩
  respects := fun e ⟨a,t,k⟩ => ⟨a,N.respects e t,k⟩
  only := fun ⟨a,t,k⟩ ⟨b,u,l⟩ =>
    k.symm.trans (((equalAt h a b).mp (N.only t u)).trans l)
  domain := fun k => (N.valid k).change (fun _ => N.atOne h _)
  incidence := fun k l => (N.incidence k l).change (fun _ => N.atTwo h _ _)

theorem excluded (em : Space.ClassicalCases) (B : Candidate) (N : B.Names)
    (s : B.Substitution) (f : ∀ p, Tested p → B.Tests p) : False := by
  have h : B.Sound := ⟨s,f _ .ext⟩
  have g : Fragment (B.universeOf h) :=
    fragment (fun p t => (tested h p).mp (f p t))
  exact (N.chart h).impossible em

end Names
end Candidate

end Henkin

end ReasonProblem.Diagrams.Reflection
