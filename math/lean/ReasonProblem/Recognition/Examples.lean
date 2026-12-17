import ReasonProblem.Recognition.Boundary
import ReasonProblem.Recognition.Sufficient
import Mathlib.Computability.Halting

/-! Two ways in which finite evidence can fall short of search.
The comparison with halting uses the conventional numbering of
partial recursive functions in the surrounding proof. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper FirstSuccess StabilitySearch Completions FiniteRecord
open Questions Satisfaction Possibility Current Evidence
noncomputable section

theorem all_counts (P : ℕ → Prop) : TwoSided premise (countTask P 0) := by
  have same (s : Input) : ∃ l, ∀ t : Input, Agree reads l s t →
      (countTask P 0 s.val ↔ countTask P 0 t.val) := by
    refine ⟨trials (index s+1),fun t h => ?_⟩
    rw [at_input,at_input,same_prefix h (by omega)]
  constructor
  · intro s c p
    obtain ⟨l,e⟩ := same ⟨s,c⟩
    exact ⟨l,fun t d g => (e ⟨t,d⟩ g).mp p⟩
  intro s c p
  obtain ⟨l,e⟩ := same ⟨s,c⟩
  exact ⟨l,fun t d g => mt (e ⟨t,d⟩ g).mpr p⟩

def stopsOnZero (n : ℕ) := ((Denumerable.ofNat Nat.Partrec.Code n).eval 0).Dom

theorem one_side :
    Recognized premise (countTask stopsOnZero) ∧ ¬Decided premise (countTask stopsOnZero) := by
  rw [count_recognized,count_decided]
  constructor
  · have h := ComputablePred.halting_problem_re 0
    unfold REPred at h
    exact h.comp (Primrec.ofNat Nat.Partrec.Code).to_comp
  intro c
  apply ComputablePred.halting_problem 0
  exact (pull c (Computable.encode (α := Nat.Partrec.Code))).of_eq fun i =>
    by simp [stopsOnZero]

def arithmetic (m : Mode) (n : ℕ) := asked m (standard.symm n)

theorem no_search (m : Mode) :
    ReadsTruth m (arithmetic m) ∧ ¬Recognized premise (countTask (arithmetic m)) := by
  have ok : ReadsTruth m (arithmetic m) := by
    intro k q
    simpa only [arithmetic,Equiv.symm_apply_apply,Sentences.code] using sentence m q
  exact ⟨ok,fun h => beyond_search m (necessary h) ok⟩

theorem contrast :
    DecidesAll coded ∧ ∃ P, Observable answer P ∧ Eludes coded P := by
  have many : ¬Finite {s // coded s} := by
    let f (n : ℕ) : Replies := fun i => decide (i = n)
    let a (n : ℕ) : {s // coded s} := ⟨system (f n),_,rfl⟩
    have inj : Function.Injective a := by
      intro i j e
      have k := congrArg (fun s => Possibility.decode s.val) e
      change Possibility.decode (system (f i)) = Possibility.decode (system (f j)) at k
      rw [recovered,recovered] at k
      simpa [f] using congrFun k i
    exact (Infinite.of_injective a inj).not_finite
  exact ⟨decision_boundary.mpr Possibility.bounded,infinite_gap (ask 0) many⟩

end
end ReasonProblem.Recognition
