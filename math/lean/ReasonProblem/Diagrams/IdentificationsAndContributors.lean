import ReasonProblem.Diagrams.InductionOnTheGrammar

/-! Every expressible equivalence on formed descriptions that respects brackets and
the three regroupings holds of all identifications. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
open Space
namespace Grammar

structure Respects (r : Word → Word → Word → Prop) : Prop where
  self : ∀ {s x}, Form s x → r s x x
  reverse : ∀ {s x y}, r s x y → r s y x
  chain : ∀ {s x y z}, r s x y → r s y z → r s x z
  bracketed : ∀ {s x y a b}, r s x a → r s y b → r s (bracket x y) (bracket a b)
  swap : ∀ {s x y}, Form s x → Form s y → r s (bracket x y) (bracket y x)
  exchange : ∀ {s x y a b}, Form s x → Form s y → Form s a → Form s b →
    r s (bracket (bracket x y) (bracket a b)) (bracket (bracket x a) (bracket y b))
  repeated : ∀ {s x}, Form s x → r s (bracket x x) x

theorem onSame [Cases] {s x y : Word} {r : Word → Word → Word → Prop}
    (g : Triple r) (d : Respects r) (h : Same s x y) : r s x y := by
  obtain ⟨u,k⟩ := g.table
  apply (k _ _ _).mp
  refine supplement (t := Ink.same)
    ⟨stocks u differentTag,forms u (laterTag differentTag),
      contributors u (laterTag (laterTag differentTag)),⟨?_,?_,?_,?_⟩,⟨?_,?_,?_⟩,
      moves u (laterTag (laterTag (laterTag differentTag))).symm⟩ h
  · exact fun _ _ v => here (rules.2.2.2.1.1 _ _ v.1) ((k _ _ _).mpr (d.self v.1))
  · exact fun _ _ _ v => here (rules.2.2.2.1.2.1 _ _ _ v.1)
      ((k _ _ _).mpr (d.reverse ((k _ _ _).mp v.output)))
  · exact fun _ _ _ _ v w => here (rules.2.2.2.1.2.2.1 _ _ _ _ v.1 w.1)
      ((k _ _ _).mpr (d.chain ((k _ _ _).mp v.output) ((k _ _ _).mp w.output)))
  · exact fun _ _ _ _ _ v w => here (rules.2.2.2.1.2.2.2 _ _ _ _ _ v.1 w.1)
      ((k _ _ _).mpr (d.bracketed ((k _ _ _).mp v.output) ((k _ _ _).mp w.output)))
  · exact fun _ _ _ v w => here (rules.2.2.2.2.1.1 _ _ _ v.1 w.1)
      ((k _ _ _).mpr (d.swap v.1 w.1))
  · exact fun _ _ _ _ _ v w a b => here (rules.2.2.2.2.1.2.1 _ _ _ _ _ v.1 w.1 a.1 b.1)
      ((k _ _ _).mpr (d.exchange v.1 w.1 a.1 b.1))
  exact fun _ _ v => here (rules.2.2.2.2.1.2.2 _ _ v.1) ((k _ _ _).mpr (d.repeated v.1))

end Grammar
end

/-! Record formation evidence on each side of an identification. This is one of the
expressible properties respected by all the grammar rules. -/
section
open Space
namespace Grammar

variable {s i j k x y z a b p q : Word}

theorem Listed.here (x s : Word) : Listed (.pair x s) x := rules.1.1 _ _
theorem Listed.next (x : Word) (h : Listed s i) : Listed (.pair x s) i := rules.1.2 _ _ _ h
theorem Form.single (h : Listed s i) : Form s (point i) := rules.2.1.1 _ _ h
theorem Form.joint (h : Form s x) (k : Form s y) : Form s (bracket x y) := rules.2.1.2 _ _ _ h k
theorem Same.symm (h : Same s x y) : Same s y x := rules.2.2.2.1.2.1 _ _ _ h
theorem Same.trans (h : Same s x y) (k : Same s y z) : Same s x z :=
  rules.2.2.2.1.2.2.1 _ _ _ _ h k

