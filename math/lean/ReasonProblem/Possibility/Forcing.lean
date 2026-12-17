import ReasonProblem.Possibility.Sentences
import ReasonProblem.Rules.Comparison

/-! Merely proving that some system would answer correctly is
insufficient to supply that system with a finite record. We test
agreement on actual codes of closed sentences. -/
namespace ReasonProblem.Possibility.Sentences
open StabilitySearch Current Questions Written Completions Evidence Numbering
open Satisfaction
noncomputable section

def code {k : Script.Kind} (q : Claim Closed Empty k) := claim empty q

def CorrectOn (m : Mode) (s : World) :=
  ∀ {k : Script.Kind} (q : Claim Closed Empty k),
    look s (code q) = true ↔ m.interprets q absent

theorem possible (m : Mode) : ∃ s, coded s ∧ CorrectOn m s :=
  ⟨system (pattern (asked m)),⟨_,rfl⟩,fun q =>
    (answers (asked m) _).trans (sentence m q)⟩

theorem unwritten (m : Mode) (w : Writing) :
    ¬∀ {k : Script.Kind} (q : Claim Closed Empty k),
      m.asks w (code q) ↔ m.interprets q absent := by
  intro h
  cases m
  · exact Truth.no_truth (Questions.read w).2 (fun q => (h q).mpr)
      (fun q e => mt (h q).mp e)
  exact Truth.no_negative_truth (Questions.read w).2 (fun q => (h q).symm)

def numeralAt : ℕ → Expr Empty
  | 0 => .base
  | n+1 => .step (numeralAt n)

private theorem large (n : ℕ) : n ≤ standard (term empty (numeralAt n)) := by
  induction n with
  | zero => exact Nat.zero_le _
  | succ n ih => exact lt_of_le_of_lt ih ((SecondOrder.order _ _).mp
      (ReasonProblem.Selection.key_right _ Mark.step))

theorem unbounded (n : ℕ) :
    ∃ q : Claim Closed Empty .unit, n ≤ standard (code q) := by
  let x := term empty (numeralAt n)
  have a := (SecondOrder.order _ _).mp (ReasonProblem.Selection.key_left x x)
  have b := (SecondOrder.order _ _).mp (ReasonProblem.Selection.key_right
    (ReasonProblem.Selection.key x x) Mark.equal)
  exact ⟨.eq (numeralAt n) (numeralAt n),(large n).trans (a.trans b).le⟩

theorem not_forced {m : Mode} {s : World} (h : coded s) (right : CorrectOn m s)
    (qs : List (Question I)) :
    ∃ t, coded t ∧ Agree answer qs s t ∧ ¬CorrectOn m t := by
  obtain ⟨p,rfl⟩ := h
  obtain ⟨n,e⟩ := finite_record qs
  obtain ⟨q,l⟩ := unbounded n
  let j := standard (code q)
  let f : Replies := fun i => if i = j then !(p j) else p i
  have early : Prefix p f n := by
    intro i k
    simp only [f,ite_eq_right (show i ≠ j from ne_of_lt (k.trans_le l))]
  refine ⟨system f,⟨_,rfl⟩,e p f early,fun u => ?_⟩
  have z := (right q).trans (u q).symm
  rw [retrieve,retrieve] at z
  change p j = true ↔ f j = true at z
  simp [f] at z

/-- Even a strategy promised membership of the coded family cannot
in general decide whether a supplied system is correct on all codes. -/
theorem no_test (m : Mode) {S : Type} (rule : Rule I S) (start : S)
    (total : ∀ s, coded s → ∃ b, Decision.Returns answer rule s start b) :
    ¬∀ s, coded s → ∀ b, Decision.Returns answer rule s start b → (b = true ↔ CorrectOn m s) := by
  intro decides
  obtain ⟨s,h,ok⟩ := possible m
  obtain ⟨b,r⟩ := total s h
  obtain ⟨qs,e⟩ := Decision.replay r
  obtain ⟨t,k,a,bad⟩ := not_forced h ok qs
  exact bad ((decides t k b (e t a)).mp ((decides s h b r).mpr ok))

end
end ReasonProblem.Possibility.Sentences
