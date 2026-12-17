import ReasonProblem.Diagrams.TheImageUnderAnExchange

/-! Recover both inputs of the new ordered pair. A graph used in
Choice must be expressed using this ordered pair, since the old pair may
have a different meaning after the exchange. -/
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

variable {a b x y z : Obj U} {C : Context U} {f g : C.X → Obj U}

def two (x y : Obj U) := J.turn (pair x y)
def couple (x y : Obj U) := J.two (J.two x x) (J.two x y)

theorem twoAt : J.inside z (J.two x y) ↔ z ≈ᵛ x ∨ z ≈ᵛ y :=
  J.back.trans pairAt

theorem bothInputs (x y : Obj U) : J.inside x (J.two x y) ∧ J.inside y (J.two x y) :=
  ⟨J.twoAt.mpr (.inl (.refl _)),J.twoAt.mpr (.inr (.refl _))⟩

theorem twoEq (e : x ≈ᵛ a) (t : y ≈ᵛ b) : J.two x y ≈ᵛ J.two a b :=
  J.congr (pairEq e t)

theorem coupleEq (e : x ≈ᵛ a) (t : y ≈ᵛ b) : J.couple x y ≈ᵛ J.couple a b :=
  J.twoEq (J.twoEq e e) (J.twoEq e t)

theorem twoTerm (k : Term C f) (l : Term C g) : Term C (fun w => J.two (f w) (g w)) :=
  J.term (k.pair l)

theorem coupleTerm (k : Term C f) (l : Term C g) :
    Term C (fun w => J.couple (f w) (g w)) :=
  J.twoTerm (J.twoTerm k k) (J.twoTerm k l)

theorem both (h : J.inside z (J.couple x y)) : J.inside x z :=
  (J.twoAt.mp h).elim
    (fun e => (J.agree (.refl x) e).mpr (J.bothInputs _ _).1)
    (fun e => (J.agree (.refl x) e).mpr (J.bothInputs _ _).1)

theorem either {v : Obj U} (h : J.inside z v) (k : J.inside v (J.couple x y)) :
    z ≈ᵛ x ∨ z ≈ᵛ y := by
  rcases J.twoAt.mp k with e|e
  · have t := J.twoAt.mp ((J.agree (.refl _) e).mp h)
    exact .inl (t.elim id id)
  exact J.twoAt.mp ((J.agree (.refl _) e).mp h)

theorem coupleInj (e : J.couple x y ≈ᵛ J.couple a b) : x ≈ᵛ a ∧ y ≈ᵛ b := by
  have l := J.twoAt.mp (J.both ((J.agree (.refl _) e).mpr (J.bothInputs _ _).1))
  have p : x ≈ᵛ a := l.elim id id
  refine ⟨p,?_⟩
  rcases J.either (J.bothInputs _ _).2
      ((J.agree (.refl _) e).mp (J.bothInputs _ _).2) with h|h
  · rcases J.either (J.bothInputs _ _).2
        ((J.agree (.refl _) e).mpr (J.bothInputs _ _).2) with k|k
    · exact h.trans (p.symm.trans k.symm)
    exact k.symm
  exact h

end Exchange

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
