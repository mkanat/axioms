import ReasonProblem.Diagrams.RecoveringSubtrees

/-! A set of initial objects and a set of rule labels. The same formula
specifies all the rules. The external generation proof is finite, and no
step is required to exist. Uniqueness need hold only on generated inputs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

structure System (U : Universe) where
  seeds : Obj U
  labels : Obj U
  run : Obj U → Obj U → Obj U → Obj U → Prop
  formula : ∀ {C : Context U} {f g h k : C.X → Obj U},
    Term C f → Term C g → Term C h → Term C k →
      Says C (fun w => run (f w) (g w) (h w) (k w))

namespace System

inductive Generated (P : System U) : Obj U → Prop where
  | start {x} : x ∈ᵛ P.seeds → Generated P x
  | step {t x y z} : t ∈ᵛ P.labels → Generated P x → Generated P y →
      P.run t x y z → Generated P z
  | same {x y} : Generated P x → x ≈ᵛ y → Generated P y

def Unique (P : System U) :=
  ∀ t x y z w, t ∈ᵛ P.labels → P.Generated x → P.Generated y →
    P.run t x y z → P.run t x y w → z ≈ᵛ w

variable (P : System U) (K : Carrier U)

omit [Fragment U] in
theorem change {t x y z i a b c : Obj U} (h : t ≈ᵛ i) (k : x ≈ᵛ a)
    (l : y ≈ᵛ b) (r : z ≈ᵛ c) : P.run t x y z ↔ P.run i a b c :=
  have e : FormulaFor (fun s => P.run s x y z) :=
    P.formula (.here _) (.param _) (.param _) (.param _)
  have f : Ternary (P.run i) := fun u v w => P.formula (.param _) u v w
  (e.respects h).trans (f.change k l r)

def stock := combine P.seeds P.labels

def space := codes K P.stock

def stepCode (t p q : Obj U) :=
  branch K P.stock (leaf t) (branch K P.stock p q)

theorem stepIn (t p q : Obj U) : P.stepCode K t p q ∈ᵛ P.space K :=
  branchCode _ _ _ _

theorem stepTerm {C : Context U} {u v w : C.X → Obj U}
    (h : Term C u) (k : Term C v) (l : Term C w) :
    Term C (fun s => P.stepCode K (u s) (v s) (w s)) :=
  branchTerm K P.stock (leafTerm h) (branchTerm K P.stock k l)

end System

end Target.Generation

end ReasonProblem.Diagrams.Reflection
