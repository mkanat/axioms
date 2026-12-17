import ReasonProblem.Diagrams.EnoughNames

/-! Within a batch, a name is obtainable at a sign if it occurs there in every
table containing the initial pair and closed under the record test. This
definition is a formula in the pure language. -/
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

variable (R : Reader K) {C : Context U} {d g a x : C.X → Obj U}

def Closed (d g : Obj U) :=
  Edge g empty (K.literal R.start) ∧
    ∀ a b x y z, a ∈ᵛ K.signs → b ∈ᵛ K.signs → x ∈ᵛ K.signs → y ∈ᵛ K.signs →
      Edge g a x → Edge g b y → R.Step d x y z → Edge g (K.bracket a b) z

theorem closedFormula (R : Reader K) : Relation R.Closed := by
  intro C d g i j
  unfold Reader.Closed
  apply Says.and (j.edge (.param _) (.param _))
  apply Says.forallAll
  apply Says.forallAll
  apply Says.forallAll
  apply Says.forallAll
  apply Says.forallAll
  have a := (Term.here C).old.old.old.old
  have b := (Term.here C.more).old.old.old
  have x := (Term.here C.more.more).old.old
  have y := (Term.here C.more.more.more).old
  have z := Term.here C.more.more.more.more
  have f := j.old.old.old.old.old
  apply Says.imp (a.mem (.param _))
  apply Says.imp (b.mem (.param _))
  apply Says.imp (x.mem (.param _))
  apply Says.imp (y.mem (.param _))
  apply Says.imp (f.edge a x)
  apply Says.imp (f.edge b y)
  apply Says.imp (R.stepFormula i.old.old.old.old.old x y z)
  exact f.edge (K.bracketTerm a b) z

def Run (d a x : Obj U) := ∀ g, R.Closed d g → Edge g a x

theorem runFormula (i : Term C d) (j : Term C a) (k : Term C x) :
    Says C (fun w => R.Run (d w) (a w) (x w)) := by
  unfold Run
  apply Says.forallAll
  exact (R.closedFormula i.old (.here _)).imp ((Term.here _).edge j.old k.old)

variable {R} {D A B X Y Z : Obj U}

theorem startHere (R : Reader K) (D : Obj U) : R.Run D empty (K.literal R.start) :=
  fun _ k => k.1

theorem Run.combine (f : R.Run D A X) (g : R.Run D B Y)
    (a : A ∈ᵛ K.signs) (b : B ∈ᵛ K.signs) (x : X ∈ᵛ K.signs) (y : Y ∈ᵛ K.signs)
    (v : R.Step D X Y Z) : R.Run D (K.bracket A B) Z :=
  fun s h => h.2 _ _ _ _ _ a b x y (f s h) (g s h) v

end Reader

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
