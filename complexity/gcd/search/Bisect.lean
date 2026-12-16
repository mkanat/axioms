import GCDOptimum

/-! Arithmetic of bisection after doubling. Coordinates are proof units.
A nonzero residual gives two new adjacent arms. Zero denotes an exact
multiple, so a segment of length s is recovered and reported. -/
namespace GCDBisect

def down (s : ℕ) : ℕ → ℕ → ℕ
  | 0, x => x
  | j+1, x =>
    let h := 2^j*s
    if x=h then 0 else down s j (if x<h then x else x-h)

theorem shift {s x h : ℕ} (d : s ∣ h) (lt : h ≤ x) :
    Nat.gcd s (x-h) = Nat.gcd s x := by
  apply Nat.dvd_antisymm
  · apply Nat.dvd_gcd (Nat.gcd_dvd_left _ _)
    have a := (Nat.gcd_dvd_left s (x-h)).trans d
    exact (Nat.dvd_sub_iff_left lt a).mp (Nat.gcd_dvd_right _ _)
  · exact Nat.dvd_gcd (Nat.gcd_dvd_left _ _)
      (Nat.dvd_sub (Nat.gcd_dvd_right _ _) ((Nat.gcd_dvd_left _ _).trans d))

theorem down_ok (s j x : ℕ) (pos : 0 < s) (hx : 0 < x) (bound : x < 2^j*s) :
    down s j x < s ∧ Nat.gcd s (down s j x) = Nat.gcd s x := by
  induction j generalizing x with
  | zero => simpa [down] using bound
  | succ j ih =>
    rw [pow_succ,mul_right_comm] at bound
    rw [down]
    split
    next e =>
      subst x
      simp [pos,Nat.gcd_eq_left (dvd_mul_left s (2^j))]
    next ne =>
      split
      next h => exact ih x hx h
      next h =>
        obtain ⟨v,g⟩ := ih (x-2^j*s) (by omega) (by omega)
        exact ⟨v,g.trans (shift (dvd_mul_left _ _) (by omega))⟩

theorem recover (s j : ℕ) : (2^j*s)/2^j = s := by
  exact Nat.mul_div_cancel_left _ (by positivity)

