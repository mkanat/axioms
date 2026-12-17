import ReasonProblem.Diagrams.CombinedRows

/-! Appending a row changes none of the old answers. The domain of the combined
solution therefore contains the blank and is closed under bracketing. This
gives a single table for the entire recursion. -/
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

variable {a : Obj U}

theorem old (O : K.Operation Y) (a : Obj U) (i : x ∈ᵛ K.signs) (m : x ∈ᵛ O.domain) :
    Agree Y O.graph (O.append a) x := by
  intro y j
  apply Iff.trans _ (O.appended i j).symm
  refine ⟨Or.inl,?_⟩
  rintro (p|⟨e,k⟩)
  · exact p
  exact (edgeEq (.refl _) e (.refl _)).mpr
    ((O.good.2 a (i.left e) (m.left e) y j).mpr k)

theorem new (O : K.Operation Y) (i : x ∈ᵛ K.signs) (j : y ∈ᵛ Y) :
    Edge (O.append x) x y ↔ O.run x O.graph y := by
  apply (O.appended i j).trans
  refine ⟨?_,fun h => .inr ⟨.refl _,h⟩⟩
  rintro (k|⟨_,h⟩)
  · obtain ⟨D,g,f,m,_⟩ := (drawn.mp k).2
    exact (O.good.2 x i (cutAt.mpr ⟨i,D,g,f,m⟩) y j).mp k
  exact h

theorem step (O : K.Operation Y) (i : a ∈ᵛ K.signs)
    (k : K.Below (fun z => z ∈ᵛ O.domain) a) : a ∈ᵛ O.domain := by
  let D := combine O.domain (single a)
  have add : a ∈ᵛ D := combineAt.mpr (.inr (singleAt.mpr (.refl _)))
  have d (x : Obj U) (m : x ∈ᵛ D) : K.Below (fun z => z ∈ᵛ O.domain) x :=
    (combineAt.mp m).elim O.down.below (fun e => k.swap (singleAt.mp e).symm)
  have e : O.Good D (O.append a) := by
    constructor
    · intro s t l r h
      obtain ⟨p,q⟩ := d _ h _ _ l r (.refl _)
      exact ⟨combineAt.mpr (.inl p),combineAt.mpr (.inl q)⟩
    intro x b m y j
    apply Iff.trans _ (O.uses b j (O.down.needs (d x m) (fun _ => O.old a)))
    rcases combineAt.mp m with o|p
    · exact (O.old a b o y j).symm.trans (O.good.2 x b o y j)
    have u := singleAt.mp p
    have f : FormulaFor (fun z => O.run z O.graph y) :=
      O.formula (.here _) (.param _) (.param _)
    exact (edgeEq (.refl _) u (.refl _)).trans ((O.new i j).trans (f.respects u).symm)
  exact cutAt.mpr ⟨i,D,O.append a,e,add⟩

theorem total (O : K.Operation Y) (i : x ∈ᵛ K.signs) : x ∈ᵛ O.domain := by
  have f : FormulaFor (fun z => z ∈ᵛ O.domain) := (Term.here _).mem (.param _)
  exact K.induction f (O.step K.blank (Below.zero K))
    (fun _ _ p q u v => O.step (joined p q) (Below.pair f p q u v)) x i

theorem equation (O : K.Operation Y) (i : x ∈ᵛ K.signs) (j : y ∈ᵛ Y) :
    Edge O.graph x y ↔ O.run x O.graph y :=
  O.good.2 _ i (O.total i) _ j

theorem solution (O : K.Operation Y) : O.Good K.signs O.graph :=
  ⟨fun _ _ l r _ => ⟨l,r⟩,fun _ i _ _ j => O.equation i j⟩

theorem unique (O : K.Operation Y) :
    Unique (fun g => g ∈ᵛ power (product K.signs Y) ∧ O.Good K.signs g) := by
  refine ⟨⟨O.graph,drawIn,O.solution⟩,?_⟩
  intro g h p q
  have sub {a b : Obj U} (l : a ∈ᵛ power (product K.signs Y)) (u : O.Good K.signs a)
      (v : O.Good K.signs b) : a ⊆ᵛ b := by
    intro t e
    obtain ⟨x,y,i,j,f⟩ := productAt.mp (powerAt.mp l _ e)
    exact ((compatible u v i i i y j).mp (e.left f)).left f.symm
  exact (sub p.1 p.2 q.2).both (sub q.1 q.2 p.2)

end Operation

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
