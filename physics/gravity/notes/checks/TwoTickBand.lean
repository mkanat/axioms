import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Two successive changes of step for two isolated Entities released from rest.
Both Entities move, and both use the positions at the beginning of a tick.
All separations are signed along the original line, in a common unit. -/

set_option autoImplicit false
noncomputable section

namespace TwoTickBand

/-- If the separation after one tick is t times its initial value, and
the second inward change of step is q times the first, this is the
signed separation after two ticks divided by the initial separation. -/
def second (t q : ℝ) : ℝ := 2*t - 1 - (1-t)*q

/-- The first two steps of one Entity are a and a+b. Its companion
takes their negatives. A negative final separation means reversed order. -/
theorem recoil {r a : ℝ} (hr : 0 < r) (ha : 0 < a) (b : ℝ) :
    (r - 2*a - 2*(a+b)) / r = second ((r - 2*a) / r) (b/a) := by
  unfold second
  field_simp
  ring

/-! The inverse square has s = 0. The projection has s equal to the
square of a ruler gap. The positive common multiplier K cancels. -/

def smooth (K s r : ℝ) : ℝ := K / (r^2 + s)

theorem smooth_band {K s r t : ℝ} (hK : 0 < K) (hs : 0 ≤ s) (hr : 0 < r)
    (ht : 0 < t) (hlt : t < 1) :
    let q := smooth K s (t*r) / smooth K s r
    1 < q ∧ q ≤ 1/t^2 ∧ (q = 1/t^2 ↔ s = 0) := by
  have den : 0 < (t*r)^2 + s := by positivity
  have ts : 0 < 1 - t^2 := by nlinarith
  have ratio : smooth K s (t*r) / smooth K s r = (r^2+s) / ((t*r)^2+s) := by
    unfold smooth
    field_simp
  dsimp only
  rw [ratio, one_lt_div den, div_le_div_iff₀ den (by positivity : 0 < t^2),
    div_eq_div_iff den.ne' (by positivity : t^2 ≠ 0)]
  refine ⟨?_, ?_, ?_⟩
  · nlinarith [mul_pos ts (sq_pos_of_pos hr)]
  · nlinarith [mul_nonneg hs ts.le]
  · constructor
    · intro h
      have : s * (1-t^2) = 0 := by nlinarith only [h]
      exact (mul_eq_zero.mp this).resolve_right ts.ne'
    · intro h
      rw [h]
      ring

/-- A smooth interaction matching a first separation of at least three
quarters of the original cannot make the pair coincide on tick two. -/
theorem smooth_separation {t q : ℝ} (ht : 3/4 ≤ t) (hlt : t < 1)
    (hq : q ≤ 1/t^2) : 1/18 ≤ second t q := by
  have t2 : 9/16 ≤ t^2 := by nlinarith
  have upper : q ≤ 16/9 := hq.trans ((div_le_iff₀ (by linarith : 0 < t^2)).mpr
    (by linarith))
  unfold second
  nlinarith [mul_le_mul_of_nonneg_left upper (sub_nonneg.mpr hlt.le)]

/-! The finite Rules give each Entity a fraction 1/d of the current
separation. The first denominator is d and the second one is e. -/

def retained (d : ℕ) : ℝ := 1 - 2 / (d : ℝ)
def ratio (d e : ℕ) : ℝ := retained d * d / e

theorem first_bounds {d : ℕ} (hd : 8 ≤ d) :
    3/4 ≤ retained d ∧ retained d < 1 := by
  have h : (8 : ℝ) ≤ d := by exact_mod_cast hd
  have pos : (0 : ℝ) < d := by linarith
  have small : 2 / (d : ℝ) ≤ 1/4 := (div_le_iff₀ pos).mpr (by linarith)
  unfold retained
  exact ⟨by linarith, sub_lt_self _ (by positivity)⟩

theorem finite_readings {r : ℝ} {d e : ℕ} (hr : 0 < r) (hd : 8 ≤ d) (he : 0 < e) :
    let a := r / d
    let b := (r - 2*a) / e
    (r - 2*a) / r = retained d ∧ b / a = ratio d e := by
  have : 0 < d := by omega
  dsimp only [ratio, retained]
  constructor <;> field_simp

/-- The loss in d times the cube of the retained fraction is less than six. -/
lemma cube_bound {d : ℕ} (hd : 8 ≤ d) : (d : ℝ) - 6 < d * (retained d)^3 := by
  obtain ⟨lo, hi⟩ := first_bounds hd
  have pos : (0 : ℝ) < d := by exact_mod_cast (show 0 < d by omega)
  have eq : (d : ℝ) * retained d = d - 2 := by
    unfold retained
    field_simp
  have aux : 0 < (retained d - 1)^2 * (retained d + 2) :=
    mul_pos (sq_pos_of_ne_zero (sub_ne_zero.mpr hi.ne)) (by linarith)
  nlinarith only [eq, mul_pos pos aux]

/-- With no change of denominator the second pull is weaker. A drop of
at least seven makes it exceed even the inverse square at that shrinkage. -/
theorem finite_band {d e : ℕ} (hd : 8 ≤ d) (he : 0 < e)
    (jump : e = d ∨ e + 7 ≤ d) :
    (ratio d e = retained d ∧ ratio d e < 1) ∨ 1/(retained d)^2 < ratio d e := by
  obtain ⟨lo, hi⟩ := first_bounds hd
  rcases jump with rfl | drop
  · left
    rw [ratio, mul_div_cancel_right₀ _ (by positivity : (e : ℝ) ≠ 0)]
    exact ⟨rfl, hi⟩
  · right
    have cast : (e : ℝ) + 7 ≤ d := by exact_mod_cast drop
    have t : 0 < retained d := by linarith
    rw [ratio, div_lt_div_iff₀ (by positivity) (by positivity)]
    nlinarith only [cast, cube_bound hd]

theorem finite_separation {d e : ℕ} (hd : 8 ≤ d) (next : e = 1 ∨ 8 ≤ e) :
    second (retained d) (ratio d e) = -1 ∨ 5/16 ≤ second (retained d) (ratio d e) := by
  obtain ⟨lo, hi⟩ := first_bounds hd
  have pos : (0 : ℝ) < d := by exact_mod_cast (show 0 < d by omega)
  have form : second (retained d) (ratio d e) =
      2*retained d - 1 - 2*retained d / (e : ℝ) := by
    unfold second ratio
    rw [show 1-retained d = 2/(d:ℝ) by unfold retained; ring]
    field_simp
  rw [form]
  rcases next with rfl | large
  · left
    norm_num
  · right
    have h : (8 : ℝ) ≤ e := by exact_mod_cast large
    have upper : 2*retained d / (e : ℝ) ≤ retained d / 4 := by
      rw [div_le_iff₀ (by linarith : (0 : ℝ) < e)]
      nlinarith
    linarith

/-! The denominator conditions follow from the actual gap counts.
In this section r is the separation measured in ruler gaps. -/

structure Trial (d e : ℕ) : Prop where
  first : 8 ≤ d
  next : e = 1 ∨ 8 ≤ e
  jump : e = d ∨ e + 7 ≤ d

theorem count_jumps {m n : ℕ} (hm : 0 < m) (hmn : m ≤ n) :
    (m^3 = n^3 ∨ m^3 + 7 ≤ n^3) ∧
    (m^3+m = n^3+n ∨ m^3+m + 7 ≤ n^3+n) := by
  rcases hmn.eq_or_lt with rfl | lt
  · exact ⟨.inl rfl, .inl rfl⟩
  have cube : m^3 + 7 ≤ n^3 := calc
    m^3 + 7 ≤ (m+1)^3 := by nlinarith [Nat.mul_le_mul hm hm]
    _ ≤ n^3 := Nat.pow_le_pow_left lt 3
  exact ⟨.inr cube, .inr (by omega)⟩

lemma fewer {r : ℝ} {d : ℕ} (hr : 0 < r) (hd : 8 ≤ d) :
    0 < ⌈retained d * r⌉₊ ∧ ⌈retained d * r⌉₊ ≤ ⌈r⌉₊ := by
  obtain ⟨lo, hi⟩ := first_bounds hd
  exact ⟨Nat.ceil_pos.mpr (mul_pos (by linarith) hr),
    Nat.ceil_mono (mul_le_of_le_one_left hr.le hi.le)⟩

def counting (r : ℝ) : ℕ := ⌈r⌉₊^3
def shares (r : ℝ) : ℕ := (max 2 ⌈r⌉₊)^3 + max 2 ⌈r⌉₊

/-- The count of one on the first tick is excluded. It gives an exchange. -/
theorem counting_trial {r : ℝ} (hr : 1 < r) :
    Trial (counting r) (counting (retained (counting r) * r)) := by
  have hn : 2 ≤ ⌈r⌉₊ := Nat.lt_ceil.mpr (by simpa)
  have hd : 8 ≤ counting r := Nat.pow_le_pow_left hn 3
  obtain ⟨hm, le⟩ := fewer (by linarith : 0 < r) hd
  refine ⟨hd, ?_, (count_jumps hm le).1⟩
  by_cases h : ⌈retained (counting r) * r⌉₊ = 1
  · left
    rw [counting, h, one_pow]
  · exact .inr (Nat.pow_le_pow_left
      (show 2 ≤ ⌈retained (counting r) * r⌉₊ by omega) 3)

theorem shares_trial {r : ℝ} (hr : 0 < r) :
    Trial (shares r) (shares (retained (shares r) * r)) := by
  have bound (x : ℝ) : 8 ≤ shares x :=
    (Nat.pow_le_pow_left (le_max_left 2 ⌈x⌉₊) 3).trans (Nat.le_add_right _ _)
  have le := (fewer hr (bound r)).2
  exact ⟨bound r, .inr (bound _),
    (count_jumps (by omega) (max_le_max (le_refl 2) le)).2⟩

/-- No smooth law giving the same first shrinkage can give the same second
change of step. Neither proposed pair of destinations requires sharing. -/
theorem two_ticks {d e : ℕ} (trial : Trial d e) {K s r : ℝ}
    (hK : 0 < K) (hs : 0 ≤ s) (hr : 0 < r) :
    let a := r / d
    let b := (r - 2*a) / e
    let t := (r - 2*a) / r
    let q := smooth K s (t*r) / smooth K s r
    3/4 ≤ t ∧ t < 1 ∧ b/a ≠ q ∧ second t (b/a) ≠ 0 ∧ 1/18 ≤ second t q := by
  have he : 0 < e := by rcases trial.next with h | h <;> omega
  obtain ⟨ht, hb⟩ := finite_readings hr trial.first he
  dsimp only
  rw [ht, hb]
  obtain ⟨lo, hi⟩ := first_bounds trial.first
  obtain ⟨gt, le, _⟩ := smooth_band hK hs hr (by linarith : 0 < retained d) hi
  refine ⟨lo, hi, ?_, ?_, smooth_separation lo hi le⟩
  · rcases finite_band trial.first he trial.jump with h | h
    · exact (h.2.trans gt).ne
    · exact (le.trans_lt h).ne'
  · rcases finite_separation trial.first trial.next with h | h <;> linarith

/-! Shares applied after moving both endpoints by their old steps. -/

/-- With two or more parts a change of count drops the denominator
by at least twenty. It can drop only one count in a single first step. -/
theorem share_counts {r : ℝ} (hr : 0 < r) :
    let n := max 2 ⌈r⌉₊
    let m := max 2 ⌈retained (shares r) * r⌉₊
    m = n ∨ (m+1 = n ∧ m^3 + m + 20 ≤ n^3 + n) := by
  let n := max 2 ⌈r⌉₊
  let m := max 2 ⌈retained (shares r) * r⌉₊
  have n2 : 2 ≤ n := le_max_left _ _
  have m2 : 2 ≤ m := le_max_left _ _
  have npos : 0 < n := by omega
  have hd : 8 ≤ shares r := (shares_trial hr).first
  have le : m ≤ n := max_le_max (le_refl 2) (fewer hr hd).2
  have nr : r ≤ n := (Nat.le_ceil r).trans (by exact_mod_cast le_max_right 2 ⌈r⌉₊)
  have big : 2*r < (shares r : ℝ) := by
    have h : 4 ≤ (n : ℝ)^2 := by exact_mod_cast Nat.pow_le_pow_left n2 2
    change _ < ((n^3+n : ℕ) : ℝ)
    push_cast
    nlinarith [mul_le_mul_of_nonneg_right h (by positivity : (0:ℝ) ≤ n)]
  have small : 2*r / (shares r : ℝ) < 1 := (div_lt_one (by positivity)).mpr big
  have nm : n ≤ m+1 := by
    apply max_le (by omega)
    apply Nat.ceil_le.mpr
    have rm : retained (shares r) * r ≤ m := (Nat.le_ceil _).trans
      (by exact_mod_cast le_max_right 2 ⌈retained (shares r) * r⌉₊)
    rw [retained, sub_mul, one_mul, div_mul_eq_mul_div] at rm
    push_cast
    linarith
  by_cases h : m = n
  · exact .inl h
  · have one : m+1 = n := by omega
    right
    change m+1 = n ∧ m^3 + m + 20 ≤ n^3+n
    rw [← one]
    exact ⟨rfl, by nlinarith [Nat.mul_le_mul m2 m2]⟩

def motionFirst (d e : ℕ) : ℝ := ((d:ℝ)-4) / e

theorem order_band {d e : ℕ} (hd : 8 ≤ d) (he : 10 ≤ e)
    (jump : e = d ∨ e + 20 ≤ d) :
    ((motionFirst d e = 2*retained d - 1 ∧ motionFirst d e < retained d) ∨
      1/(retained d)^2 < motionFirst d e) ∧
    motionFirst d e < ratio d e ∧ 0 < second (retained d) (motionFirst d e) := by
  have e0 : (0:ℝ) < e := by exact_mod_cast (by omega : 0 < e)
  have d0 : (0:ℝ) < d := by exact_mod_cast (by omega : 0 < d)
  obtain ⟨lo, hi⟩ := first_bounds hd
  have t0 : 0 < retained d := by linarith
  have id : retained d * d = (d : ℝ) - 2 := by unfold retained; field_simp
  have lt : motionFirst d e < ratio d e := by
    rw [motionFirst, ratio, id, div_lt_div_iff_of_pos_right e0]
    linarith
  have pos : 0 < second (retained d) (motionFirst d e) := by
    have eq : second (retained d) (motionFirst d e) =
        (2 * retained d - 1) * retained e := by
      unfold second retained motionFirst
      field_simp
      ring
    rw [eq]
    exact mul_pos (by linarith) (by linarith [(first_bounds (d := e) (by omega)).1])
  refine ⟨?_, lt, pos⟩
  rcases jump with rfl | drop
  · left
    have eq : motionFirst e e = 2*retained e - 1 := by
      unfold motionFirst retained
      field_simp
      ring
    exact ⟨eq, by linarith⟩
  · right
    have gap : (e:ℝ)+20 ≤ d := by exact_mod_cast drop
    have near : (d:ℝ) - 8 < ((d:ℝ)-4) * retained d ^ 2 := by
      have d8 : (8:ℝ) ≤ d := by exact_mod_cast hd
      unfold retained
      field_simp
      nlinarith
    rw [motionFirst, div_lt_div_iff₀ (by positivity) e0]
    linarith

end TwoTickBand
