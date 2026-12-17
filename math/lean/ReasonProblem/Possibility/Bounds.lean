import ReasonProblem.Possibility.Strategies

/-! The two searches that detect the two possible failures of a
uniform query bound. Only the first is specified by a fixed finite
question alone. -/
namespace ReasonProblem.Possibility
open ReasonSpace.Paper Completions Evidence
variable {J : Type} [Fintype J] {C : Laws J → Prop}
noncomputable section
open Classical

namespace Scan

/-- First check the premise. Then try the successively deeper
Collections. Repeating the original question at an illegal trial
keeps the question count in step with the index. -/
def seek (q : Question J) : ℕ → Test J
  | 0 => (q,Prod.snd)
  | k+1 => if h : Ask q.p q.x (mix q.p q.y (k+1)) then
      (⟨_,_,_,h⟩,fun z => ¬z.2) else (q,fun _ => False)

theorem trial_ok (q : Question J) (t : Laws J) (k : ℕ) :
    pass (seek q) t (k+1) ↔ Ask q.p q.x (mix q.p q.y (k+1)) ∧
      ¬t.r q.p (mix q.p q.y (k+1)) q.x := by
  unfold pass
  rw [seek]
  split
  · rename_i a
    rw [and_iff_right a]
    rfl
  rename_i a
  exact iff_of_false id fun h => a h.1

theorem success (q : Question J) (t : Laws J) : ∃ i, pass (seek q) t i := by
  by_cases e : t.r q.p q.y q.x
  · exact ⟨0,e⟩
  obtain ⟨k,p,g,h⟩ := t.stable q.ok e
  cases k with
  | zero => omega
  | succ k => exact ⟨k+1,(trial_ok q t k).mpr ⟨g,h⟩⟩

theorem explains {q : Question J} {t : Laws J} {n : ℕ}
    (h : ∃ i < n, pass (seek q) t i) : By t.r q n := by
  intro no
  obtain ⟨i,lt,g⟩ := h
  cases i with
  | zero => exact (no g).elim
  | succ i => exact ⟨i+1,by omega,lt.le,(trial_ok q t i).mp g⟩

end Scan

theorem BoundedRuns.uniform (h : BoundedRuns C) : Uniform C := by
  intro q
  obtain ⟨N,g⟩ := Scan.bound (Scan.seek q) h fun t _ => Scan.success q t
  exact ⟨N,fun _ m => Scan.explains (g _ m)⟩

/-- This comparison strategy can have a whole external target as its
specification. It witnesses a semantic lower bound among all strategies. -/
theorem BoundedRuns.closed (h : BoundedRuns C) :
    Observable answer (fun s => ¬C s) := by
  intro t no
  by_cases yes : ∃ s, C s
  · have diff (s : Laws J) (ok : C s) : ∃ q, answer s q ≠ answer t q :=
      not_forall.mp (fun e => no (separate e ▸ ok))
    obtain ⟨u,m⟩ := yes
    obtain ⟨q,_⟩ := diff u m
    let _ : Nonempty (Question J) := ⟨q⟩
    obtain ⟨f,onto⟩ := exists_surjective_nat (Question J)
    let g (i : ℕ) : Scan.Test J := (f i,fun a => a ≠ answer t (f i))
    have hits (s : Laws J) (ok : C s) : ∃ i, Scan.pass g s i := by
      obtain ⟨p,d⟩ := diff s ok
      obtain ⟨i,rfl⟩ := onto p
      exact ⟨i,d⟩
    obtain ⟨N,w⟩ := Scan.bound g h hits
    refine ⟨(List.range N).map f,fun s a ok => ?_⟩
    obtain ⟨i,lt,d⟩ := w s ok
    exact d (a _ (List.mem_map.mpr ⟨i,List.mem_range.mpr lt,rfl⟩)).symm
  exact ⟨[],fun s _ ok => yes ⟨s,ok⟩⟩

theorem runs_iff : BoundedRuns C ↔ Observable answer (fun s => ¬C s) ∧ Uniform C :=
  ⟨fun h => ⟨h.closed,h.uniform⟩,fun h => FiniteCover.runs (finite_cover h.1 h.2)⟩

theorem runs_on_closed (h : Observable answer (fun s => ¬C s)) :
    BoundedRuns C ↔ Uniform C := by rw [runs_iff,and_iff_right h]

end
end ReasonProblem.Possibility
