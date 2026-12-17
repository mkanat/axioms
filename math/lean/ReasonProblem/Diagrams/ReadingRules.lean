import ReasonProblem.Diagrams.MarkEquations

/-! Interpret an actual mark in the rules, including its nested tuple of
arguments, by its stated test on assignments. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

theorem recordGoal (x p : K.Token) :
    K.records (Raw.goal x p) ↔ K.Output x.val p.val :=
  checkGoal x.property p.property

theorem recordN (s i t : K.Token) :
    K.records (Raw.nlookup s i t) ↔ K.LookupN s.val i.val t.val := by
  apply (checkLookupN s.property (joined i.property t.property)).trans
  apply splitAt i.property t.property
  exact fun a b => K.lookupNFormula (.param _) a b

theorem recordP (s i j : K.Token) :
    K.records (Raw.plookup s i j) ↔ K.LookupP s.val i.val j.val := by
  apply (checkLookupP s.property (joined i.property j.property)).trans
  apply splitAt i.property j.property
  exact fun a b => K.lookupPFormula (.param _) a b

theorem recordMap (s t u : K.Token) :
    K.records (Raw.mapped s t u) ↔ K.Mapped s.val t.val u.val := by
  apply (checkMapped s.property (joined t.property u.property)).trans
  apply splitAt t.property u.property
  exact fun a b => K.mappedFormula (.param _) a b

theorem recordMove (s z p q : K.Token) :
    K.records (Raw.moved s z p q) ↔ K.Moved s.val z.val p.val q.val := by
  apply (checkMoved s.property (joined z.property (joined p.property q.property))).trans
  have f : Relation (fun a b => K.Split b (K.Moved s.val a)) := by
    intro C a b k h
    apply K.splitFormula h
    exact K.movedFormula (.param _) k.old.old (Term.here _).old (.here _)
  apply (splitAt z.property (joined p.property q.property) f).trans
  apply splitAt p.property q.property
  exact fun a b => K.movedFormula (.param _) (.param _) a b

theorem recordProof (p : K.Token) : K.records (Raw.proved p) ↔ K.Valid p.val :=
  checkProved p.property

def Check (K : Carrier U) (p : K.Token) (ρ δ : Obj U) := K.holds p.val ρ δ

theorem proofAt {p : K.Token} (h : K.records (Raw.proved p)) {ρ δ : Obj U}
    (i : ρ ∈ᵛ K.names) (j : δ ∈ᵛ K.rows) : K.Check p ρ δ :=
  (recordProof p).mp h _ _ i j

theorem prove {p : K.Token} (f : ∀ ρ δ, ρ ∈ᵛ K.names → δ ∈ᵛ K.rows → K.Check p ρ δ) :
    K.records (Raw.proved p) := (recordProof p).mpr f

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
