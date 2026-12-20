import AtThePresent
import ReadingIntervals
import SharedSteps
import Mathlib.Tactic.Module

/-! A proposed gravitational Rule in units of one gap on the clock ruler.
The first two requirements below are physical hypotheses. The other
statements describe their consequences under the stated conditions. -/
set_option autoImplicit false
noncomputable section
namespace CountingGaps
open ReadingIntervals Finset

def pull (r : ℝ) := r / (⌈r⌉₊ : ℝ)^3

/-- A pair released within one gap makes an inward move preserving
the separation. The second clause matches the first spanning interval
to one tick with the separation divided into as many equal parts. -/
structure Rules (f : ℝ → ℝ) : Prop where
  nearby : ∀ r, 0 < r → r ≤ 1 → 0 < f r ∧ (r - 2 * f r)^2 = r^2
  compare : ∀ r, 0 < r → (⌈r⌉₊ : ℝ)^2 * f r = f (r / ⌈r⌉₊)

variable {r : ℝ}

lemma one_part (hr : 0 < r) : 0 < r / ⌈r⌉₊ ∧ r / ⌈r⌉₊ ≤ 1 := by
  have n := Nat.ceil_pos.mpr hr
  exact ⟨by positivity, (div_le_one (by positivity)).mpr (Nat.le_ceil r)⟩

theorem short (hr : 0 < r) (le : r ≤ 1) : pull r = r := by
  have one : ⌈r⌉₊ = 1 := by
    have := Nat.ceil_pos.mpr hr
    have : ⌈r⌉₊ ≤ 1 := Nat.ceil_le.mpr (by simpa)
    omega
  simp [pull, one]

theorem exists_rule : Rules pull where
  nearby r hr le := by rw [short hr le]; exact ⟨hr, by ring⟩
  compare r hr := by
    have n := Nat.ceil_pos.mpr hr
    rw [short (one_part hr).1 (one_part hr).2, pull]
    field_simp

theorem forced {f : ℝ → ℝ} (h : Rules f) (hr : 0 < r) : f r = pull r := by
  have small (x : ℝ) (hx : 0 < x) (le : x ≤ 1) : f x = x := by
    obtain ⟨pos, e⟩ := h.nearby x hx le
    apply mul_left_cancel₀ (ne_of_gt pos)
    nlinarith
  have n := Nat.ceil_pos.mpr hr
  apply mul_left_cancel₀ (by positivity : (⌈r⌉₊ : ℝ)^2 ≠ 0)
  obtain ⟨pos, le⟩ := one_part hr
  rw [h.compare r hr, exists_rule.compare r hr, small _ pos le, short pos le]

theorem longer_reading {x : ℕ → ℝ} (hr : 0 < r)
    (fixed : ∀ k, change x k 1 = pull r) (i : ℕ) :
    change x i ⌈r⌉₊ = r / ⌈r⌉₊ := by
  obtain ⟨pos, le⟩ := one_part hr
  rw [blocks fixed, exists_rule.compare _ hr, short pos le]

theorem whole (n : ℕ) (hn : 0 < n) : pull n = 1 / (n:ℝ)^2 := by
  rw [pull, Nat.ceil_natCast]
  field_simp

theorem bounds (hr : 0 < r) :
    (r/(r+1))^3 < pull r * r^2 ∧ pull r * r^2 ≤ 1 := by
  have n := Nat.ceil_pos.mpr hr
  rw [show pull r * r^2 = (r/⌈r⌉₊)^3 by unfold pull; ring]
  exact ⟨pow_lt_pow_left₀ (div_lt_div_of_pos_left hr (by positivity) (Nat.ceil_lt_add_one hr.le))
    (by positivity) (by decide), pow_le_one₀ (one_part hr).1.le (one_part hr).2⟩

/-! Place the same source at R, 2R and 4R. The common gain cancels. -/

theorem twice (hr : 0 < r) :
    ⌈2*r⌉₊ = 2*⌈r⌉₊ ∨ ⌈2*r⌉₊ + 1 = 2*⌈r⌉₊ := by
  have low : 2*⌈r⌉₊ < ⌈2*r⌉₊ + 2 := by
    have : (2:ℝ)*⌈r⌉₊ < (⌈2*r⌉₊:ℝ) + 2 := by
      linarith [Nat.le_ceil (2*r), Nat.ceil_lt_add_one hr.le]
    exact_mod_cast this
  have high : ⌈2*r⌉₊ ≤ 2*⌈r⌉₊ := by
    apply Nat.ceil_le.mpr
    push_cast
    linarith [Nat.le_ceil r]
  omega