theorem scale {s b : ℕ} (pos : 0 < s) (far : 2*s < b) :
    ∃ i : ℕ, 1 ≤ i ∧ 2^i*s < b ∧ b ≤ 2*(2^i*s) := by
  have ex : ∃ n : ℕ, b ≤ 2^n*s := by
    exact ⟨b, (Nat.lt_two_pow_self (n:=b)).le.trans (Nat.le_mul_of_pos_right _ pos)⟩
  let n := Nat.find ex
  have e : b ≤ 2^n*s := Nat.find_spec ex
  have hn : 2 ≤ n := by
    by_contra! g
    interval_cases n <;> norm_num at e <;> omega
  have below : 2^(n-1)*s < b := lt_of_not_ge (Nat.find_min ex (show n-1<n by omega))
  refine ⟨n-1,by omega,below,?_⟩
  rw [← mul_assoc,← pow_succ',show n-1+1=n by omega]
  exact e

theorem residual {s b i : ℕ} (pos : 0 < s) (low : 2^i*s < b)
    (high : b ≤ 2*(2^i*s)) :
    let d := down s i (2*(2^i*s)-b)
    d < s ∧ Nat.gcd s d = Nat.gcd s b := by
  dsimp only
  by_cases eq : b = 2*(2^i*s)
  · have zero (k : ℕ) : down s k 0 = 0 := by
      induction k with
      | zero => rfl
      | succ k ih => simp [down,ih]
    rw [eq,Nat.sub_self,zero,Nat.gcd_zero_right]
    exact ⟨pos,(Nat.gcd_eq_left (dvd_mul_of_dvd_right (dvd_mul_left _ _) _)).symm⟩
  obtain ⟨h,g⟩ := down_ok s i (2*(2^i*s)-b) pos (by omega) (by omega)
  exact ⟨h,g.trans (ReasonGCD.reflection (dvd_mul_left _ _) (by omega))⟩

theorem split_gcd {s d : ℕ} (h : d < s) : Nat.gcd d (s-d) = Nat.gcd s d := by
  rw [shift (dvd_refl d) h.le, Nat.gcd_comm]

/-- Charge one initial read separately. For near steps charge the next
orientation. For long steps charge an entire phase up to and including
the orientation at its new adjacent pair. Terminal cases can cost less.
The 4-helper variant can require one extra midpoint at the top. -/
def weight (δ i : ℕ) := 6*i+4+2*δ

theorem phase_price {δ i : ℕ} (small : δ ≤ 1) (ip : 1 ≤ i) :
    2^(weight δ i) ≤ (2^i+1)^(7+δ) := by
  by_cases h : i < 4
  · interval_cases i <;> interval_cases δ <;> decide
  calc
    _ ≤ (2^i)^(7+δ) := by
      rw [← pow_mul]
      apply Nat.pow_le_pow_right (by decide)
      unfold weight
      nlinarith
    _ ≤ _ := Nat.pow_le_pow_left (by omega) _

theorem near_price {s b δ : ℕ} (small : δ ≤ 1) (near : b ≤ 2*s) :
    2^3*b^(7+δ) ≤ (s+b)^(7+δ) := by
  apply Nat.le_of_mul_le_mul_left _ (show 0 < 2^(7+δ) by positivity)
  rw [← mul_assoc, ← mul_pow]
  calc
    _ ≤ 3^(7+δ)*b^(7+δ) := by
      apply Nat.mul_le_mul_right
      interval_cases δ <;> decide
    _ ≤ _ := by rw [← mul_pow];exact Nat.pow_le_pow_left (by omega) _

inductive Run (δ : ℕ) : ℕ → ℕ → ℕ → ℕ → Prop where
  | equal (s : ℕ) : Run δ s s s 0
  | near {s b g w : ℕ} : s < b → b ≤ 2*s → Run δ (b-s) s g w →
      Run δ s b g (3+w)
  | hit {s b i : ℕ} : 1 ≤ i → 2^i*s < b → b ≤ 2*(2^i*s) →
      down s i (2*(2^i*s)-b) = 0 → Run δ s b s (weight δ i)
  | next {s b i d g w : ℕ} : 1 ≤ i → 2^i*s < b → b ≤ 2*(2^i*s) →
      down s i (2*(2^i*s)-b) = d → 0 < d → d < s →
      Run δ (min d (s-d)) (max d (s-d)) g w → Run δ s b g (weight δ i+w)

theorem long_price {δ i s b : ℕ} (small : δ ≤ 1) (hi : 1 ≤ i) (low : 2^i*s < b) :
    2^(weight δ i)*s^(7+δ) ≤ (s+b)^(7+δ) := by
  apply (Nat.mul_le_mul_right _ (phase_price small hi)).trans
  rw [← mul_pow]
  exact Nat.pow_le_pow_left (by nlinarith) _

theorem run (δ s b : ℕ) (small : δ ≤ 1) (pos : 0 < s) (order : s ≤ b) :
    ∃ w, Run δ s b (Nat.gcd s b) w ∧ 2^w*(Nat.gcd s b)^(7+δ) ≤ (s+b)^(7+δ) := by
  by_cases eq : s=b
  · subst b
    rw [Nat.gcd_self]
    exact ⟨0,.equal _,by simp only [pow_zero,one_mul];exact Nat.pow_le_pow_left (by omega) _⟩
  by_cases near : b ≤ 2*s
  · obtain ⟨w,path,price⟩ := run δ (b-s) s small (by omega) (by omega)
    rw [Nat.sub_add_cancel order] at price
    have gcd : Nat.gcd (b-s) s = Nat.gcd s b := by
      rw [Nat.gcd_comm,shift (dvd_refl _) order]
    rw [gcd] at path price
    refine ⟨_,.near (by omega) near path,?_⟩
    rw [pow_add,mul_assoc]
    exact (Nat.mul_le_mul_left _ price).trans (near_price small near)
  obtain ⟨i,hi,low,high⟩ := scale pos (by omega : 2*s < b)
  let d := down s i (2*(2^i*s)-b)
  obtain ⟨ds,g⟩ := residual pos low high
  change d < s at ds
  change Nat.gcd s d = _ at g
  have price := long_price small hi low
  by_cases e : d=0
  · rw [e,Nat.gcd_zero_right] at g
    rw [← g]
    exact ⟨_,.hit hi low high e,price⟩
  obtain ⟨w,path,total⟩ := run δ (min d (s-d)) (max d (s-d)) small (by omega) (by omega)
  have gcd : Nat.gcd (min d (s-d)) (max d (s-d)) = Nat.gcd s b := by
    rw [← g,← split_gcd ds]
    cases le_total d (s-d) with
    | inl h => rw [min_eq_left h,max_eq_right h]
    | inr h => rw [min_eq_right h,max_eq_left h,Nat.gcd_comm]
  rw [gcd] at path total
  rw [min_add_max, Nat.add_sub_of_le ds.le] at total
  refine ⟨_,.next hi low high rfl (by omega) ds path,?_⟩
  rw [pow_add,mul_assoc]
  exact (Nat.mul_le_mul_left _ total).trans price
termination_by s+b
decreasing_by all_goals omega

/-- How the actual read and placement counts fit the phase budgets. -/
theorem counts {i j δ : ℕ} (dip : 1 ≤ i) (dj : j < i) :
    let full := (2*i+2) + 2*(2*i+1+δ)
    let climb := (i+1) + 2*(1+i+(i-1))
    let top := (i+2) + 2*(1+i+(i-1))
    let hit := (i+2+(i-1-j)+1) + 2*(1+i+1+δ+(i-1-j)+(j-1))
    full = weight δ i ∧ climb ≤ full ∧ top ≤ full ∧ hit ≤ full := by
  unfold weight
  dsimp
  omega

end GCDBisect
