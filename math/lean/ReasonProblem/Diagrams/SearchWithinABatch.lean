import ReasonProblem.Diagrams.ReadingOneRecord

/-! Ask for a record using only signs available in a given batch. The search
relation is expressible by a membership formula. It is monotone in the
available batch. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.SelfNames
open Sign Carrier

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Reader
variable (R : Reader K) {C : Context U} {d x y z k l r : C.X → Obj U}

theorem matchesFormula (a : Term C x) (b : Term C y) (c : Term C z)
    (s : Term C k) (u : Term C l) (v : Term C r) :
    Says C (fun w => R.matches (x w) (y w) (z w) (k w) (l w) (r w)) := by
  have e : Term C (fun _ => K.literal R.zero) := .param _
  have m : Term C (fun _ => K.literal R.one) := .param _
  exact (R.formula s (.param _)).and (((R.formula c s).and (R.formula e c)).and
    (((R.formula u s).and ((R.formula e u).not.and ((R.formula m u).not.and (R.formula a u)))).and
      ((R.formula v s).and ((R.formula e v).not.and ((R.formula m v).and (R.formula b v))))))

def Step (d x y z : Obj U) :=
  z ∈ᵛ d ∧ ∃ k l r, k ∈ᵛ d ∧ l ∈ᵛ d ∧ r ∈ᵛ d ∧ R.matches x y z k l r

theorem stepFormula (g : Term C d) (a : Term C x) (b : Term C y) (c : Term C z) :
    Says C (fun w => R.Step (d w) (x w) (y w) (z w)) := by
  unfold Step
  apply Says.and (c.mem g)
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  have k := (Term.here C).old.old
  have l := (Term.here C.more).old
  have r := Term.here C.more.more
  have t := g.old.old.old
  exact (k.mem t).and ((l.mem t).and ((r.mem t).and
    (R.matchesFormula a.old.old.old b.old.old.old c.old.old.old k l r)))

variable {R} {D E A B H : Obj U}

theorem Step.more (h : R.Step D A B H) (g : D ⊆ᵛ E) : R.Step E A B H := by
  obtain ⟨u,k,l,r,p,q,t,m⟩ := h
  exact ⟨g _ u,k,l,r,g _ p,g _ q,g _ t,m⟩

end Reader

variable {x y z a b d : Obj U} {R : Reader K} {f : Sign → Obj U}

theorem Faithful.output (h : Faithful f R) (s : Spelled K d)
    (p : Names K f x (node a)) (q : Names K f y (node b)) (g : R.Step d x y z) :
    Names K f z (node (K.bracket a b)) := by
  obtain ⟨u,k,l,r,i,j,v,m⟩ := g
  obtain ⟨_,e⟩ := s.names u f
  obtain ⟨_,t⟩ := s.names i f
  obtain ⟨_,w⟩ := s.names j f
  obtain ⟨_,o⟩ := s.names v f
  exact e.change (.refl _) (recover ((h.transfer p q e t w o).mp m))

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
