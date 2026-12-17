import ReasonProblem.Diagrams.RowRecursion

/-! Function spaces are separated from power sets of products. The value of a
function at an argument is the union of the outputs of its graph there. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

variable {U : Universe} [Fragment U] {X Y g x y z : Obj U}

def Maps (X Y g : Obj U) := ∀ x, x ∈ᵛ X → pull g x ∈ᵛ Y ∧
  ∀ y, Edge g x y ↔ y ≈ᵛ pull g x

theorem mapsFormula (X Y : Obj U) : Property (Maps X Y) := by
  intro C g h
  unfold Maps
  apply Says.forallAll
  have x := Term.here C
  have t := h.old.pull x
  apply Says.imp (x.mem (.param _))
  apply Says.and (t.mem (.param _))
  apply Says.forallAll
  exact (h.old.old.edge x.old (.here _)).iff ((Term.here _).eq t.old)

def functions (X Y : Obj U) :=
  cut (power (product X Y)) (Maps X Y) (Property.form (mapsFormula X Y))

theorem maps (k : g ∈ᵛ functions X Y) : Maps X Y g := (cutAt.mp k).2

theorem applyIn (k : g ∈ᵛ functions X Y) (l : x ∈ᵛ X) : pull g x ∈ᵛ Y :=
  (maps k x l).1

theorem ofPair (p : Edge g x y) (u : ∀ z, Edge g x z → z ≈ᵛ y) :
    ∀ z, Edge g x z ↔ z ≈ᵛ pull g x := by
  have eq := pulled p u
  intro z
  exact ⟨fun m => (u z m).trans eq.symm,fun e =>
    (edgeEq (.refl _) (.refl _) (e.trans eq)).mpr p⟩

theorem functional (m : g ∈ᵛ power (product X Y))
    (k : ∀ x, x ∈ᵛ X → ∃ y, y ∈ᵛ Y ∧ Edge g x y ∧ ∀ z, Edge g x z → z ≈ᵛ y) :
    g ∈ᵛ functions X Y := by
  apply cutAt.mpr
  refine ⟨m,?_⟩
  intro x h
  obtain ⟨y,j,p,u⟩ := k x h
  exact ⟨j.left (pulled p u).symm,ofPair p u⟩

def constant (X Y y : Obj U) :=
  draw X Y (fun _ z => z ≈ᵛ y) (fun _ k => k.eq (.param _))

theorem constantMap (X : Obj U) (k : y ∈ᵛ Y) : constant X Y y ∈ᵛ functions X Y := by
  have h : Relation (fun (_ z : Obj U) => z ≈ᵛ y) := fun _ k => k.eq (.param _)
  exact functional (drawIn (h := h)) fun _ i =>
    ⟨_,k,(drawn (h := h)).mpr ⟨⟨i,k⟩,.refl _⟩,fun _ e => ((drawn (h := h)).mp e).2⟩

end Target

end ReasonProblem.Diagrams.Reflection
