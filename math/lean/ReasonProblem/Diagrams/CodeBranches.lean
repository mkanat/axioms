import ReasonProblem.Diagrams.BoundAlphabet

/-! First-order tests for unary and binary constructors. A recognized tag
determines its arguments up to equivalence. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

def One (K : Carrier U) (s : Obj U) (n : Sign) (p : Obj U → Prop) :=
  ∃ a, a ∈ᵛ K.signs ∧ s ≈ᵛ K.tag n a ∧ p a

def Two (K : Carrier U) (s : Obj U) (n : Sign) (p : Obj U → Obj U → Prop) :=
  ∃ a b, a ∈ᵛ K.signs ∧ b ∈ᵛ K.signs ∧ s ≈ᵛ K.two n a b ∧ p a b

variable {C : Context U} {s : C.X → Obj U}

theorem oneFormula (K : Carrier U) (n : Sign) {p : C.X → Obj U → Prop} (k : Term C s)
    (h : Says C.more (fun w => p w.1 w.2)) :
    Says C (fun w => K.One (s w) n (p w)) := by
  unfold One
  apply Says.existsOne
  exact ((Term.here _).mem (.param _)).and ((k.old.eq (K.tagTerm n (.here _))).and h)

theorem twoFormula (K : Carrier U) (n : Sign) {p : C.X → Obj U → Obj U → Prop}
    (k : Term C s) (h : Says C.more.more (fun w => p w.1.1 w.1.2 w.2)) :
    Says C (fun w => K.Two (s w) n (p w)) := by
  unfold Two
  apply Says.existsOne
  apply Says.existsOne
  have l := (Term.here C).old
  have r := Term.here C.more
  exact (l.mem (.param _)).and ((r.mem (.param _)).and
    ((k.old.old.eq (K.twoTerm n l r)).and h))

variable {x y z : Obj U} {n m : Sign} {p : Obj U → Prop} {q : Obj U → Obj U → Prop}


theorem oneAt (h : x ∈ᵛ K.signs) (f : FormulaFor p) :
    K.One (K.tag n x) n p ↔ p x := by
  refine ⟨?_,fun t => ⟨x,h,.refl _,t⟩⟩
  rintro ⟨a,i,e,u⟩
  exact (f.respects (tagParts h i e).2).mpr u

theorem twoAt (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) (f : Relation q) :
    K.Two (K.two n x y) n q ↔ q x y := by
  refine ⟨?_,fun t => ⟨x,y,l,r,.refl _,t⟩⟩
  rintro ⟨a,b,i,j,e,u⟩
  obtain ⟨_,g,k⟩ := twoParts l r i j e
  exact (Relation.respects f g k).mpr u

theorem wrongOne (h : x ∈ᵛ K.signs) (k : n ≠ m) : ¬K.One (K.tag n x) m p :=
  fun ⟨_,i,e,_⟩ => k (tagParts h i e).1

theorem wrongTwo (h : x ∈ᵛ K.signs) (k : n ≠ m) : ¬K.Two (K.tag n x) m q :=
  fun ⟨_,_,i,j,e,_⟩ => k (tagParts (t := m) h (joined i j) e).1

theorem blankOne : ¬K.One empty n p :=
  fun ⟨a,_,e,_⟩ => K.apart (K.literal n) a e.symm

theorem blankTwo : ¬K.Two empty n q :=
  fun ⟨a,b,_,_,e,_⟩ => K.apart (K.literal n) (K.bracket a b) e.symm

omit [Fragment U] in
theorem omitLeft {P Q R : Prop} (h : ¬P) (k : Q ↔ R) : P ∨ Q ↔ R :=
  ⟨fun u => k.mp (u.resolve_left h),fun u => .inr (k.mpr u)⟩

omit [Fragment U] in
theorem omitRight {P Q R : Prop} (h : P ↔ R) (k : ¬Q) : P ∨ Q ↔ R :=
  ⟨fun u => h.mp (u.resolve_right k),fun u => .inl (h.mpr u)⟩

omit [Fragment U] in
theorem denyBoth {P Q : Prop} (h : ¬P) (k : ¬Q) : ¬(P ∨ Q) := fun u => u.elim h k

variable {g h X Y : Obj U}

theorem Needs.child (k : K.Needs (Agree Y g h) z)
    (i : x ∈ᵛ K.signs) (e : z ≈ᵛ K.tag n x) : Agree Y g h x :=
  (k _ _ (K.lit n) i e).2.1

theorem Needs.grand (k : K.Needs (Agree Y g h) z)
    (l : x ∈ᵛ K.signs) (r : y ∈ᵛ K.signs) (e : z ≈ᵛ K.two n x y) :
    Agree Y g h x ∧ Agree Y g h y :=
  (k _ _ (K.lit n) (joined l r) e).2.2 _ _ l r (.refl _)

theorem oneChange {r : Obj U → Prop}
    (h : ∀ a, a ∈ᵛ K.signs → z ≈ᵛ K.tag n a → (p a ↔ r a)) :
    K.One z n p ↔ K.One z n r :=
  ⟨fun ⟨a,i,e,t⟩ => ⟨a,i,e,(h a i e).mp t⟩,
    fun ⟨a,i,e,t⟩ => ⟨a,i,e,(h a i e).mpr t⟩⟩

theorem twoChange {r : Obj U → Obj U → Prop}
    (h : ∀ a b, a ∈ᵛ K.signs → b ∈ᵛ K.signs → z ≈ᵛ K.two n a b → (q a b ↔ r a b)) :
    K.Two z n q ↔ K.Two z n r :=
  ⟨fun ⟨a,b,i,j,e,t⟩ => ⟨a,b,i,j,e,(h a b i j e).mp t⟩,
    fun ⟨a,b,i,j,e,t⟩ => ⟨a,b,i,j,e,(h a b i j e).mpr t⟩⟩

end Carrier
end Target
end ReasonProblem.Diagrams.Reflection
