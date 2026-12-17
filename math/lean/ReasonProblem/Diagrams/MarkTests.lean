import ReasonProblem.Diagrams.MoveEquations

/-! The six classes of marks have first-order tests inside the proposed
interpretation. Every quantifier over assignments is restricted to an internal
function space. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

def LookupN (K : Carrier U) (s i t : Obj U) :=
  ∀ ρ σ, ρ ∈ᵛ K.names → σ ∈ᵛ K.names → K.termSupply.move s ρ σ →
    pull σ i ≈ᵛ K.val ρ t

def LookupP (K : Carrier U) (s i j : Obj U) :=
  ∀ δ ε, δ ∈ᵛ K.rows → ε ∈ᵛ K.rows → K.rowSupply.move s δ ε →
    pull ε i ≈ᵛ pull δ j

def Mapped (K : Carrier U) (s t u : Obj U) :=
  ∀ ρ σ, ρ ∈ᵛ K.names → σ ∈ᵛ K.names → K.termSupply.move s ρ σ →
    K.val σ t ≈ᵛ K.val ρ u

def Moved (K : Carrier U) (s z p q : Obj U) :=
  ∀ ρ σ δ ε, ρ ∈ᵛ K.names → σ ∈ᵛ K.names → δ ∈ᵛ K.rows → ε ∈ᵛ K.rows →
    K.termSupply.move s ρ σ → K.rowSupply.move z δ ε →
    (K.holds p σ ε ↔ K.holds q ρ δ)

def Valid (K : Carrier U) (p : Obj U) :=
  ∀ ρ δ, ρ ∈ᵛ K.names → δ ∈ᵛ K.rows → K.holds p ρ δ

def Output (K : Carrier U) (x p : Obj U) :=
  ∀ ρ δ, ρ ∈ᵛ K.names → δ ∈ᵛ K.rows → K.holds p (K.addN ρ x) δ

variable {C : Context U} {s z p q : C.X → Obj U}

theorem lookupNFormula (K : Carrier U) (t : Term C s) (f : Term C p) (h : Term C q) :
    Says C (fun w => K.LookupN (s w) (p w) (q w)) := by
  unfold LookupN
  apply Says.forallAll
  apply Says.forallAll
  have a := (Term.here C).old
  have b := Term.here C.more
  apply Says.imp (a.mem (.param _))
  apply Says.imp (b.mem (.param _))
  apply Says.imp (testFormula (.param _) t.old.old a b)
  exact (b.pull f.old.old).eq (K.valTerm a h.old.old)

theorem lookupPFormula (K : Carrier U) (t : Term C s) (f : Term C p) (h : Term C q) :
    Says C (fun w => K.LookupP (s w) (p w) (q w)) := by
  unfold LookupP
  apply Says.forallAll
  apply Says.forallAll
  have a := (Term.here C).old
  have b := Term.here C.more
  apply Says.imp (a.mem (.param _))
  apply Says.imp (b.mem (.param _))
  apply Says.imp (testFormula (.param _) t.old.old a b)
  exact (b.pull f.old.old).eq (a.pull h.old.old)

theorem mappedFormula (K : Carrier U) (t : Term C s) (f : Term C p) (h : Term C q) :
    Says C (fun w => K.Mapped (s w) (p w) (q w)) := by
  unfold Mapped
  apply Says.forallAll
  apply Says.forallAll
  have a := (Term.here C).old
  have b := Term.here C.more
  apply Says.imp (a.mem (.param _))
  apply Says.imp (b.mem (.param _))
  apply Says.imp (testFormula (.param _) t.old.old a b)
  exact (K.valTerm b f.old.old).eq (K.valTerm a h.old.old)

theorem movedFormula (K : Carrier U) (t : Term C s) (u : Term C z) (f : Term C p)
    (h : Term C q) : Says C (fun w => K.Moved (s w) (z w) (p w) (q w)) := by
  unfold Moved
  apply Says.forallAll
  apply Says.forallAll
  apply Says.forallAll
  apply Says.forallAll
  have a := (Term.here C).old.old.old
  have b := (Term.here C.more).old.old
  have c := (Term.here C.more.more).old
  have d := Term.here C.more.more.more
  apply Says.imp (a.mem (.param _))
  apply Says.imp (b.mem (.param _))
  apply Says.imp (c.mem (.param _))
  apply Says.imp (d.mem (.param _))
  apply Says.imp (testFormula (.param _) t.old.old.old.old a b)
  apply Says.imp (testFormula (.param _) u.old.old.old.old c d)
  exact (K.holdsFormula f.old.old.old.old b d).iff (K.holdsFormula h.old.old.old.old a c)

theorem validFormula (K : Carrier U) : Property K.Valid := by
  intro C p f
  unfold Valid
  apply Says.forallAll
  apply Says.forallAll
  have a := (Term.here C).old
  have b := Term.here C.more
  apply Says.imp (a.mem (.param _))
  apply Says.imp (b.mem (.param _))
  exact K.holdsFormula f.old.old a b

theorem outputFormula (K : Carrier U) : Relation K.Output := by
  intro C x p k f
  unfold Output
  apply Says.forallAll
  apply Says.forallAll
  have a := (Term.here C).old
  have b := Term.here C.more
  apply Says.imp (a.mem (.param _))
  apply Says.imp (b.mem (.param _))
  exact K.holdsFormula f.old.old (K.bindTerm K.signs a k.old.old) b

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
