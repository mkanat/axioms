import ReasonProblem.Storage.Stack
import ReasonProblem.Decision

/-! What fails with only two individuals? The lower bound concerns a
supplied opaque participant and a fixed start. It does not concern a
supplied spelling, or a computation that can create further individuals. -/
namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper Decision Completions

variable {I : Type} [Fintype I] {a b : I}

/-- Even allowing any dependence of each proposed question on the input
reference, no legal question can give the first distinction. -/
theorem no_reader (ab : a ≠ b) (few : Fintype.card I < 3)
    {S Q A : Type} (legal : Q → W I → Question I)
    (read : W I → Q → A) (rule : Strategy S Q A) (initial : S)
    (total : ∀ w, ∃ r, Returns read rule (weights (spell a b w)) initial r) :
    ¬ ∀ w r, Returns read rule (weights (spell a b w)) initial r → (r = true ↔ w = []) := by
  intro correct
  obtain ⟨r,h⟩ := total []
  have yes := (correct [] r h).mpr rfl
  have diff := halves ab []
  have h' : Returns read rule (weights (spell a b [false])) initial r := by
    cases h with
    | done e => exact .done e
    | @query _ q _ _ _ _ =>
      exact (few.not_ge (legal q (weights (spell a b []))).ok.three).elim
  exact diff.1.ne (congrArg (share a b) ((correct _ _ h').mp yes))

omit [Fintype I] in
/-- Even the formal pair operation, allowing repeated slots, is
monotone in the contribution of any one input. This is stronger than
the statement restricted to legal pairings. -/
theorem monotone (b : I) {u v : W I} (e : u b ≤ v b) (t : Term (Option I)) :
    t.eval pair (fun i => i.elim u atom) b ≤ t.eval pair (fun i => i.elim v atom) b := by
  induction t with
  | point i => cases i <;> first | exact e | exact le_rfl
  | joint l r a d =>
    rw [Term.eval,Term.eval,pair_apply,pair_apply]
    exact div_le_div_of_nonneg_right (add_le_add a d) (by norm_num)

omit [Fintype I] in
theorem cannot_interchange (ab : a ≠ b) (t : Term (Option I)) :
    let x := weights (spell a b [false])
    let y := weights (spell a b [true])
    ¬ (t.eval pair (fun i => i.elim x atom) = y ∧ t.eval pair (fun i => i.elim y atom) = x) := by
  intro x y h
  have lt : x b < y b := (halves ab []).1.trans (halves ab []).2
  have e := monotone b lt.le t
  rw [h.1,h.2] at e
  exact lt.not_ge e

end ReasonProblem.Inscription
