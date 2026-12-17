import ReasonProblem.Continuum.Grid
import ReasonProblem.Continuum.Sequence

/-! The sequences from actual finite scans recover every cut. There
is no assumption of a real limit and no chosen sequence of systems. -/
namespace ReasonProblem.Continuum
open Current Continuum.Order Scan Possibility
noncomputable section

def lower (x : Number) (n : ℕ) (r : ℚ) := below x r ∧ ¬below x (r + width n)

theorem on_line (s : Line) (n : Count) :
    let read := look s.val
    ∃ k, Ends read n k ∧ (∀ i < k, ¬Ends read n i) ∧
      lower (number s) (standard n) (val (left (start read n) n (standard.symm k))) :=
  found (x := number s) (read := look s.val) (fun _ => Iff.rfl) n

theorem approximable (x : Number) (n : ℕ) : ∃ r, lower x n r := by
  classical
  let read := fun i => decide (post x.yes i)
  have h : Accurate x read := by
    intro q
    simp only [read,decide_eq_true_eq,at_address]
  obtain ⟨_,_,_,a,b⟩ := found h (standard.symm n)
  rw [Equiv.apply_symm_apply] at b
  exact ⟨_,a,b⟩

def approx (x : Number) (n : ℕ) := (approximable x n).choose

theorem bounds (x : Number) (n : ℕ) : lower x n (approx x n) := (approximable x n).choose_spec

theorem draws_together {x : Number} (u : ℕ → ℚ) (h : ∀ i, lower x i (u i)) :
    IsCauSeq abs u := by
  intro e he
  obtain ⟨i,hi⟩ := exists_nat_one_div_lt he
  change width i < e at hi
  refine ⟨i,fun j hj => abs_lt.mpr ?_⟩
  have a := comparison (h i).1 (h j).2
  have b := comparison (h j).1 (h i).2
  constructor <;> linarith [narrower hj]

theorem recapture {x : Number} {u : Seq} (h : ∀ i, lower x i (u i)) : ofSeq u = x := by
  apply same
  intro p
  constructor
  · rintro ⟨e,he,i,a⟩
    have r : e ≤ u i - val p := a i le_rfl
    exact (spellings x p).mp (down (by linarith) (h i).1)
  intro a
  obtain ⟨q,t,b⟩ := further ((spellings x p).mpr a)
  obtain ⟨i,hi⟩ := exists_nat_one_div_lt (show 0 < (q-val p)/2 by linarith)
  change width i < _ at hi
  refine ⟨(q-val p)/2,by linarith,i,fun j hj => ?_⟩
  change (q-val p)/2 ≤ u j - val p
  linarith [comparison b (h j).2,narrower hj]

def sample (x : Number) : Seq := ⟨approx x,draws_together _ (bounds x)⟩

theorem sample_spec (x : Number) : ofSeq (sample x) = x := recapture (bounds x)

theorem all_values : Function.Surjective ofSeq := fun x => ⟨_,sample_spec x⟩

end
end ReasonProblem.Continuum
