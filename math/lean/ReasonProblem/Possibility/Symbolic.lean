import ReasonProblem.Possibility.Predicates
import ReasonProblem.Rules.Evidence

/-! Finite writings about alternatives. The programs manipulate Collection
numerals. The proof interprets a trial row on a possible system with
the same three individuals, without asking that system for any input. -/
namespace ReasonProblem.Possibility
open Current ReasonProblem.Selection Script BinaryRule Quantify

namespace Writing
open Instructions

def Recorded (d y i : Count) (b : Bool) :=
  member i d = true ∧ member i y = b

theorem recorded_or_not (d y i : Count) (b : Bool) :
    Recorded d y i b ∨ ¬Recorded d y i b := by
  unfold Recorded
  cases member i d <;> cases member i y <;> cases b <;> decide

theorem no_entry (d y i : Count) (u : member i d = false) :
    ¬Recorded d y i true ∧ ¬Recorded d y i false :=
  ⟨fun h => Bool.false_ne_true (u.symm.trans h.1),
   fun h => Bool.false_ne_true (u.symm.trans h.1)⟩

/-- d marks the positions specified in the record and y supplies their
replies. Fill the previously open position i with b in a trial row. -/
def trial (b : Bool) (d y i : Count) :=
  let a := restrict d (fun j => member j y)
  if b then ReasonProblem.Selection.insert i a else a

abbrev Inputs := Kind.both (.both .num .num) .num

def program (b : Bool) : Makes Inputs (fun x => trial b x.1.1 x.1.2 x.2) := by
  let d := (previous .num .num).extend .num
  let y := (last .num .num).extend .num
  let a := filter (s := Inputs) (p := fun x j => member j x.1.2) d
    (inspect (last _ .num) (y.extend .num))
  cases b
  · exact a
  exact adjoin (last _ .num) a

def write (b : Bool) (d y i : Count) :=
  content (run (program b).code (.both (.both (.num d) (.num y)) (.num i))).1

theorem written (b : Bool) (d y i : Count) (u : member i d = false) :
    let a := write b d y i
    (∀ j, member j d = true → member j a = member j y) ∧ member i a = b := by
  have missing : ¬member i d = true := fun t => Bool.false_ne_true (u.symm.trans t)
  let a := restrict d (fun j => member j y)
  have keep (j : Count) (h : member j d = true) : member j a = member j y :=
    Quantity.same_answer ((restricted _ _ j).trans ⟨And.right,fun k => ⟨h,k⟩⟩)
  unfold write
  rw [Script.answer,(program b).ok]
  cases b with
  | false =>
    refine ⟨keep,Quantity.same_answer ⟨fun t => (missing ((restricted _ _ _).mp t).1).elim,
      fun t => (Bool.false_ne_true t).elim⟩⟩
  | true =>
    refine ⟨fun j h => ?_,(inserted _ _ _).mpr (.inl rfl)⟩
    have ne : j ≠ i := fun e => missing (e ▸ h)
    exact (Quantity.same_answer ((inserted i a j).trans
      ⟨fun k => k.resolve_left ne,Or.inr⟩)).trans (keep j h)

/-- Excluded middle for the specified language of finite trials. -/
theorem cases_on_rows (p : Question) (n : Count) {f : Count → Count} (h : Binary f) :
    holds finite p n f ∨ ¬holds finite p n f := by
  have e := solve_ok finite_include p n f h
  cases t : (solve p).bit (n,f) with
  | true => exact .inl (e.mp t)
  | false => exact .inr (fun u => Bool.false_ne_true (t.symm.trans (e.mpr u)))

end Writing

namespace Symbolic
open StabilitySearch
noncomputable section

/-- A numeral specifies a trial with every unlisted reply set to no.
The assignment on all other Similarity questions is the one from §3. -/
def model (a : Count) : World := system (fun i => member (standard.symm i) a)

theorem reads_row (a i : Count) : look (model a) i = member i a :=
  (retrieve _ i).trans (congrArg (fun j => member j a) (standard.symm_apply_apply i))

theorem both_possible (d y i : Count) (u : member i d = false) (b : Bool) :
    let s := model (Writing.write b d y i)
    premise s ∧ (∀ j, member j d = true → look s j = member j y) ∧ look s i = b := by
  obtain ⟨h,e⟩ := Writing.written b d y i u
  exact ⟨initial_preference _,fun j k => (reads_row _ j).trans (h j k),(reads_row _ i).trans e⟩

