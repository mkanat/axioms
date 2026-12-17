import ReasonProblem.Diagrams.DifferenceFormulas

/-! Pairing and Foundation as written in the target language rule out one- and
two-step membership cycles. Thus no formula on the bare stock with Difference
and the Observer can supply the requested extensional membership on distinct
individuals. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Observer
open FiniteProof SetLanguage

open Space Coding

variable {D : Type}
def Test (R : D → D → Prop) (p : Formula Empty) := Holds Eq R p Empty.elim

theorem extensional {R : D → D → Prop} (k : Test R SetLanguage.extensionality) : Ext R :=
  fun x y h => k x y fun z => ⟨(h z).mp,(h z).mpr⟩

theorem noCycle {R : D → D → Prop} (p : Test R SetLanguage.pairing) (f : Test R SetLanguage.foundation) :
    NoShortLoop R := by
  intro a b l r
  obtain ⟨c,k⟩ := p a b
  have u : R a c := (k a).2 (.inl rfl)
  have v : R b c := (k b).2 (.inr rfl)
  obtain ⟨x,t,e⟩ := f c ⟨a,u⟩
  have m : x = a ∨ x = b := (k x).1 t
  rcases m with rfl|rfl
  · exact e b r v
  exact e a l u

theorem insufficient {s : Sign} {i j : Label s} (h : i.val ≠ j.val)
    (p : Formula (Triple Empty)) :
    let R := fromDifference (s := s) p
    ¬(Test R SetLanguage.extensionality ∧ Test R SetLanguage.pairing ∧ Test R SetLanguage.foundation) :=
  fun t => differentIsNotMembership h p (noCycle t.2.1 t.2.2) (extensional t.1)

theorem oneHere {s z i : Sign} (h : Listed s z) (e : s = .fork i .tip) : z = i := by
  cases h with
  | here => exact (Raw.parts e).1
  | more _ k => exact (initially _ ((Raw.parts e).2 ▸ k)).elim

theorem firstStage (i : Sign) :
    let t := Sign.fork i Sign.tip
    let a : Label t := ⟨i,.here _ _⟩
    let R := Seed (observer t)
    Test R SetLanguage.emptySet ∧ Ext R ∧ Single R (observer t) (individual a) ∧
      NoShortLoop R := by
  intro t a R
  refine ⟨⟨observer t,empty _⟩,?_,other (different a),?_⟩
  · apply (seedExt _).mpr
    · rintro (_|b) (_|c) l r
      · exact (l rfl).elim
      · exact (l rfl).elim
      · exact (r rfl).elim
      have u : ∀ z : Label t, z.val = i := fun z => oneHere z.property rfl
      exact congrArg some (Subtype.ext ((u b).trans (u c).symm))
    rintro (_|b)
    · exact .inl rfl
    exact .inr (different b)
  exact fun _ _ x y => y.2 x.1

end Observer

end ReasonProblem.Diagrams.Reflection
