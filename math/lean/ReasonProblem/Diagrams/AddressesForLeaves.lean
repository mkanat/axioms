import ReasonProblem.Diagrams.TheCommonModelCannotRead

/-! A tree with labels in a set G can be recorded by the paths to its leaves.
The recording space is bounded independently of the depth. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

def codes (K : Carrier U) (G : Obj U) := power (product K.signs G)

def leaf (a : Obj U) := single (ordered empty a)

def prefixed (K : Carrier U) (t : Sign) (p a b : Obj U) :=
  ∃ i, i ∈ᵛ K.signs ∧ a ≈ᵛ K.tag t i ∧ Edge p i b

def sides (K : Carrier U) (p q a b : Obj U) :=
  prefixed K tip p a b ∨ prefixed K (fork tip tip) q a b

variable {C : Context U} {u v w z : C.X → Obj U}

theorem prefixFormula (K : Carrier U) (t : Sign) (p : Term C u) (a : Term C v)
    (b : Term C w) : Says C (fun s => prefixed K t (u s) (v s) (w s)) := by
  unfold prefixed
  apply Says.existsOne
  have i := Term.here C
  exact (i.mem (.param _)).and ((a.old.eq (K.tagTerm t i)).and (p.old.edge i b.old))

theorem sidesFormula (K : Carrier U) (p : Term C u) (q : Term C v)
    (a : Term C w) (b : Term C z) : Says C (fun s => sides K (u s) (v s) (w s) (z s)) :=
  (prefixFormula K _ p a b).or (prefixFormula K _ q a b)

theorem sidesRelation (K : Carrier U) (p q : Obj U) : Relation (sides K p q) :=
  fun h k => sidesFormula K (.param _) (.param _) h k

def branch (K : Carrier U) (G p q : Obj U) :=
  draw K.signs G (sides K p q) (sidesRelation K p q)

theorem leafTerm (h : Term C u) : Term C (fun s => leaf (u s)) :=
  ((Term.param _).ordered h).single

theorem branchTerm (K : Carrier U) (G : Obj U) (h : Term C u) (k : Term C v) :
    Term C (fun s => branch K G (u s) (v s)) :=
  Term.draw (r := fun s => sides K (u s) (v s))
    (h := fun _ => sidesRelation K _ _) (.param _) (.param _)
    (sidesFormula K h.old.old k.old.old (Term.here C).old (Term.here _))

variable {G a b : Obj U}

theorem leafCode (K : Carrier U) (h : a ∈ᵛ G) : leaf a ∈ᵛ codes K G :=
  powerAt.mpr fun _ m => (productPair.mpr ⟨K.blank,h⟩).left (singleAt.mp m).symm

theorem branchCode (K : Carrier U) (G p q : Obj U) : branch K G p q ∈ᵛ codes K G :=
  drawIn (h := sidesRelation K p q)

theorem leafInj (h : leaf a ≈ᵛ leaf b) : a ≈ᵛ b :=
  (orderedInj (singleAt.mp ((pairLeft _ _).right h))).2

end Target.Generation

end ReasonProblem.Diagrams.Reflection
