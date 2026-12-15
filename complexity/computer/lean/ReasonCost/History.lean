import ReasonComputation.Line

/-! Exact accounting for the two allowed placements. Lists describe the
stock in the proof. No instruction can look a point up by its coordinate. -/
noncomputable section
namespace ReasonCost
open ReasonSpace ReasonSpace.Paper ReasonSpace.Paper.Display ReasonComputation

abbrev Stock := List ℝ
def Shows (d : Board) (s : Stock) := ∀ x, d.Has x ↔ x ∈ s

inductive Plan (s : Stock) : ℕ → Stock → Prop where
  | start : Plan s 0 s
  | step {t n a b z} : Plan s n t → a ∈ t → b ∈ t →
      (z = (a+b)/2 ∨ z = 2*b-a) → z ∉ t → Plan s (n+1) (z :: t)

variable {s t u : Stock} {m n : ℕ}

theorem Plan.keep (p : Plan s m t) {x} (h : x ∈ s) : x ∈ t := by
  induction p with
  | start => exact h
  | step _ _ _ _ _ ih => exact List.mem_cons_of_mem _ ih

theorem Plan.chain (p : Plan s m t) (q : Plan t n u) : Plan s (m+n) u := by
  induction q with
  | start => exact p
  | step _ a b eq free ih => exact ih.step a b eq free

theorem Plan.realize {d : Board} (p : Plan s n t) (v : Shows d s) :
    ∃ e : Board, History d e ∧ Shows e t ∧
      Fintype.card e.labels = Fintype.card d.labels + n := by
  induction p with
  | start => exact ⟨d,.start,v,rfl⟩
  | @step t k a b z _ ha hb eq free ih =>
    obtain ⟨e,path,seen,size⟩ := ih
    obtain ⟨i,rfl⟩ := (seen a).mpr ha
    obtain ⟨j,rfl⟩ := (seen b).mpr hb
    have vacant : ¬ e.Has z := mt (seen z).mp free
    have ne : i ≠ j := by
      rintro rfl
      apply vacant
      exact ⟨i,by rcases eq with h|h <;> linarith⟩
    obtain ⟨next,k,h⟩ := e.verifies.create vacant
    refine ⟨_,path.step k h i j ?_,?_,?_⟩
    · rw [h.midpoint_test (by simp) (by simp [ne]) (by simp),
        h.midpoint_test (by simp [ne]) (by simp) (by simp),extend_iff]
      simp only [System.insert,midpoint_eq_smul_add,invOf_eq_inv,smul_eq_mul]
      rcases eq with r|r
      · left; linarith
      · right; linarith
    · intro x
      rw [List.mem_cons,← seen]
      constructor
      · rintro ⟨_|i,rfl⟩
        · exact .inl rfl
        · exact .inr ⟨i,rfl⟩
      · rintro (rfl|⟨i,rfl⟩)
        · exact ⟨none,rfl⟩
        · exact ⟨some i,rfl⟩
    · change Fintype.card (Option e.labels) = _
      rw [Fintype.card_option,size,Nat.add_assoc]

theorem seed_shows : Shows seed [0,1] := by
  intro x
  constructor
  · rintro ⟨_|_,rfl⟩ <;> simp [seed,ReasonComputation.ends]
  · simp only [List.mem_cons,List.not_mem_nil,or_false]
    rintro (rfl|rfl)
    · exact ⟨false,rfl⟩
    · exact ⟨true,rfl⟩

end ReasonCost