theorem Uses.one (x : Word) : Uses (point x) x := rules.2.2.1.1 _
theorem Uses.left (y : Word) (h : Uses x i) : Uses (bracket x y) i :=
  rules.2.2.1.2.1 _ _ _ h
theorem Uses.right (x : Word) (h : Uses y i) : Uses (bracket x y) i :=
  rules.2.2.1.2.2 _ _ _ h

theorem Same.formed [Cases] (h : Same s x y) : Form s x ∧ Form s y := by
  refine onSame (r := fun t a b => Form t a ∧ Form t b)
    (fun n v w => (formName n v).and (formName n w)) ?_ h
  exact ⟨fun a => ⟨a,a⟩,fun a => a.symm,fun a b => ⟨a.1,b.2⟩,
    fun a b => ⟨a.1.joint b.1,a.2.joint b.2⟩,
    fun a b => ⟨a.joint b,b.joint a⟩,fun a b c d =>
      ⟨(a.joint b).joint (c.joint d),(a.joint c).joint (b.joint d)⟩,
    fun a => ⟨a.joint a,a⟩⟩

end Grammar
end

/-! The four-way exchange permutes contributors. This suffices for transporting the
representative witnesses required by Participation. -/
section
open Space
namespace Grammar

variable {s i j k x y z a b p q : Word}

theorem swapFour {P Q R S : Prop} :
    ((P ∨ Q) ∨ R ∨ S) ↔ ((P ∨ R) ∨ Q ∨ S) := by
  have k {a b c d : Prop} : ((a ∨ b) ∨ c ∨ d) → ((a ∨ c) ∨ b ∨ d) := by
    rintro ((l|l)|(l|l))
    · exact .inl (.inl l)
    · exact .inr (.inl l)
    · exact .inl (.inr l)
    exact .inr (.inr l)
  exact ⟨k,k⟩

variable [Cases]

theorem Same.preserves (h : Same s x y) (i : Word) : Uses x i ↔ Uses y i := by
  refine onSame (r := fun _ a b => Uses a i ↔ Uses b i)
    (fun _ v w => (usesName v (.given i)).iff (usesName w (.given i))) ?_ h
  have k (a b c d : Word) := (atJoint (x := bracket a b) (y := bracket c d)
    (i := i)).trans (or_congr atJoint atJoint)
  exact ⟨fun _ => Iff.rfl,fun v => v.symm,fun v w => v.trans w,
    fun v w => atJoint.trans ((or_congr v w).trans atJoint.symm),
    fun _ _ => atJoint.trans (or_comm.trans atJoint.symm),
    fun _ _ _ _ => (k _ _ _ _).trans (swapFour.trans (k _ _ _ _).symm),
    fun _ => atJoint.trans ⟨fun e => e.elim id id,.inl⟩⟩

theorem initially (i : Word) : ¬Listed blank i := by
  intro h
  apply onList (r := fun t _ => ¬Eqv t blank) ?_ ?_ ?_ h (.self _)
  · exact fun v _ => (v.eq (.given blank)).not
  · exact fun _ _ => Eqv.separate _ _
  exact fun _ _ _ _ _ => Eqv.separate _ _

theorem tailOfList (h : Listed (.pair j s) i) : Eqv j i ∨ Listed s i := by
  apply onList (r := fun t x => Eqv (.pair j s) t → Eqv j x ∨ Listed s x)
    ?_ ?_ ?_ h (.self _)
  · exact fun v w => ((Named.given _).eq v).imp
      (((Named.given j).eq w).or Cases.em (listName (.given s) w))
  · exact fun _ _ e => .inl e.parts.1
  exact fun _ _ _ h _ e => .inr ((listName.shift e.parts.2 (.self _)).mpr h)

end Grammar
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
