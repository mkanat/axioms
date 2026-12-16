import ReasonProblem.Questions.Clause

/-! Build the table as a single finite arithmetic question. A new
row asks the previous question about earlier codes. No simultaneous
choice of truths, assignments or predicates enters the recursion. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Satisfaction
open Quantity CollectionOrderSyntax Numbering Arity

open Describe

def update (m : Mode) (w : Count → Prop) (n i : Count) :=
  if agrees (firstPart i) n then clause m w n (secondPart i) else w i

abbrev Step := Defines (fun m r d => update m (d none) (here (outer r)) (here r) :
  Questions.Meaning (Option (Option Empty)) (Option Empty))

def instruction : Step :=
  Defines.choose Names.last.left Names.last.up (formula none Names.last.up Names.last.right)
    (.test none Names.last)

def extend (p : Step) (n : Count) (w : Writing) :=
  p.text.compile (bind absent n) (bind Empty.elim w)

theorem inserted (p : Step) (m : Mode) (n : Count) (w : Writing) (i : Count) :
    m.asks (extend p n w) i ↔ update m (m.asks w) n i :=
  (m.compiled _ _ _ p.numerical i).trans (p.correct m _ _)

theorem new_row (p : Step) (m : Mode) (n : Count) (w : Writing) (e : Count) :
    row m (m.asks (extend p n w)) n e ↔ clause m (m.asks w) n e := by
  apply (inserted p m n w _).trans
  rw [update,firstPart_key,secondPart_key,ite_eq_left ((agrees_iff _ _).mpr rfl)]

theorem kept (p : Step) (m : Mode) (n : Count) (w : Writing) :
    SameBelow m (m.asks w) (m.asks (extend p n w)) n := by
  intro i h e
  apply Iff.symm
  apply (inserted p m n w _).trans
  rw [update,firstPart_key,ite_eq_right (fun t => h.ne ((agrees_iff _ _).mp t))]
  exact Iff.rfl

theorem next_table (p : Step) (m : Mode) {n : Count} {w : Writing} (h : Correct m (m.asks w) n) :
    Correct m (m.asks (extend p n w)) (next n) := by
  intro c b e
  have g := lt_next.mp b
  apply Iff.trans _ ((kept p m n w).test g e)
  rcases g.cases with rfl|u
  · exact new_row p m _ _ _
  exact ((kept p m n w) c u e).symm.trans (h c u e)

def initial := write ⟨_,.empty⟩
def table := Attach.recOn initial (extend instruction)

theorem built (m : Mode) : ∀ n, Correct m (m.asks (table n)) n := by
  apply Attach.every
  · exact fun c e => (not_lt_zero c e).elim
  intro n h
  have k : table (next n) = extend instruction n (table n) :=
    Attach.continue_at (P := fun _ => Writing) _ _ n
  rw [k]
  exact next_table _ _ h

theorem forced {m : Mode} {n : Count} {w z : Count → Prop}
    (p : Correct m w n) (q : Correct m z n) : SameBelow m w z n := by
  apply descend
  intro i ih u e
  have g : SameBelow m w z i := fun j h => ih j h (h.then_le u.le)
  exact (p i u e).trans ((g.test (le_self _) e).trans (q i u e).symm)

end Satisfaction
end ReasonProblem.Questions
