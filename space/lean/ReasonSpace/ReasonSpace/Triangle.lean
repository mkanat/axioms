import ReasonSpace.Lines

/-! The equality case of the triangle inequality, in the language of paper §37. -/
noncomputable section
namespace ReasonSpace.Paper
variable {I V : Type*} [Fintype I] [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  {s : Laws I} {p : I → V} {a b c : I}

theorem RepresentsAll.triangle (h : RepresentsAll p s) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    dist (p a) (p c) < dist (p a) (p b) + dist (p b) (p c) ↔ ¬ s.between a b c := by
  rw [h.between ab ac bc,lt_iff_le_and_ne,and_iff_right (dist_triangle ..)]
  apply not_congr
  refine ⟨fun g => ?_,fun e => (segment_add e).symm⟩
  simp only [dist_eq_norm] at g
  have e : ‖p a-p b + (p b-p c)‖ = ‖p a-p b‖ + ‖p b-p c‖ := by rwa [sub_add_sub_cancel]
  have k := norm_add_eq_iff_real.mp e
  let x := ‖p a-p b‖
  let y := ‖p b-p c‖
  have pos : 0 < x + y := add_pos (norm_pos_iff.mpr (sub_ne_zero.mpr (h.1.ne ab)))
    (norm_pos_iff.mpr (sub_ne_zero.mpr (h.1.ne bc)))
  refine ⟨y/(x+y),x/(x+y),div_nonneg (norm_nonneg _) pos.le,div_nonneg (norm_nonneg _) pos.le,
    by rw [← add_div,add_comm y,div_self pos.ne'],?_⟩
  apply smul_right_injective V pos.ne'
  dsimp only
  rw [smul_add,smul_smul,smul_smul,mul_div_cancel₀ _ pos.ne',mul_div_cancel₀ _ pos.ne']
  change y • (p a-p b) = x • (p b-p c) at k
  rw [smul_sub,smul_sub] at k
  rw [add_smul]
  exact sub_eq_sub_iff_add_eq_add.mp k

/-- With fewer than three labels even nested collections supply no questions. -/
def blank (I : Type*) [Fintype I] (n : Fintype.card I < 3) : Laws I where
  r := fun _ _ _ => False
  domain := fun h => h.elim
  total := fun h => (n.not_ge h.three).elim
  trans := fun h => h.elim
  agreement := fun _ h => h.elim
  separation := fun h => (n.not_ge h).elim
  balance := fun h => (n.not_ge h.three).elim
  closer := fun h => (n.not_ge h.three).elim
  stable := fun h => (n.not_ge h.three).elim

theorem from_empty (n : ℕ) : Continues n (blank Empty (by simp)) :=
  Laws.continues _ _

end ReasonSpace.Paper
