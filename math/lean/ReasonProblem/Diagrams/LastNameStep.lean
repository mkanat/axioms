import ReasonProblem.Diagrams.ClosedNameTables

/-! Recover the last step of every successful search. Separate the descriptions
of possible last steps inside the product of the sign set with itself, and
prove that this table is closed. -/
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

variable (R : Reader K) (d : Obj U)

def Last (s z : Obj U) :=
  (s ≈ᵛ empty ∧ z ≈ᵛ K.literal R.start) ∨
    ∃ a b x y, a ∈ᵛ K.signs ∧ b ∈ᵛ K.signs ∧ x ∈ᵛ K.signs ∧ y ∈ᵛ K.signs ∧
      R.Run d a x ∧ R.Run d b y ∧ R.Step d x y z ∧ s ≈ᵛ K.bracket a b

theorem lastFormula : Relation (R.Last d) := by
  intro C s z i j
  unfold Last
  apply Says.or ((i.eq (.param _)).and (j.eq (.param _)))
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  apply Says.existsOne
  have a := (Term.here C).old.old.old
  have b := (Term.here C.more).old.old
  have x := (Term.here C.more.more).old
  have y := Term.here C.more.more.more
  apply Says.and (a.mem (.param _))
  apply Says.and (b.mem (.param _))
  apply Says.and (x.mem (.param _))
  apply Says.and (y.mem (.param _))
  apply Says.and (R.runFormula (.param _) a x)
  apply Says.and (R.runFormula (.param _) b y)
  apply Says.and (R.stepFormula (.param _) x y j.old.old.old.old)
  exact i.old.old.old.old.eq (K.bracketTerm a b)

def ends := draw K.signs K.signs (R.Last d) (R.lastFormula d)

variable {R d} {s t x y : Obj U}

theorem Run.change (h : R.Run d s x) (a : s ≈ᵛ t) (b : x ≈ᵛ y) : R.Run d t y :=
  fun g k => (edgeEq (.refl _) a b).mp (h g k)

theorem Last.run (e : R.Last d s x) : R.Run d s x := by
  rcases e with ⟨a,b⟩|⟨p,q,u,v,a,b,i,j,r,w,k,t⟩
  · exact (R.startHere d).change a.symm b.symm
  exact (r.combine w a b i j k).change t.symm (.refl _)

theorem asLast (h : Edge (R.ends d) s x) : R.Run d s x :=
  Last.run (drawn.mp h).2

theorem endClosed (R : Reader K) (g : d ⊆ᵛ K.signs) : R.Closed d (R.ends d) := by
  constructor
  · exact drawn.mpr ⟨⟨K.blank,K.lit _⟩,.inl ⟨.refl _,.refl _⟩⟩
  intro a b x y z i j l r p q t
  exact drawn.mpr ⟨⟨joined i j,g _ t.1⟩,
    .inr ⟨a,b,x,y,i,j,l,r,asLast p,asLast q,t,.refl _⟩⟩

theorem Run.last (h : R.Run d s x) (g : d ⊆ᵛ K.signs) : R.Last d s x :=
  (drawn.mp (h _ (endClosed _ g))).2

end Reader

end Target.SelfNames

end ReasonProblem.Diagrams.Reflection
