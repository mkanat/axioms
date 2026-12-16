import ReasonProblem.Questions.Calculate
import ReasonProblem.Questions.Define

/-! The local test for a proposed satisfaction table. A row
may consult only earlier rows. The test is an arithmetic formula
with one predicate parameter, even at the two number binders. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Satisfaction
open Quantity CollectionOrderSyntax Numbering Arity

open Program

def row (_m : Mode) (w : Count → Prop) (c e : Count) := w (key c e)
def prior (m : Mode) (w : Count → Prop) (n c e : Count) := c <ₙ n ∧ row m w c e

def clause (m : Mode) (w : Count → Prop) (n e : Count) :=
  let tag := firstPart n
  let a := secondPart n
  let x := firstPart a
  let y := secondPart a
  let p := prior m w n
  if agrees tag Mark.equal then valueOf e x = valueOf e y
  else if agrees tag Mark.both then p x e ∧ p y e
  else if agrees tag Mark.either then m.wrap (p x e ∨ p y e)
  else if agrees tag Mark.give then p x e → p y e
  else if agrees tag Mark.all then ∀ i, p a (key i e)
  else if agrees tag Mark.witness then m.wrap (∃ i, p a (key i e))
  else False

def Correct (m : Mode) (w : Count → Prop) (n : Count) :=
  ∀ c, c <ₙ n → ∀ e, row m w c e ↔ clause m w c e

def SameBelow (m : Mode) (w z : Count → Prop) (n : Count) :=
  ∀ c, c <ₙ n → ∀ e, row m w c e ↔ row m z c e

variable {m : Mode} {w z : Count → Prop} {n c : Count}

theorem SameBelow.look (h : SameBelow m w z n) (g : c ≤ₙ n) (x e : Count) :
    prior m w c x e ↔ prior m z c x e :=
  ⟨fun b => ⟨b.1,(h x (b.1.then_le g) e).mp b.2⟩,
   fun b => ⟨b.1,(h x (b.1.then_le g) e).mpr b.2⟩⟩

theorem branch {A B P Q : Prop} (b : Bool) (e : A ↔ B) (g : P ↔ Q) :
    (if b then A else P) ↔ (if b then B else Q) := by
  cases b
  · exact g
  exact e

theorem SameBelow.test (h : SameBelow m w z n) (g : c ≤ₙ n) (e : Count) :
    clause m w c e ↔ clause m z c e := by
  let u := h.look g
  unfold clause
  apply branch _ Iff.rfl
  apply branch _ (and_congr (u _ _) (u _ _))
  apply branch _ (m.congr (or_congr (u _ _) (u _ _)))
  apply branch _ (imp_congr (u _ _) (u _ _))
  apply branch _ (forall_congr' fun _ => u _ _)
  apply branch _ (m.congr (exists_congr fun _ => u _ _))
  exact Iff.rfl

open Describe

variable {V W : Type} {f g a : Env V → Count}

def previous (j : W) (k : Names f) (x : Names g) (e : Names a) :
    Defines (fun m r d => prior m (d j) (f r) (g r) (a r)) :=
  (Defines.lt x k).both (.test j (x.couple e))

def formula (j : W) (k : Names f) (e : Names g) :
    Defines (fun m r d => clause m (d j) (f r) (g r)) :=
  let tag := k.left
  let body := k.right
  let x := body.left
  let y := body.right
  let l := previous j k x e
  let r := previous j k y e
  let under := previous j k.up body.up (Names.last.couple e.up)
  let inside := fun (m : Mode) (r : Env V) (d : W → Count → Prop) (i : Count) =>
    prior m (d j) (f r) (secondPart (f r)) (key i (g r))
  Defines.choose tag (.value Mark.equal) (Defines.same (calculation e x) (calculation e y)) <|
  Defines.choose tag (.value Mark.both) (l.both r) <|
  Defines.choose tag (.value Mark.either) (l.either r) <|
  Defines.choose tag (.value Mark.give) (l.give r) <|
  Defines.choose tag (.value Mark.all) (Defines.all (R := inside) under) <|
  Defines.choose tag (.value Mark.witness) (Defines.witness (R := inside) under) Defines.no

def requirements (j : W) (k : Names f) :
    Defines (fun m r d => Correct m (d j) (f r)) := by
  unfold Correct
  apply Defines.all
  apply Defines.give (Defines.lt Names.last k.up)
  apply Defines.all
  exact (Defines.test j (Names.last.up.couple Names.last)).iff
    (formula j Names.last.up Names.last)

end Satisfaction
end ReasonProblem.Questions
