import ReasonProblem.Questions.Rows

/-! An entry of a table passing the stated test has exactly
the meaning of the given formula. This holds at arbitrary assignments
and in both modes. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Satisfaction
open Quantity CollectionOrderSyntax Numbering Arity

open Program

private theorem above (x : Count) : agrees (next x) zero = false := by
  cases e : agrees (next x) zero
  · rfl
  exact (no_zero x ((agrees_iff _ _).mp e)).elim

private theorem below (x : Count) : agrees zero (next x) = false := by
  cases e : agrees zero (next x)
  · rfl
  exact (no_zero x ((agrees_iff _ _).mp e).symm).elim

private theorem same (x y : Count) : agrees (next x) (next y) = agrees x y :=
  same_answer ((agrees_iff _ _).trans ((Iff.intro cancel (congrArg next)).trans
    (agrees_iff _ _).symm))

variable (m : Mode) (w : Count → Prop) (e x y : Count)

theorem empty_at : clause m w Numbering.start e ↔ False := by
  rw [clause,Numbering.start,firstPart_key]
  simp only [Mark.give,Mark.either,Mark.both,Mark.equal,Mark.witness,Mark.all,Mark.step,Mark.base,
    Mark.ref,below,same,-eq_self]
  exact Iff.rfl

theorem eq_at : clause m w (equal x y) e ↔ valueOf e x = valueOf e y := by
  rw [clause,equal,binary,firstPart_key,secondPart_key,firstPart_key,secondPart_key]
  exact ite_eq_left ((agrees_iff _ _).mpr rfl) |>.to_iff

theorem both_at : clause m w (both x y) e ↔
    prior m w (both x y) x e ∧ prior m w (both x y) y e := by
  rw [clause,Numbering.both,binary,firstPart_key,secondPart_key,firstPart_key,secondPart_key]
  simp only [Mark.both,Mark.equal,Mark.witness,
    Mark.all,Mark.step,Mark.base,Mark.ref,above,same,-eq_self]
  exact Iff.rfl

theorem either_at : clause m w (either x y) e ↔
    m.wrap (prior m w (either x y) x e ∨ prior m w (either x y) y e) := by
  rw [clause,Numbering.either,binary,firstPart_key,secondPart_key,firstPart_key,secondPart_key]
  simp only [Mark.either,Mark.both,
    Mark.equal,Mark.witness,Mark.all,Mark.step,Mark.base,Mark.ref,above,same,-eq_self]
  exact Iff.rfl

theorem give_at : clause m w (give x y) e ↔
    (prior m w (give x y) x e → prior m w (give x y) y e) := by
  rw [clause,Numbering.give,binary,firstPart_key,secondPart_key,firstPart_key,secondPart_key]
  simp only [Mark.give,Mark.either,Mark.both,
    Mark.equal,Mark.witness,Mark.all,Mark.step,Mark.base,Mark.ref,above,same,-eq_self]
  exact Iff.rfl

theorem all_at : clause m w (all x) e ↔ ∀ i, prior m w (all x) x (key i e) := by
  rw [clause,Numbering.all,firstPart_key,secondPart_key]
  simp only [Mark.give,Mark.either,Mark.both,
    Mark.equal,Mark.witness,Mark.all,Mark.step,Mark.base,Mark.ref,below,same,-eq_self]
  exact Iff.rfl

theorem witness_at : clause m w (witness x) e ↔
    m.wrap (∃ i, prior m w (witness x) x (key i e)) := by
  rw [clause,Numbering.witness,firstPart_key,secondPart_key]
  simp only [Mark.give,Mark.either,Mark.both,
    Mark.equal,Mark.witness,Mark.all,Mark.step,Mark.base,Mark.ref,above,below,same,-eq_self]
  exact Iff.rfl

end Satisfaction
end ReasonProblem.Questions

namespace ReasonProblem.Questions.Satisfaction
open Current Arithmetic Quantity CollectionOrderSyntax Numbering Arity Written Script Selection

variable {m : Mode} {w : Count → Prop} {n e k : Count}

theorem earlier {x : Count} {A : Prop} (h : x <ₙ k) (g : row m w x e ↔ A) :
    prior m w k x e ↔ A :=
  ⟨fun t => g.mp t.2,fun t => ⟨h,g.mpr t⟩⟩

theorem agrees_on {V : Type} {s : Kind} {a : Scope V} {r : V → Count}
    (ok : Correct m w n) (q : Claim Closed V s) (u : claim a q <ₙ n) (b : Assignment a r e) :
    row m w (claim a q) e ↔ m.interprets q r := by
  induction q generalizing e with
  | test j => exact Empty.elim j
  | empty =>
    apply (ok _ u e).trans
    apply (empty_at _ _ _).trans
    cases m
    · exact Iff.rfl
    exact ⟨False.elim,Mode.translated.refuted⟩
  | eq x y =>
    apply (ok _ u e).trans
    apply (eq_at _ _ _ _ _).trans
    rw [expression b x,expression b y]
    apply Iff.trans (m.eq r (W := Empty) (D := Writing) Empty.elim x y).symm
    cases m <;> exact Iff.rfl
  | both x y l j =>
    apply (ok _ u e).trans
    apply (both_at _ _ _ _ _).trans
    have i := left_short Mark.both (claim a x) (claim a y)
    have v := right_short Mark.both (claim a x) (claim a y)
    have c := and_congr (earlier i (l (i.then_le u.le) b)) (earlier v (j (v.then_le u.le) b))
    apply c.trans
    have k := (m.pair r (W := Empty) (D := Writing) Empty.elim (includeClaim Empty x) (includeClaim Empty y)).trans
      (and_congr (m.included _ _ _) (m.included _ _ _))
    exact k.symm.trans (m.included (.both x y) r (W := Empty) (D := Writing) Empty.elim)
  | either x y l j =>
    apply (ok _ u e).trans
    apply (either_at _ _ _ _ _).trans
    have i := left_short Mark.either (claim a x) (claim a y)
    have v := right_short Mark.either (claim a x) (claim a y)
    have c := m.congr (or_congr (earlier i (l (i.then_le u.le) b)) (earlier v (j (v.then_le u.le) b)))
    cases m <;> exact c
  | give x y l j =>
    apply (ok _ u e).trans
    apply (give_at _ _ _ _ _).trans
    have i := left_short Mark.give (claim a x) (claim a y)
    have v := right_short Mark.give (claim a x) (claim a y)
    have c := imp_congr (earlier i (l (i.then_le u.le) b)) (earlier v (j (v.then_le u.le) b))
    cases m <;> exact c
  | all x l =>
    apply (ok _ u e).trans
    apply (all_at _ _ _ _).trans
    have i := key_right (claim a.more x) Mark.all
    have c := forall_congr' fun j => earlier i (l (i.then_le u.le) (b.extend j))
    cases m <;> exact c
  | witness x l =>
    apply (ok _ u e).trans
    apply (witness_at _ _ _ _).trans
    have i := key_right (claim a.more x) Mark.witness
    have c := m.congr (exists_congr fun j => earlier i (l (i.then_le u.le) (b.extend j)))
    cases m <;> exact c

end ReasonProblem.Questions.Satisfaction
