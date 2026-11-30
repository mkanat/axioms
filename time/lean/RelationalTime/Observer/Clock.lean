import RelationalTime.Observer.Cycle

/-! The hand stops specified by held differences (§3.1). -/

namespace RelationalTime.Clock

/-- The observer specifies a hand position by two ties to the stop mark. -/
def StopTies {P : Type*} (D : ObserverAxioms.Comparison P) (a b u v k x : P) : Prop :=
  D.Congruent (a,x) (u,k) ∧ D.Congruent (b,x) (v,k)

end RelationalTime.Clock
