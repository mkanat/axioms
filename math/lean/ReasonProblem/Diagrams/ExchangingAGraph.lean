import ReasonProblem.Diagrams.TheNewGraphLanguage

/-! Given the old selector on the exchanged family, use Replacement
to form the new ordered pairs. No choice of representatives from the model
is required in the metatheory. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

variable {U : Universe} [Fragment U]

namespace Exchange
variable (J : Exchange U)

variable {a g v x y : Obj U}

def Gives (g x y : Obj U) := J.inside y x ∧ Edge g (J.turn x) y

def Sends (g x v : Obj U) := ∃ y, J.Gives g x y ∧ v ≈ᵛ J.couple x y

def Selector (a g : Obj U) := ∀ x, J.inside x a →
    ∃ y, J.Gives g x y ∧ ∀ z, J.Gives g x z → z ≈ᵛ y

theorem sendsFormula (g : Obj U) : Relation (J.Sends g) := by
  intro C f v u k
  unfold Sends Gives
  apply Says.existsOne
  have y := Term.here C
  exact ((J.member y u.old).and ((Term.param g).edge (J.term u.old) y)).and
    (k.old.eq (J.coupleTerm u.old y))

theorem selects (h : Full U) (a : Obj U) (s : ∀ x, J.inside x a → ∃ y, J.inside y x) :
    ∃ g, J.Selector a g := by
  have d : ∀ b, b ∈ᵛ J.image h (J.turn a) → ∃ y, y ∈ᵛ b := by
    intro b u
    obtain ⟨y,t⟩ := s _ ((J.imageAt h).mp u)
    exact ⟨y,J.back.mp t⟩
  obtain ⟨g,t⟩ := oldChoices h _ d
  refine ⟨g,fun x k => ?_⟩
  obtain ⟨y,u,v,w⟩ := t _ ((J.turnIn h).mpr k)
  exact ⟨y,⟨u,v⟩,fun z e => w z e.2⟩

theorem collectsGraph (h : Full U) (s : J.Selector a g) :
    ∃ f, ∀ z, J.inside z f ↔ ∃ x, J.inside x a ∧ J.Sends g x z := by
  have d : TotalSingle Equal Mem (J.Sends g) (J.turn a) := by
    intro x m
    obtain ⟨y,u,v⟩ := s x m
    refine ⟨⟨_,y,u,.refl _⟩,?_⟩
    rintro z t ⟨r,l,e⟩ ⟨q,k,w⟩
    exact e.trans ((J.coupleEq (.refl _) ((v _ l).trans (v _ k).symm)).trans w.symm)
  obtain ⟨t,k⟩ := h.replaces (J.sendsFormula g) _ d
  exact ⟨J.turn t,fun z => J.back.trans (k z)⟩

theorem recognizes (t : J.Sends g x (J.couple a y)) : J.Gives g a y := by
  obtain ⟨b,⟨l,r⟩,e⟩ := t
  obtain ⟨p,q⟩ := J.coupleInj e
  exact ⟨(J.agree q p).mpr l,(edgeEq (.refl _) (J.congr p) q).mpr r⟩

end Exchange

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
