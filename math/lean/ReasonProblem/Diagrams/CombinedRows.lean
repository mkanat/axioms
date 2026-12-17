import ReasonProblem.Diagrams.CompatibleRows

/-! Combine every partial solution by a formula on a fixed product. Neither the
partial solutions nor the stages of an evaluation need to be enumerated. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Operation
variable {Y D E g h x y : Obj U} {O : K.Operation Y}

def Has (O : K.Operation Y) (x : Obj U) := ∃ D g, O.Good D g ∧ x ∈ᵛ D

def Mark (O : K.Operation Y) (x y : Obj U) :=
  ∃ D g, O.Good D g ∧ x ∈ᵛ D ∧ Edge g x y

theorem hasFormula (O : K.Operation Y) : Property O.Has := by
  intro C x k
  unfold Has
  apply Says.existsOne
  apply Says.existsOne
  have d := (Term.here C).old
  exact (O.goodFormula d (.here _)).and (k.old.old.mem d)

theorem markFormula (O : K.Operation Y) : Relation O.Mark := by
  intro C x y k l
  unfold Mark
  apply Says.existsOne
  apply Says.existsOne
  have d := (Term.here C).old
  have g := Term.here C.more
  exact (O.goodFormula d g).and ((k.old.old.mem d).and (g.edge k.old.old l.old.old))

def domain (O : K.Operation Y) := cut K.signs O.Has (Property.form O.hasFormula)
def graph (O : K.Operation Y) := draw K.signs Y O.Mark O.markFormula

theorem down (O : K.Operation Y) : K.Down O.domain := by
  intro a b u v k
  obtain ⟨D,g,t,h⟩ := (cutAt.mp k).2
  obtain ⟨l,r⟩ := t.1 a b u v h
  exact ⟨cutAt.mpr ⟨u,D,g,t,l⟩,cutAt.mpr ⟨v,D,g,t,r⟩⟩

theorem agreeGraph (k : O.Good D g) (i : x ∈ᵛ K.signs) (m : x ∈ᵛ D) :
    Agree Y O.graph g x := by
  intro y j
  apply drawn.trans
  refine ⟨?_,fun h => ⟨⟨i,j⟩,D,g,k,m,h⟩⟩
  rintro ⟨_,E,h,t,n,z⟩
  exact (compatible t k i n m y j).mp z

theorem good (O : K.Operation Y) : O.Good O.domain O.graph := by
  refine ⟨O.down,?_⟩
  intro x i m y j
  obtain ⟨D,g,h,l⟩ := (cutAt.mp m).2
  have a := agreeGraph h i l y j
  have b := O.uses i j (h.1.needs (h.1.below l) (fun _ => agreeGraph h))
  exact a.trans ((h.2 _ i l _ j).trans b.symm)

theorem extendable (O : K.Operation Y) (a : Obj U) :
    Relation (fun x y => Edge O.graph x y ∨ x ≈ᵛ a ∧ O.run a O.graph y) := by
  intro C x y k l
  exact ((Term.param _).edge k l).or ((k.eq (.param _)).and
    (O.formula (.param _) (.param _) l))

def append (O : K.Operation Y) (a : Obj U) :=
  draw K.signs Y (fun x y => Edge O.graph x y ∨ x ≈ᵛ a ∧ O.run a O.graph y) (O.extendable a)

theorem appended (O : K.Operation Y) {a : Obj U} (i : x ∈ᵛ K.signs)
    (j : y ∈ᵛ Y) : Edge (O.append a) x y ↔
    Edge O.graph x y ∨ x ≈ᵛ a ∧ O.run a O.graph y :=
  drawn.trans ⟨And.right,fun h => ⟨⟨i,j⟩,h⟩⟩

end Operation

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