/-- This is specific to recording final replies of this reader. Keeping
the intermediate answers, or unrelated comparisons, could force more. -/
theorem forced_iff_recorded (d y i : Count) (b : Bool) :
    (∀ s, premise s → (∀ j, member j d = true → look s j = member j y) → look s i = b) ↔
      Writing.Recorded d y i b := by
  constructor
  · intro forced
    have atY := forced (model y) (initial_preference _) (fun j _ => reads_row y j)
    refine ⟨?_,(reads_row y i).symm.trans atY⟩
    cases u : member i d with
    | true => rfl
    | false =>
      obtain ⟨a,h,e⟩ := both_possible d y i u (!b)
      have bad := e.symm.trans (forced _ a h)
      cases b <;> cases bad
  exact fun h s _ kept => (kept i h.1).trans h.2

/-- A quantified variable ranges over the replies read on one lawful system. -/
def systems : Domain := fun g =>
  ∃ s, premise s ∧ ∀ i, g i = number (look s i)

theorem includes : IncludesRows systems :=
  fun a => ⟨model a,initial_preference _,fun i => congrArg number (reads_row a i).symm⟩

theorem same_truth (p : Question) (n : Count) {f : Count → Count} (h : Binary f) :
    holds systems p n f ↔ holds finite p n f :=
  Quantify.agrees p n h includes finite_include

theorem bounded_cases (p : Question) (n : Count) {f : Count → Count} (h : Binary f) :
    holds systems p n f ∨ ¬holds systems p n f := by
  have e := same_truth p n h
  exact (Writing.cases_on_rows p n h).imp e.mpr (fun no yes => no (e.mp yes))

theorem decides (p : Question) (n : Count) (c : Code .num .num) (h : Binary (eval c)) :
    execute p n c = one ↔ holds systems p n (eval c) :=
  Quantify.decides includes p n c h

theorem witness (p : Question) (n : Count) (c : Code .num .num) (h : Binary (eval c))
    (yes : holds systems (.someRule p) n (eval c)) :
    let a := content (run (choose p) (input n c)).1
    premise (model a) ∧ (∀ i, look (model a) i = member i a) ∧
      holds systems p n (weave (eval c) (row a)) := by
  rw [Script.answer]
  exact ⟨initial_preference _,reads_row _,(gives_row includes p n _ h yes).2⟩

/-- For bounded number quantifiers the pattern comes from the decision
itself, including when the formula quantifies over possible systems. -/
theorem comprehension (p : Question) {f : Count → Count} (h : Binary f) :
    ∃ s, premise s ∧ ∀ n, look s n = true ↔ holds systems p n f := by
  obtain ⟨s,a,e⟩ := realizes_patterns (fun n => (solve p).bit (n,f))
  refine ⟨s,a,fun n => ?_⟩
  rw [e]
  exact solve_ok includes p n f h

/-- A formula and a trial numeral suffice as written inputs. The very
same run gives the truth value in both ranges and the reply of one
lawful system at every numeral. -/
theorem written_definition (p : Arity.Single) (a : Count) :
    ∃ s, premise s ∧ ∀ n,
      let yes := content (run (Arity.collect p (rowCode a)) (.num n)).1 = one
      (yes ↔ Arity.means finite p n (eval (rowCode a))) ∧
      (yes ↔ Arity.means systems p n (eval (rowCode a))) ∧
      (yes ↔ look s n = true) := by
  obtain ⟨s,h,e⟩ := comprehension (Arity.problem p) (rowCode_binary a)
  refine ⟨s,h,fun n => ?_⟩
  rw [Arity.as_run]
  exact ⟨Arity.solved finite_include p n _ (rowCode_binary a),
    Arity.solved includes p n _ (rowCode_binary a),
    (decides _ n _ (rowCode_binary a)).trans (e n).symm⟩

theorem unbounded :
    (∃ g, Binary g ∧ systems g ∧ ∀ i, g i = one) ∧
    ¬∃ g, Binary g ∧ finite g ∧ ∀ i, g i = one := by
  obtain ⟨s,a,e⟩ := realizes_patterns (fun _ => true)
  exact ⟨⟨fun _ => one,fun _ => Quantity.le_self _,
    ⟨s,a,fun i => ((number_eq _).mpr (e i)).symm⟩,fun _ => rfl⟩,missing.2⟩

/-- Changing the meaning of the names cannot make a numeral-indexed
list cover all possible readings. The diagonal uses Boolean negation. -/
theorem omitted (book : Count → Count → Bool) :
    ∃ s, premise s ∧ ∀ i, look s i ≠ book i i := by
  obtain ⟨s,h,e⟩ := realizes_patterns (fun i => !(book i i))
  refine ⟨s,h,fun i same => ?_⟩
  have bad := (e i).symm.trans same
  cases k : book i i <;> rw [k] at bad <;> cases bad

end
end Symbolic
end ReasonProblem.Possibility
