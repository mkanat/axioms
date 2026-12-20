import RelationalTime.Models.FiniteReadings

/-! Three individual points suffice for arbitrarily many distinct complete
systems. All three nonzero point differences stay in the same order. -/
noncomputable section
namespace RelationalTime.Halving
open ReasonSpace.Paper

-- Labels 0, 1, 2 are O, B, W respectively.
def x (k : ℕ) : W (Fin 3) := mix (atom 1) (atom 0) k

theorem positive (k) : 0 < share k := by unfold share; positivity

theorem decreasing : StrictAnti share :=
  pow_right_strictAnti₀ (by norm_num : (0:ℝ) < 2⁻¹) (by norm_num)

theorem weight (k) : x k 1 = share k := by simp [x,mix]

theorem next (k) : x (k+1) = pair (x k) (atom 0) ∧ x k ≠ atom 0 := by
  refine ⟨mix_succ ..,?_⟩
  intro e
  have h := weight k
  rw [e] at h
  exact (positive k).ne (by simpa using h)

theorem legal (k) : Ask (atom 0) (atom 2) (x k) := by
  have pos : 0 < x k 1 := by rw [weight]; exact positive k
  exact ⟨atom_valid _,atom_valid _,(atom_valid _).mixed (atom_valid _) k,
    atom_inj.ne (by decide),apart _ (by decide) pos,apart _ (by decide) pos,
    0,2,1,pos_atom _,pos_atom _,pos,by decide,by decide,by decide⟩

def drawing (n : ℕ) (i : Fin 3) : ℝ :=
  if i = 0 then 0 else if i = 1 then 1 else share (n+2)

theorem small (n : ℕ) : share (n+2) < 1/2 := by
  have h := decreasing (show 1 < n+2 by omega)
  simpa only [show share 1 = 1/2 by norm_num [share]] using h

theorem injective (n) : Function.Injective (drawing n) := by
  intro i j
  fin_cases i <;> fin_cases j <;> norm_num [drawing] <;>
    linarith [small n,positive (n+2)]

def system (n) := ofDrawing _ (injective n)

theorem point_order (n) :
    dist (drawing n 0) (drawing n 2) < dist (drawing n 2) (drawing n 1) ∧
    dist (drawing n 2) (drawing n 1) < dist (drawing n 0) (drawing n 1) := by
  have a : share (n+2) - 1 < 0 := by linarith [small n]
  norm_num [drawing,Real.dist_eq,abs_of_neg a,abs_of_pos (positive _)]
  constructor <;> linarith [small n,positive (n+2)]

theorem location (n k) : mark (drawing n) (x k) = share k := by
  induction k with
  | zero => simp [x,drawing,share]
  | succ k ih =>
    rw [(next k).1,mark_pair,ih,mark_atom]
    simp [drawing,midpoint_eq_smul_add,share,pow_succ]
    ring

theorem tie_iff (n k) :
    (system n).tie (atom 0) (atom 2) (x k) ↔ k = n+2 := by
  rw [system,(converse _ (injective n)).tie (legal k),location,mark_atom,mark_atom]
  simp [drawing,Real.dist_eq,abs_of_pos (positive _),decreasing.injective.eq_iff,eq_comm]

theorem distinguish : Function.Injective system := by
  intro n m e
  have h := (tie_iff n (n+2)).mpr rfl
  rw [e,tie_iff] at h
  omega

/-- Every fixed depth eventually misses a distinction the longer test can see. -/
theorem depth_limit (d start : ℕ) :
    ∃ i j, start ≤ i ∧ i < j ∧ snapshot d (system i).answers = snapshot d (system j).answers ∧
      (system i).tie (atom 0) (atom 2) (x (i+2)) ∧
      ¬ (system j).tie (atom 0) (atom 2) (x (i+2)) := by
  obtain ⟨i,j,h,lt,same⟩ := finite_readings_recur (fun n => snapshot d (system n).answers) start
  exact ⟨i,j,h,lt,same,(tie_iff ..).mpr rfl,by rw [tie_iff]; omega⟩

end RelationalTime.Halving
