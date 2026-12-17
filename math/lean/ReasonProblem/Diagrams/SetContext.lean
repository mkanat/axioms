import ReasonProblem.Diagrams.RepresentedObjects

/-! A witness to definability is a formula in the pure membership language.
Bound variables add one fresh place. The permitted parameters are values of the
hypothetical interpretation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

variable {U : Universe}

structure Context (U : Universe) where
  X : Type
  V : Type
  env : X → V → Obj U
  parameter : Obj U → V
  reads : ∀ x p, env x (parameter p) = p

def base (U : Universe) : Context U := ⟨Unit,Obj U,fun _ => id,id,fun _ _ => rfl⟩

def Context.more (C : Context U) : Context U :=
  ⟨C.X × Obj U,Option C.V,fun u => place (C.env u.1) u.2,fun p => some (C.parameter p),
    fun u => C.reads u.1⟩

def Says (C : Context U) (p : C.X → Prop) :=
  ∃ f : Formula C.V, ∀ u, Holds Equal Mem f (C.env u) ↔ p u

def Term (C : Context U) (x : C.X → Obj U) := Says C.more (fun u => u.2 ≈ᵛ x u.1)

def FormulaFor (p : Obj U → Prop) := Says (base U).more (fun u => p u.2)
def Property (p : Obj U → Prop) := ∀ {C : Context U} {x : C.X → Obj U},
    Term C x → Says C (fun u => p (x u))
def Relation (p : Obj U → Obj U → Prop) :=
  ∀ {C : Context U} {x y : C.X → Obj U}, Term C x → Term C y →
    Says C (fun u => p (x u) (y u))

variable {C : Context U} {p q : C.X → Prop} {x y : C.X → Obj U}

namespace Says

theorem change (h : Says C p) (e : ∀ u, p u ↔ q u) : Says C q :=
  let ⟨f,k⟩ := h
  ⟨f,fun u => (k u).trans (e u)⟩

theorem falsehood (C : Context U) : Says C (fun _ => False) := ⟨.bot,fun _ => Iff.rfl⟩

theorem and (h : Says C p) (k : Says C q) : Says C (fun u => p u ∧ q u) :=
  let ⟨a,e⟩ := h
  let ⟨b,t⟩ := k
  ⟨.and a b,fun u => and_congr (e u) (t u)⟩

theorem or (h : Says C p) (k : Says C q) : Says C (fun u => p u ∨ q u) :=
  let ⟨a,e⟩ := h
  let ⟨b,t⟩ := k
  ⟨.or a b,fun u => or_congr (e u) (t u)⟩

theorem imp (h : Says C p) (k : Says C q) : Says C (fun u => p u → q u) :=
  let ⟨a,e⟩ := h
  let ⟨b,t⟩ := k
  ⟨.imp a b,fun u => imp_congr (e u) (t u)⟩

theorem not (h : Says C p) : Says C (fun u => ¬p u) := h.imp (falsehood _)

theorem iff (h : Says C p) (k : Says C q) : Says C (fun u => p u ↔ q u) :=
  ((h.imp k).and (k.imp h)).change (fun _ => ⟨fun u => ⟨u.1,u.2⟩,fun u => ⟨u.mp,u.mpr⟩⟩)

theorem forallAll {f : C.X → Obj U → Prop} (h : Says C.more (fun u => f u.1 u.2)) :
    Says C (fun u => ∀ x, f u x) :=
  let ⟨p,k⟩ := h
  ⟨.all p,fun u => forall_congr' fun x => k (u,x)⟩

theorem existsOne {f : C.X → Obj U → Prop} (h : Says C.more (fun u => f u.1 u.2)) :
    Says C (fun u => ∃ x, f u x) :=
  let ⟨p,k⟩ := h
  ⟨.ex p,fun u => exists_congr fun x => k (u,x)⟩

theorem old (h : Says C p) : Says C.more (fun u => p u.1) := by
  obtain ⟨f,k⟩ := h
  exact ⟨Coding.rename f some,fun u => (Coding.renamed _ _ f some (C.more.env u) (C.env u.1)
    (fun _ => rfl)).trans (k u.1)⟩

end Says

namespace Term

theorem param (a : Obj U) : Term C (fun _ => a) := by
  refine ⟨.equal none (some (C.parameter a)),fun u => ?_⟩
  change u.2 ≈ᵛ C.env u.1 (C.parameter a) ↔ u.2 ≈ᵛ a
  rw [C.reads]

theorem here (C : Context U) : Term C.more (fun u => u.2) :=
  ⟨.equal none (some none),fun _ => Iff.rfl⟩

theorem old (h : Term C x) : Term C.more (fun u => x u.1) := by
  obtain ⟨p,k⟩ := h
  let f : Option C.V → Option (Option C.V) := place (fun i => some (some i)) none
  refine ⟨Coding.rename p f,fun u => ?_⟩
  apply (Coding.renamed _ _ p f _ (C.more.env (u.1.1,u.2)) _).trans
  · exact k _
  rintro (_|j) <;> rfl

end Term

end Target

end ReasonProblem.Diagrams.Reflection
