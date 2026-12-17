import ReasonProblem.Recognition.Necessary
import ReasonProblem.Recognition.Certificates

/-! Row (i,k) asks about the first i+1 trials. Exactly the final
one must succeed. Enable the row by checking certificate k for i. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper FirstSuccess StabilitySearch Completions FiniteRecord
noncomputable section

def trialsFor (check : ℕ × ℕ → Prop) : Book I where
  enabled u := check u.2.unpair
  width u := depth u + 1
  query z := ask z.2
  keep z b := (z.2 = depth z.1) ↔ b = (true,false)

theorem trials_ok {check : ℕ × ℕ → Prop} (h : ComputablePred check) :
    Written (trialsFor check) := by
  have enabled := pull h (Computable.unpair.comp (Computable.snd (α := ℕ)))
  have count := Primrec.succ.to_comp.comp depth_ok
  have t : Computable (fun z : Cell × Pair => z.1.2) := Computable.snd.comp Computable.fst
  have a := relation Primrec.eq t (depth_ok.comp (Computable.fst.comp Computable.fst))
  have b : ComputablePred (fun z : Cell × Pair => z.2 = (true,false)) :=
    relation Primrec.eq Computable.snd (Computable.const _)
  refine ⟨enabled,count,asks_ok.pullback Computable.snd,?_⟩
  apply (either (both a b) (both a.not b.not)).of_eq
  intro z
  simp only [trialsFor]
  tauto

theorem success_iff (s : Input) (i : ℕ) :
    reply (answer s.val (ask i)) = (true,false) ↔ FirstSuccess.success s i := by
  classical
  rw [Prod.mk.injEq]
  exact and_congr decide_eq_true_iff decide_eq_false_iff_not

theorem right_count (s : Input) (u : Row) (check : ℕ × ℕ → Prop) :
    Pass (trialsFor check) s.val u ↔ check u.2.unpair ∧ index s = depth u := by
  simp only [Pass,Accept,trialsFor,success_iff]
  apply and_congr_right
  intro _
  constructor
  · intro h
    exact FirstSuccess.first s ((h _ (Nat.lt_succ_self _)).mp rfl) (fun i k g =>
      k.ne ((h _ (Nat.lt_succ_of_lt k)).mpr g))
  intro e i h
  rw [← e] at h ⊢
  exact ⟨fun a => a.symm ▸ found s,fun t =>
    (Nat.lt_or_eq_of_le (Nat.le_of_lt_succ h)).resolve_left (fun k => earlier s i k t)⟩

theorem count_recognized (P : ℕ → Prop) : Recognized premise (countTask P) ↔ REPred P := by
  refine ⟨necessary,fun h => ?_⟩
  obtain ⟨check,k,e⟩ := certify h
  apply (recognition (ask 0)).mpr
  refine ⟨_,trials_ok k,fun n s t => ?_⟩
  let x : Input := ⟨s,t⟩
  refine (at_input P n x).trans ?_
  rw [e]
  constructor
  · rintro ⟨j,h⟩
    refine ⟨Nat.pair (index x) j,(right_count x _ _).mpr ?_⟩
    simpa [depth] using h
  rintro ⟨m,h⟩
  obtain ⟨g,f⟩ := (right_count x (n,m) check).mp h
  rw [f]
  exact ⟨_,g⟩

theorem count_decided (P : ℕ → Prop) : Decided premise (countTask P) ↔ ComputablePred P := by
  rw [either_side (ask 0),count_recognized,ComputablePred.computable_iff_re_compl_re']
  apply and_congr_right
  intro _
  refine Iff.trans ?_ (count_recognized (fun i => ¬P i))
  rw [recognition (ask 0),recognition (ask 0)]
  have e (n s) (h : premise s) : ¬countTask P n s ↔ countTask (fun i => ¬P i) n s :=
    (not_congr (at_input P n ⟨s,h⟩)).trans (at_input (fun i => ¬P i) n ⟨s,h⟩).symm
  exact ⟨fun ⟨p,k,g⟩ => ⟨p,k,fun n s h => (e n s h).symm.trans (g n s h)⟩,
    fun ⟨p,k,g⟩ => ⟨p,k,fun n s h => (e n s h).trans (g n s h)⟩⟩

end
end ReasonProblem.Recognition