def ratio (r : ℝ) := pull (2*r) / pull r

theorem double_ratio (hr : 0 < r) :
    ratio r = 2 * ((⌈r⌉₊:ℝ) / ⌈2*r⌉₊)^3 := by
  have := Nat.ceil_pos.mpr hr
  have := Nat.ceil_pos.mpr (by positivity : 0 < 2*r)
  unfold ratio pull
  field_simp

theorem quarter {r : ℝ} (hr : 0 < r) (even : ⌈2*r⌉₊ = 2*⌈r⌉₊) :
    ratio r = 1/4 := by
  have := Nat.ceil_pos.mpr hr
  rw [double_ratio hr, even]
  push_cast
  field_simp
  ring

/-- An observed ratio different from a quarter determines both counts. -/
theorem recover {s : ℝ} (hr : 0 < r) (hs : 0 < s) (same : ratio r = ratio s)
    (ne : ratio r ≠ 1/4) : ⌈r⌉₊ = ⌈s⌉₊ ∧ ⌈2*r⌉₊ = ⌈2*s⌉₊ := by
  have k := (twice hr).resolve_left fun e => ne (quarter hr e)
  have l := (twice hs).resolve_left fun e => ne (same.trans (quarter hs e))
  rw [double_ratio hr, double_ratio hs, mul_right_inj' (by norm_num : (2:ℝ) ≠ 0)] at same
  have kr := Nat.ceil_pos.mpr (show 0 < 2*r by positivity)
  have ls := Nat.ceil_pos.mpr (show 0 < 2*s by positivity)
  rw [pow_left_inj₀ (by positivity) (by positivity) (by decide),
    div_eq_div_iff (by positivity) (by positivity)] at same
  have eq : ⌈r⌉₊ * ⌈2*s⌉₊ = ⌈s⌉₊ * ⌈2*r⌉₊ := by exact_mod_cast same
  have c : ⌈r⌉₊ = ⌈s⌉₊ := by
    have f := congrArg (⌈r⌉₊ * ·) l
    have g := congrArg (⌈s⌉₊ * ·) k
    nlinarith
  omega

theorem example_test (hr : 0 < r) (measure : ratio r = 16/27) :
    ⌈r⌉₊ = 2 ∧ ⌈2*r⌉₊ = 3 ∧ (ratio (2*r) = 1/4 ∨ ratio (2*r) = 54/125) := by
  have h : 0 < (5:ℝ)/4 := by norm_num
  have a : ⌈(5:ℝ)/4⌉₊ = 2 := (Nat.ceil_eq_iff (by decide)).mpr (by norm_num)
  have b : ⌈2*((5:ℝ)/4)⌉₊ = 3 := (Nat.ceil_eq_iff (by decide)).mpr (by norm_num)
  have p : ratio (5/4) = 16/27 := by rw [double_ratio h, a, b]; norm_num
  obtain ⟨m, k⟩ := recover hr h (measure.trans p.symm) (by rw [measure]; norm_num)
  rw [a] at m
  rw [b] at k
  refine ⟨m, k, ?_⟩
  have hr' : 0 < 2*r := by positivity
  rcases twice hr' with e|e
  · exact .inl (quarter hr' e)
  · right
    have k' : ⌈2*(2*r)⌉₊ = 5 := by omega
    rw [double_ratio hr', k, k']
    norm_num

theorem quarter_iff (hr : 0 < r) : ratio r = 1/4 ↔ ⌈2*r⌉₊ = 2*⌈r⌉₊ := by
  refine ⟨fun e => ?_, quarter hr⟩
  have k := Nat.ceil_pos.mpr (show 0 < 2*r by positivity)
  have cube : ((⌈r⌉₊:ℝ)/⌈2*r⌉₊)^3 = ((1:ℝ)/2)^3 := by
    rw [double_ratio hr] at e
    linarith
  rw [pow_left_inj₀ (by positivity) (by positivity) (by decide),
    div_eq_div_iff (by positivity) (by norm_num), one_mul, mul_comm] at cube
  exact_mod_cast cube.symm

/-- Once the first count is known, the later ratios determine every
subsequent count. Ratios alone can leave the starting count unknown. -/
theorem later {s : ℝ} (hr : 0 < r) (hs : 0 < s)
    (start : ⌈r⌉₊ = ⌈s⌉₊) (k : ℕ)
    (same : ∀ i : ℕ, i < k → ratio (2^i*r) = ratio (2^i*s)) :
    ⌈2^k*r⌉₊ = ⌈2^k*s⌉₊ := by
  induction k with
  | zero => simpa
  | succ k ih =>
    have eq := same k (by omega)
    have a : 0 < 2^k*r := by positivity
    have b : 0 < 2^k*s := by positivity
    rw [pow_succ', mul_assoc, mul_assoc]
    by_cases q : ratio (2^k*r) = 1/4
    · rw [(quarter_iff a).mp q, (quarter_iff b).mp (eq.symm.trans q),
        ih fun i hi => same i (by omega)]
    · exact (recover a b eq q).2

section Ruler
open ReasonSpace ReasonSpace.Paper AtThePresent
variable {I : Type*} [Fintype I] {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
variable {t u a b w : I} {m k : ℕ} {s : Laws I} {x : I → V}

/-- Compare a pair with m copies of the latest gap. The two lists
consist of A, W and m copies of P respectively, filled out with T. -/
theorem spans (h : RepresentsAll x s) (reflect : s.M (atom b) (atom t) (atom w))
    (tu : t ≠ u) (ta : t ≠ a) (ua : u ≠ a) (uw : u ≠ w) (aw : a ≠ w)
    (pos : 0 < m) (fit : m ≤ 2^k) :
    s.r (atom t) (entries t u a w (show 0+1 ≤ 2^k by omega))
      (entries t u a w (show m+0 ≤ 2^k by omega)) ↔
      ⌈dist (x a) (x b) / dist (x u) (x t)⌉₊ ≤ m := by
  classical
  have f : 0+1 ≤ 2^k := by omega
  have g : m+0 ≤ 2^k := by omega
  have i := congrFun (counts t u a w f) a
  have j := congrFun (counts t u a w g) u
  have z := congrFun (counts t u a w f) u
  simp [ta, aw.symm] at i
  simp [tu] at j
  simp [tu, ua.symm, uw.symm] at z
  have ha : 0 < entries t u a w f a :=
    pos_of_mul_pos_right (i.symm ▸ (show (0:ℝ) < 1 by norm_num)) (by positivity)
  have hu : 0 < entries t u a w g u :=
    pos_of_mul_pos_right (j.symm ▸ (show (0:ℝ) < m by positivity)) (by positivity)
  have legal : Ask (atom t) (entries t u a w f) (entries t u a w g) := by
    refine ⟨atom_valid _, valid_weights _, valid_weights _, apart _ ta ha, apart _ tu hu,
      ?_, ⟨t, a, u, pos_atom _, ha, hu, ta, tu, ua.symm⟩⟩
    intro eq
    rw [eq] at z
    linarith
  have gap : 0 < dist (x u) (x t) := dist_pos.mpr (h.1.ne tu.symm)
  rw [h.weak legal, mark_atom, dist_comm, dist_comm (x t), dist_eq_norm, dist_eq_norm,
    offset h reflect, offset h reflect, Nat.ceil_le, div_le_iff₀ gap]
  simp only [listPoint, Nat.cast_zero, Nat.cast_one, zero_smul, one_smul, add_zero,
    zero_add, norm_smul, Real.norm_of_nonneg (by positivity : (0:ℝ) ≤ m),
    ← dist_eq_norm]
  rw [mul_le_mul_iff_right₀ (by rw [Real.norm_eq_abs]; positivity)]

end Ruler

section Observation
open ReasonSpace ReasonSpace.Paper
variable {I : Type*} [Fintype I] {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

lemma quarter_distance (a b : V) (f : ℝ) :
    let z := a + f • (b-a)
    dist z a ^ 2 - dist z (midpoint ℝ a (midpoint ℝ a b)) ^ 2 =
      (f / 2 - 1 / 16) * dist a b ^ 2 := by
  dsimp only
  have d : a + f • (b-a) - midpoint ℝ a (midpoint ℝ a b) =
      (f-1/4) • (b-a) := by
    simp only [midpoint_eq_smul_add, invOf_eq_inv]
    module
  rw [dist_comm a b]
  simp only [dist_eq_norm, d, add_sub_cancel_left, norm_smul, Real.norm_eq_abs, mul_pow, sq_abs]
  ring

/-- A and B are the two release records, c is the first Entity after
one tick and t is the latest clock mark. Asking from t halves both
distances. The first record and second record supply representatives
u and v even though both alternatives refer to the first record. -/
theorem after_fall {s : Laws I} {x : I → V} (h : RepresentsAll x s)
    {t c w u v : I} {a b : W I} (va : Valid a) (vb : Valid b)
    (tu : t ≠ u) (tv : t ≠ v) (uv : u ≠ v) (au : 0 < a u) (bv : 0 < b v)
    (distinct : mark x a ≠ mark x b) (reflect : s.M (atom c) (atom t) (atom w))
    {n : ℕ} (positive : 0 < n)
    (move : x c = mark x a + ((n:ℝ)^3)⁻¹ • (mark x b - mark x a)) :
    s.tie (atom t) (pair a (atom w)) (pair (pair a (pair a b)) (atom w)) ↔ n = 2 := by
  have diff : a ≠ b := fun e => distinct (congrArg (mark x) e)
  have first := pair_pos_left au ((atom_valid w).nn u)
  have second := pair_pos_left (pair_pos_right (va.nn v)
    (pair_pos_right (va.nn v) bv)) ((atom_valid w).nn v)
  have legal : Ask (atom t) (pair a (atom w)) (pair (pair a (pair a b)) (atom w)) := by
    refine ⟨atom_valid _, va.pairing (atom_valid _),
      (va.pairing (va.pairing vb)).pairing (atom_valid _), apart t tu first,
      apart t tv second, ?_, ⟨t, u, v, pos_atom _, first, second, tu, tv, uv⟩⟩
    intro e
    apply (left_ne (left_ne diff).symm).symm
    exact add_right_cancel (smul_right_injective (W I) (by norm_num : (2:ℝ)⁻¹ ≠ 0) e)
  have mid := h.mid_of reflect
  rw [h.tie legal, mid, mark_pair, mark_pair, mid_dist, mid_dist,
    div_left_inj₀ (by norm_num : (2:ℝ) ≠ 0), mark_pair, mark_pair, mark_atom, move,
    ← dist_sq_eq, ← sub_eq_zero, quarter_distance]
  have d := dist_pos.mpr distinct
  rw [mul_eq_zero, or_iff_left (by positivity), sub_eq_zero]
  have p : 0 < (n:ℝ) := by positivity
  have cube : ((n:ℝ)^3)⁻¹ / 2 = 1/16 ↔ (n:ℝ)^3 = (2:ℝ)^3 := by
    field_simp
    constructor <;> intro e <;> linarith
  rw [cube, pow_left_inj₀ p.le (by norm_num) (by decide)]
  norm_cast

end Observation

/-! Use all material pairs. The diagonal of the sum is identically zero. -/
section Motion
variable {I V : Type*} [Fintype I] [NormedAddCommGroup V] [NormedSpace ℝ V]

def pair (h : ℝ) (a b : V) : V := ((⌈dist a b / h⌉₊:ℝ)^3)⁻¹ • (b - a)

theorem pair_size (h : ℝ) (hh : 0 < h) (a b : V) :
    ‖pair h a b‖ = h * pull (dist a b / h) := by
  rw [pair, norm_smul, Real.norm_of_nonneg (by positivity), ← dist_eq_norm, dist_comm b a, pull]
  rw [mul_div_assoc', mul_div_cancel₀ _ hh.ne']
  exact (div_eq_inv_mul _ _).symm

theorem opposite (h : ℝ) (a b : V) : pair h a b = -pair h b a := by
  rw [pair, pair, dist_comm b a, ← smul_neg, neg_sub]

def propose (h : ℝ) (x v : I → V) (i : I) : V :=
  v i + ∑ j, pair h (x i) (x j)

theorem conserved (h : ℝ) (x v : I → V) :
    ∑ i, propose h x v i = ∑ i, v i := by
  unfold propose
  rw [sum_add_distrib, add_eq_left]
  let w := ∑ i, ∑ j, pair h (x i) (x j)
  have e : w = -w := by
    unfold w
    conv_lhs => rw [sum_comm]
    rw [← sum_neg_distrib]
    exact sum_congr rfl fun i _ => by
      rw [← sum_neg_distrib]
      exact sum_congr rfl fun j _ => opposite h _ _
  have zero : (2:ℝ) • w = 0 := by
    rw [two_smul]
    exact eq_neg_iff_add_eq_zero.mp e
  exact (smul_eq_zero.mp zero).resolve_left (by norm_num)

def nextStep (h : ℝ) (x v : I → V) : I → V :=
  SharedSteps.step (propose h x v) (SharedSteps.settled x (propose h x v))

theorem balanced [Nonempty I] (h : ℝ) (x v : I → V) :
    Transfers.Chain v (nextStep h x v) := by
  rw [Transfers.chain_iff, nextStep, SharedSteps.total, conserved]

def tick (h : ℝ) (x v : I → V) (i : I) := x i + nextStep h x v i

/-- A finite population can continue for any finite number of ticks. -/
def run (h : ℝ) (x v : I → V) : ℕ → (I → V) × (I → V)
  | 0 => (x, v)
  | k+1 =>
    let (p, w) := run h x v k
    (tick h p w, nextStep h p w)

theorem distinct (h : ℝ) {x : I → V} (hx : Function.Injective x) (v : I → V) (k : ℕ) :
    Function.Injective (run h x v k).1 := by
  induction k with
  | zero => exact hx
  | succ k ih => exact SharedSteps.resolves ih (propose h (run h x v k).1 (run h x v k).2)

theorem keeps_total (h : ℝ) (x v : I → V) (k : ℕ) :
    ∑ i, (run h x v k).2 i = ∑ i, v i := by
  induction k with
  | zero => rfl
  | succ k ih =>
    change ∑ i, nextStep h (run h x v k).1 (run h x v k).2 i = _
    rw [nextStep, SharedSteps.total, conserved, ih]

/-! First release when all pairs have the same count. -/

lemma from_rest {x : I → V} {h : ℝ} {n : ℕ}
    (same : ∀ i j, i ≠ j → ⌈dist (x i) (x j) / h⌉₊ = n) (i : I) :
    propose h x 0 i = ((n:ℝ)^3)⁻¹ • ((∑ j, x j) - (Fintype.card I:ℝ) • x i) := by
  have per (j : I) : pair h (x i) (x j) = ((n:ℝ)^3)⁻¹ • (x j - x i) := by
    by_cases e : i = j
    · simp [e, pair]
    · rw [pair, same i j e]
  rw [propose, Pi.zero_apply, zero_add, sum_congr rfl (fun j _ => per j), ← smul_sum,
    sum_sub_distrib, sum_const, card_univ, Nat.cast_smul_eq_nsmul]

theorem scale {x : I → V} {h : ℝ} {n : ℕ}
    (same : ∀ i j, i ≠ j → ⌈dist (x i) (x j) / h⌉₊ = n) (i j : I) :
    x i + propose h x 0 i - (x j + propose h x 0 j) =
      (1 - (Fintype.card I:ℝ) / n^3) • (x i - x j) := by
  rw [from_rest same, from_rest same, div_eq_mul_inv]
  module

theorem release {x : I → V} {h : ℝ} {n : ℕ} (hx : Function.Injective x)
    (same : ∀ i j, i ≠ j → ⌈dist (x i) (x j) / h⌉₊ = n)
    (diff : Fintype.card I ≠ n^3) (i j : I) :
    tick h x 0 i - tick h x 0 j = (1 - (Fintype.card I:ℝ) / n^3) • (x i - x j) := by
  have ne : (1 - (Fintype.card I:ℝ) / n^3) ≠ 0 := by
    by_cases pos : n = 0
    · simp [pos]
    intro e
    have eq := (div_eq_iff (by positivity : (n:ℝ)^3 ≠ 0)).mp (sub_eq_zero.mp e).symm
    rw [one_mul] at eq
    exact diff (by exact_mod_cast eq)
  have free : Function.Injective (fun i => x i + propose h x 0 i) := by
    intro a b e
    have eq := sub_eq_zero.mpr e
    rw [scale same, smul_eq_zero, or_iff_right ne, sub_eq_zero] at eq
    exact hx eq
  simp only [tick, nextStep, SharedSteps.no_conflict hx _ free]
  exact scale same i j

theorem frozen {x : I → V} {h : ℝ} {n : ℕ} (many : 2 ≤ Fintype.card I)
    (same : ∀ i j, i ≠ j → ⌈dist (x i) (x j) / h⌉₊ = n)
    (cube : Fintype.card I = n^3) (k : ℕ) : run h x 0 k = (x, 0) := by
  have pos : 0 < (n:ℝ)^3 := by
    exact_mod_cast (show 0 < n^3 by omega)
  have meet : Function.IsConst (fun i => x i + propose h x 0 i) := by
    intro i j
    apply sub_eq_zero.mp
    rw [scale same, cube, Nat.cast_pow, div_self pos.ne', sub_self, zero_smul]
  have still : nextStep h x 0 = 0 := by
    apply SharedSteps.still many meet
    rw [conserved]
    simp
  induction k with
  | zero => rfl
  | succ k ih =>
    simp [run, ih, still]
    funext i
    simp [tick, still]

/-! A source acting on a probe. The gap count may differ between
source Entities, provided each uses its own fixed count across the probe. -/
open Transfers

def center (x : I → V) : V := meanStep univ x

def field (h : ℝ) (y : I → V) (p : V) : V := ∑ j, pair h p (y j)

variable {J : Type*} [Fintype J] [Nonempty J]

lemma constant_field (a : V) : center (fun _ : J => a) = a := by
  exact (common_iff _ _).mp (.start _)

theorem average {h : ℝ} {y : I → V} {x : J → V} {n : I → ℕ}
    (same : ∀ i j, ⌈dist (x i) (y j) / h⌉₊ = n j) :
    center (fun i => field h y (x i)) =
      ∑ j, ((n j:ℝ)^3)⁻¹ • (y j - center x) := by
  have c (v : V) : (Fintype.card J:ℝ)⁻¹ • ∑ _ : J, v = v := by
    simpa [center, meanStep] using (constant_field (J := J) v)
  unfold center meanStep field
  simp only [pair, same, card_univ]
  rw [sum_comm, smul_sum]
  apply sum_congr rfl
  intro j _
  rw [← smul_sum, smul_comm, sum_sub_distrib, smul_sub, c]

theorem source [Nonempty I] {h : ℝ} {y : I → V} {x : J → V} {n : ℕ}
    (same : ∀ i j, ⌈dist (x i) (y j) / h⌉₊ = n) :
    center (fun i => field h y (x i)) =
      ((Fintype.card I:ℝ) / n^3) • (center y - center x) := by
  have pos : (Fintype.card I:ℝ) ≠ 0 := by exact_mod_cast Fintype.card_pos.ne'
  have cy : center y = (Fintype.card I:ℝ)⁻¹ • ∑ i, y i := by simp [center, meanStep]
  rw [average (n := fun _ => n) same, ← smul_sum, sum_sub_distrib, sum_const, card_univ,
    ← Nat.cast_smul_eq_nsmul ℝ, cy, smul_sub, smul_sub,
    smul_smul, smul_smul, div_eq_mul_inv]
  rw [mul_right_comm (Fintype.card I:ℝ), mul_inv_cancel₀ pos, one_mul, mul_comm]

theorem three_probes {K L : Type*} [Fintype K] [Nonempty K] [Fintype L] [Nonempty L]
    {h : ℝ} {y : I → V} {x : J → V} {z : K → V} {w : L → V} {n : I → ℕ}
    (lo : ∀ i j, ⌈dist (x i) (y j) / h⌉₊ = n j)
    (mid : ∀ i j, ⌈dist (z i) (y j) / h⌉₊ = n j)
    (hi : ∀ i j, ⌈dist (w i) (y j) / h⌉₊ = n j)
    (equal : center x + center w = center z + center z) :
    center (fun i => field h y (x i)) + center (fun i => field h y (w i)) =
      center (fun i => field h y (z i)) + center (fun i => field h y (z i)) := by
  rw [average lo, average hi, average mid, ← sum_add_distrib, ← sum_add_distrib]
  apply sum_congr rfl
  intro j _
  rw [← smul_add, ← smul_add, sub_add_sub_comm, equal, sub_add_sub_comm]

end Motion
end CountingGaps
