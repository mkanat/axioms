import ReasonProblem.Diagrams.BindingSlots

/-! For a table indexed by a sign with a pair of columns, the recursion theorem
gives the equation directly at any two permitted arguments. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

structure Step (K : Carrier U) (X Y : Obj U) where
  read : Obj U → Obj U → Obj U → Obj U → Prop
  formula : ∀ {C : Context U} {s g x y : C.X → Obj U},
    Term C s → Term C g → Term C x → Term C y →
    Says C (fun u => read (s u) (g u) (x u) (y u))
  uses : ∀ {s g h x y : Obj U}, s ∈ᵛ K.signs → x ∈ᵛ X → y ∈ᵛ Y →
    K.Needs (Agree (product X Y) g h) s → (read s g x y ↔ read s h x y)

def Test (g s x y : Obj U) := Edge g s (ordered x y)

variable {C : Context U} {a b c d : C.X → Obj U}

theorem testFormula (f : Term C a) (k : Term C b) (l : Term C c) (r : Term C d) :
    Says C (fun w => Test (a w) (b w) (c w) (d w)) := f.edge k (l.ordered r)

variable {s g h x y t u v w X Y : Obj U}

theorem testEq (p : g ≈ᵛ t) (q : s ≈ᵛ u) (l : x ≈ᵛ v) (r : y ≈ᵛ w) :
    Test g s x y ↔ Test t u v w := edgeEq p q (orderedEq l r)

theorem Agree.test (e : Agree (product X Y) g h s) (l : x ∈ᵛ X) (r : y ∈ᵛ Y) :
    Test g s x y ↔ Test h s x y := e _ (productPair.mpr ⟨l,r⟩)

namespace Step
variable (R : K.Step X Y)

theorem rel (s g : Obj U) : Relation (R.read s g) :=
  fun x y => R.formula (.param _) (.param _) x y

def op : K.Operation (product X Y) where
  run s g := Match (R.read s g)
  formula := by
    intro C s g y k h j
    unfold Match
    apply Says.existsOne
    apply Says.existsOne
    have a := (Term.here C).old
    have b := Term.here C.more
    exact (j.old.old.eq (a.ordered b)).and (R.formula k.old.old h.old.old a b)
  uses := by
    intro s g h z i j e
    obtain ⟨x,y,l,r,q⟩ := productAt.mp j
    have atPair (t : Obj U) : Match (R.read s t) z ↔ R.read s t x y :=
      (FormulaFor.respects (Property.form (matched (R.rel s t))) q).trans (matchPair (R.rel s t))
    exact (atPair g).trans ((R.uses i l r e).trans (atPair h).symm)

def table := R.op.graph

theorem atPair (i : s ∈ᵛ K.signs) (l : x ∈ᵛ X) (r : y ∈ᵛ Y) :
    Test R.table s x y ↔ R.read s R.table x y :=
  (R.op.equation i (productPair.mpr ⟨l,r⟩)).trans (matchPair (R.rel s R.table))

end Step

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
