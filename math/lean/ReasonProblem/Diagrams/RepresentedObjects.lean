import ReasonProblem.Diagrams.NoCertificate

/-! A model under test may have many names for a set. A value is specified by
its membership test and a proof that some name already gives that test. This
permits unique descriptions without choosing names. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

structure Universe where
  Name : Type
  mem : Name → Name → Prop
  respects : ∀ {a b}, (∀ x, mem x a ↔ mem x b) → ∀ y, mem a y ↔ mem b y

structure Obj (U : Universe) where
  test : U.Name → Prop
  present : ∃ i, ∀ j, test j ↔ U.mem j i

variable {U : Universe}

def name (i : U.Name) : Obj U := ⟨fun j => U.mem j i,i,fun _ => Iff.rfl⟩
def Equal (x y : Obj U) := ∀ i, x.test i ↔ y.test i
def Mem (x y : Obj U) := ∃ i, Equal x (name i) ∧ y.test i
def Sub (x y : Obj U) := ∀ z, Mem z x → Mem z y

end Target
end ReasonProblem.Diagrams.Reflection

namespace MembershipSyntax
scoped infix:50 " ≈ᵛ " => ReasonProblem.Diagrams.Reflection.Target.Equal
scoped infix:50 " ∈ᵛ " => ReasonProblem.Diagrams.Reflection.Target.Mem
scoped infix:50 " ⊆ᵛ " => ReasonProblem.Diagrams.Reflection.Target.Sub
end MembershipSyntax

namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current

namespace Target
variable {U : Universe}

variable {x y z u v : Obj U}

theorem Equal.refl (x : Obj U) : x ≈ᵛ x := fun _ => Iff.rfl
theorem Equal.symm (h : x ≈ᵛ y) : y ≈ᵛ x := fun i => (h i).symm
theorem Equal.trans (h : x ≈ᵛ y) (k : y ≈ᵛ z) : x ≈ᵛ z := fun i => (h i).trans (k i)
theorem represented (x : Obj U) : ∃ i, x ≈ᵛ name i := x.present

theorem testAt (x : Obj U) (i : U.Name) : name i ∈ᵛ x ↔ x.test i := by
  refine ⟨?_,fun h => ⟨i,.refl _,h⟩⟩
  rintro ⟨j,e,h⟩
  obtain ⟨a,k⟩ := x.present
  exact (k i).mpr ((U.respects e a).mpr ((k j).mp h))

theorem memNames (i j : U.Name) : name i ∈ᵛ name j ↔ U.mem i j := testAt _ _

theorem Mem.change (h : x ∈ᵛ y) (a : x ≈ᵛ u) (b : y ≈ᵛ v) : u ∈ᵛ v :=
  let ⟨i,e,k⟩ := h
  ⟨i,a.symm.trans e,(b i).mp k⟩

theorem Mem.left (h : x ∈ᵛ y) (a : x ≈ᵛ u) : u ∈ᵛ y := h.change a (.refl _)
theorem Mem.right (h : x ∈ᵛ y) (a : y ≈ᵛ v) : x ∈ᵛ v := h.change (.refl _) a

theorem memEq (a : x ≈ᵛ u) (b : y ≈ᵛ v) : x ∈ᵛ y ↔ u ∈ᵛ v :=
  ⟨fun h => h.change a b,fun h => h.change a.symm b.symm⟩
theorem eqEq (a : x ≈ᵛ u) (b : y ≈ᵛ v) : x ≈ᵛ y ↔ u ≈ᵛ v :=
  ⟨fun h => a.symm.trans (h.trans b),fun h => a.trans (h.trans b.symm)⟩

theorem ext (h : ∀ t, t ∈ᵛ x ↔ t ∈ᵛ y) : x ≈ᵛ y :=
  fun i => (testAt x i).symm.trans ((h _).trans (testAt _ _))

theorem Sub.refl (x : Obj U) : x ⊆ᵛ x := fun _ => id
theorem Sub.trans (h : x ⊆ᵛ y) (k : y ⊆ᵛ z) : x ⊆ᵛ z := fun _ t => k _ (h _ t)
theorem Sub.both (h : x ⊆ᵛ y) (k : y ⊆ᵛ x) : x ≈ᵛ y := ext (fun _ => ⟨h _,k _⟩)

def Realized (p : Obj U → Prop) := ∃ x, ∀ y, y ∈ᵛ x ↔ p y
def make (p : Obj U → Prop) (h : Realized p) : Obj U where
  test i := p (name i)
  present := by
    obtain ⟨x,k⟩ := h
    obtain ⟨j,e⟩ := x.present
    exact ⟨j,fun i => (k _).symm.trans ((testAt x i).trans (e i))⟩

theorem made {p : Obj U → Prop} {h : Realized p} : y ∈ᵛ make p h ↔ p y := by
  obtain ⟨x,k⟩ := h
  have e : make p ⟨x,k⟩ ≈ᵛ x := fun i => (k _).symm.trans (testAt x i)
  exact (memEq (.refl _) e).trans (k y)

def Unique (p : Obj U → Prop) :=
  (∃ x, p x) ∧ ∀ x y, p x → p y → x ≈ᵛ y

theorem existsUnique {p : Obj U → Prop} (h : Unique p) :
    Realized (fun y => ∃ x, p x ∧ y ∈ᵛ x) := by
  obtain ⟨x,k⟩ := h.1
  exact ⟨x,fun _ => ⟨fun m => ⟨x,k,m⟩,fun ⟨_,u,m⟩ => m.right (h.2 _ _ u k)⟩⟩

def describe (p : Obj U → Prop) (h : Unique p) := make _ (existsUnique h)

theorem described {p : Obj U → Prop} {h : Unique p} (a : p x) : describe p h ≈ᵛ x :=
  ext fun _ => made.trans
    ⟨fun ⟨_,k,m⟩ => m.right (h.2 _ _ k a),fun m => ⟨x,a,m⟩⟩

end Target

end ReasonProblem.Diagrams.Reflection
