import ReasonProblem.Translation.Rate
import ReasonProblem.Series.BothWays
import Mathlib.Computability.RE

/-! Ordinary enumerable predicates are exactly the occurrence questions.
The conventional comparison uses classical logic in the reverse direction
of the two-search argument. -/
namespace ReasonProblem.Interpret.Recursive
open Current Script Simulate Instructions Thirds

def occurs (s : Search) (n : ℕ) := s.Appears (standard.symm n)

def evidence (s : Search) : Certificate :=
  ⟨fun i k => if s.check i k then next zero else zero,
    conditional s.test (Instructions.value _ (next zero)) (Instructions.value _ zero)⟩

theorem enumerable (s : Search) : REPred (occurs s) := by
  apply (can_run (evidence s)).dom_re.of_eq
  intro n
  obtain ⟨x,rfl⟩ := standard.surjective n
  rw [occurs,standard.symm_apply_apply]
  constructor
  · intro h
    have k := Part.get_mem h
    obtain ⟨y,e⟩ := standard.surjective ((runUntil (evidence s) (standard x)).get h)
    rw [← e] at k
    obtain ⟨m,g⟩ := found (evidence s) x y k
    change (if s.check x m then next zero else zero) = _ at g
    split at g
    · exact ⟨m,by assumption⟩
    exact (Arithmetic.no_zero _ g.symm).elim
  rintro ⟨m,g⟩
  exact terminates _ _ zero ⟨m,ite_eq_left g⟩

theorem occurrence (p : ℕ → Prop) :
    REPred p ↔ ∃ s : Search, ∀ x, s.Appears x ↔ p (standard x) := by
  constructor
  · intro h
    unfold REPred at h
    obtain ⟨d,e⟩ := writes (h.map (Computable.const (0 : ℕ)).to₂)
    refine ⟨⟨d.accepts,d.check⟩,fun x => ?_⟩
    have t (y : Count) : d.Reports x y ↔ p (standard x) ∧ standard y = 0 := by
      rw [e]
      simp [Part.mem_map_iff,Part.mem_assert_iff,eq_comm]
    constructor
    · rintro ⟨k,g⟩
      exact ((t _).mp ⟨k,d.retrieves g⟩).1
    intro a
    obtain ⟨k,g⟩ := (t zero).mpr ⟨a,rfl⟩
    exact ⟨k,(d.gets g).1⟩
  rintro ⟨s,e⟩
  exact (enumerable s).of_eq fun i => (e (standard.symm i)).trans
    (by rw [standard.apply_symm_apply])

theorem decides (s : Search) :
    ComputablePred (occurs s) ↔ Nonempty s.Replies := by
  rw [ComputablePred.computable_iff_re_compl_re',and_iff_right (enumerable s),
    occurrence,s.both_ways (fun _ => Classical.em _)]
  exact exists_congr fun t => forall_congr' fun i => by simp only [occurs,standard.symm_apply_apply]

theorem classification (s : Search) :
    ComputablePred (occurs s) ↔ Effective (supremum s) :=
  (decides _).trans (answers_iff _).symm

theorem rate_decides (s : Search) :
    (∃ f, Computable f ∧ Rate s f) ↔ ComputablePred (occurs s) :=
  (rate_iff s).trans (classification _).symm

theorem all_searches {p : ℕ → Prop} (h : REPred p) :
    ∃ s, occurs s = p ∧ (ComputablePred p ↔ Effective (supremum s)) ∧
      (ComputablePred p ↔ ∃ f, Computable f ∧ Rate s f) := by
  obtain ⟨s,e⟩ := (occurrence p).mp h
  have a : occurs s = p := funext fun i =>
    propext ((e (standard.symm i)).trans (by rw [standard.apply_symm_apply]))
  exact ⟨s,a,a ▸ classification s,a ▸ (rate_decides s).symm⟩

end ReasonProblem.Interpret.Recursive
