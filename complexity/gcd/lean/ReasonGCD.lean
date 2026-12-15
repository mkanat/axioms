import ReasonBounds

/-! Reduced denominators near any normalized input, and arithmetic
invariants of the doubling and reflection procedure. -/
noncomputable section
namespace ReasonGCD
open ReasonBounds

/-- The answer is determined at every reduced fraction.
At an irrational input the implication imposes no restriction. -/
def Correct (t y : ℝ) : Prop :=
  ∀ p n : ℕ, 0 < p → p < n → p.Coprime n → t = (p:ℝ)/n → y = 1/(n:ℝ)

theorem small : Tiny Correct := by
  intro a b ε ha hab hb he
  obtain ⟨m,hm⟩ := exists_nat_gt (max (1/(b-a)) (1/ε))
  obtain ⟨n,hmn,prime⟩ := Nat.exists_infinite_primes m
  have nn : 0 < (n:ℝ) := by exact_mod_cast prime.pos
  have large := lt_of_lt_of_le hm (Nat.cast_le.mpr hmn)
  obtain ⟨g,h⟩ := max_lt_iff.mp large
  have gap := (div_lt_iff₀ (by linarith : 0 < b-a)).mp g
  have tiny : 1/(n:ℝ) < ε := by
    rw [div_lt_iff₀ nn,mul_comm]
    exact (div_lt_iff₀ he).mp h
  let p := ⌊(n:ℝ)*a⌋₊ + 1
  have lo : (n:ℝ)*a < p := by simpa [p] using Nat.lt_floor_add_one ((n:ℝ)*a)
  have hi : (p:ℝ) < (n:ℝ)*b := by
    simp only [p,Nat.cast_add,Nat.cast_one]
    linarith [Nat.floor_le (mul_nonneg nn.le ha)]
  have pn : p < n := by
    have : (p:ℝ) < n := by nlinarith
    exact_mod_cast this
  have pos : 0 < p := Nat.succ_pos _
  have cop := (prime.coprime_iff_not_dvd.mpr (Nat.not_dvd_of_pos_of_lt pos pn)).symm
  refine ⟨(p:ℝ)/n,⟨?_,?_⟩,fun y hy => ?_⟩
  · rwa [lt_div_iff₀ nn,mul_comm]
  · rwa [div_lt_iff₀ nn,mul_comm]
  · rwa [hy p n pos pn cop rfl]

theorem one_position {E : Type} [TopologicalSpace E] {s : Set E} (conn : IsPreconnected s)
    {t y : E → ℝ} (ct : ContinuousOn t s) {ε : ℝ} (ep : 0 < ε)
    (valid : ∀ z ∈ s, t z ∈ Set.Icc (0:ℝ) 1 ∧ Correct (t z) (y z) ∧ ε ≤ y z)
    {p q : E} (hp : p ∈ s) (hq : q ∈ s) : t p = t q :=
  isolated small conn ct ep valid hp hq

/-- Reflection across any integral multiple of s preserves the GCD. -/
theorem reflection {s y b : ℕ} (multiple : s ∣ y) (lt : b < 2*y) :
    Nat.gcd s (2*y-b) = Nat.gcd s b := by
  have dvd : s ∣ 2*y := dvd_mul_of_dvd_right multiple _
  apply Eq.symm
  apply Nat.gcd_greatest (Nat.gcd_dvd_left s b)
  · exact Nat.dvd_sub ((Nat.gcd_dvd_left s b).trans dvd) (Nat.gcd_dvd_right s b)
  · intro k left right
    exact Nat.dvd_gcd left ((Nat.dvd_sub_iff_right lt.le (left.trans dvd)).mp right)

theorem fold_inside {y b : ℕ} (above : y < b) (below : b < 2*y) :
    0 < 2*y-b ∧ 2*y-b < y := by omega

/-- Once the marker reaches s, the next short arm is strictly smaller. -/
theorem descent {s b : ℕ} (pos : 0 < b) (inside : b < 2*s) (distinct : b ≠ s) :
    let r := if s < b then 2*s-b else b
    0 < r ∧ r < s ∧ Nat.gcd s r = Nat.gcd s b := by
  dsimp only
  split
  next gt => exact ⟨(fold_inside gt inside).1,(fold_inside gt inside).2,
    reflection (dvd_refl _) inside⟩
  next => exact ⟨pos,by omega,rfl⟩

/-- At scale 2^k s, first fold if needed. A zero result encodes an
immediate return of the measure s, never an individual at the origin. -/
def descend (s : ℕ) : ℕ → ℕ → ℕ
  | 0, b => if s < b then 2*s-b else b
  | k+1, b =>
    let y := 2^k * s
    let r := if 2*y < b then 4*y-b else b
    if r = y then 0 else descend s k r

theorem descend_ok (s k b : ℕ) (pos : 0 < b) (inside : b < 2*(2^k*s))
    (free : b ≠ 2^k*s) :
    descend s k b < s ∧ Nat.gcd s (descend s k b) = Nat.gcd s b := by
  induction k generalizing b with
  | zero =>
    simp only [pow_zero,one_mul] at inside free
    exact (descent pos inside free).2
  | succ k ih =>
    let y := 2^k*s
    have dy : 2^(k+1)*s = 2*y := by unfold y; ring
    rw [dy] at inside free
    let r := if 2*y < b then 4*y-b else b
    have h : 0 < r ∧ r < 2*y ∧ Nat.gcd s r = Nat.gcd s b := by
      unfold r
      split
      next gt =>
        rw [show 4*y = 2*(2*y) by omega]
        exact ⟨(fold_inside gt inside).1,(fold_inside gt inside).2,
          reflection (dvd_mul_of_dvd_right (dvd_mul_left _ _) _) inside⟩
      next => exact ⟨pos,by omega,rfl⟩
    change (if r = y then 0 else descend s k r) < s ∧
      Nat.gcd s (if r = y then 0 else descend s k r) = Nat.gcd s b
    split
    next eq =>
      have sy : s ∣ r := by rw [eq]; exact dvd_mul_left _ _
      have sp : 0 < s := by
        by_contra! hz
        have zero : s = 0 := by omega
        simp [y,zero] at inside
      exact ⟨sp,by rw [Nat.gcd_zero_right,← h.2.2,Nat.gcd_eq_left sy]⟩
    next ne =>
      obtain ⟨lt,g⟩ := ih r h.1 h.2.1 ne
      exact ⟨lt,g.trans h.2.2⟩

/-- The next smaller arm is at most half the previous larger arm. -/
theorem two_phases {s b r : ℕ} (lt : s < b) (shrinks : r < s)
    (short : b < 2*s → r = b-s) : 2*r ≤ b := by omega

/-- Product form of the telescoping estimate. -/
theorem telescope {l : ℕ} (a : ℕ → ℝ) (pos : ∀ i, 0 < a i) :
    (∏ i ∈ Finset.range l, a i / a (i+1)) = a 0 / a l := by
  induction l with
  | zero => simp [(pos 0).ne']
  | succ l ih =>
    rw [Finset.prod_range_succ,ih]
    exact div_mul_div_cancel₀ (pos l).ne'


/-- Supply the independent tie rows and their pivot columns from §7.2.
Use powers so that the conclusion includes every integer rounding case. -/
theorem single_run {p n j r f c u : ℕ} (cop : p.Coprime n) (pos : 0 < n)
    (A : Matrix (Fin j) (Fin j) ℤ) (nz : A.det ≠ 0)
    (v : Fin j → Fin 3 → Fin j → ℤ)
    (rows : ∀ i, A i = ∑ k, v i k) (diff : ∀ i k, Difference (v i k))
    (b : Fin j → ℤ) (col : Fin j)
    (fixed : ∀ x : Fin j → ℝ, (∀ i, ∑ k, (A i k : ℝ)*x k = b i) →
      x col = (p:ℝ)/n)
    (ties : j ≤ r + f) (places : j ≤ 1 + c + u) :
    n ≤ 3^(r + f) ∧ n ≤ 3^(1 + c + u) := by
  have h := denominator cop pos A nz v rows diff b col fixed
  exact ⟨h.trans (Nat.pow_le_pow_right (by decide) ties),
    h.trans (Nat.pow_le_pow_right (by decide) places)⟩

/-- h is any lower bound on the least exponent with n ≤ 3^h. -/
theorem budgets {n r f c u h : ℕ}
    (least : ∀ a : ℕ, n ≤ 3^a → h ≤ a)
    (run : n ≤ 3^(r + f) ∧ n ≤ 3^(1 + c + u)) :
    h + c ≤ r + f + c ∧ h + 2 ≤ (3+c) + u ∧
    (u = 0 → 2*h ≤ r + f + c + 1) := by
  have := least _ run.1
  have := least _ run.2
  omega

theorem placement_cost (r u : ℕ) :
    r + 2 * (6 + u) + 6 = 18 + r + 2*u := by omega

/-- Eliminate the update count to express both restrictions solely
in terms of the three budgets. This uses upper bounds on the same test set. -/
theorem joint_budgets {L r f c u : ℕ} (updates : u ≤ f)
    (pieces : L ≤ 3^r * 2^(c+u+1)) (split : L ≤ 4^r * 2^f) :
    L ≤ min (3^r * 2^(c+f+1)) (4^r * 2^f) := by
  exact le_min (pieces.trans (Nat.mul_le_mul_left _
    (Nat.pow_le_pow_right (by decide) (by omega)))) split

/-- On one run both ties and placement variables constrain the same F. -/
theorem imposed_floor {r f c u h : ℕ} (updates : u ≤ f)
    (ties : h ≤ r+f) (positions : h ≤ 1+c+u) :
    max (h-r) (h-1-c) ≤ f := by omega

/-- With only A, X and B, the distances are t, 1-t and 1.
A tie compares two of them directly or with a factor of two. -/
def ThreeTie (t : ℝ) :=
  t = 1-t ∨ t = 1 ∨ 1-t = 1 ∨
  2*t = 1-t ∨ 2*(1-t) = t ∨ 2*t = 1 ∨ 2*(1-t) = 1 ∨ 2 = t ∨ 2 = 1-t

theorem three_points {t : ℝ} (lo : 0 < t) (hi : t < 1) (h : ThreeTie t) :
    t = 1/3 ∨ t = 1/2 ∨ t = 2/3 := by
  by_contra! e
  rcases h with h|h|h|h|h|h|h|h|h <;> first
    | exact e.1 (by linarith)
    | exact e.2.1 (by linarith)
    | exact e.2.2 (by linarith)

theorem quarter_excluded : ¬ ThreeTie (1/4) := by norm_num [ThreeTie]

/-- A read comparing the two arms suffices on this restricted family. -/
theorem shorter {t : ℝ} (lo : 0 < t) (hi : t < 1) (h : ThreeTie t) :
    (t = 1/2 ∧ min t (1-t) = 1/2) ∨
    ((t = 1/3 ∨ t = 2/3) ∧ min t (1-t) = 1/3) := by
  rcases three_points lo hi h with e|e|e <;> rw [e] <;> norm_num [min_def]

/-- A fixed list of left and right choices, measured in units of the
last half-interval. The final two output roles are y and x. -/
inductive Cuts : ℕ → ℕ → ℕ → ℕ → ℕ → Prop where
  | last (l : ℕ) : Cuts 1 l (l+2) (l+1) l
  | left {k l m r x y} : l < m → 2*m = l+r → Cuts k l m x y →
      Cuts (k+1) l r x y
  | right {k l m r x y} : l < m → 2*m = l+r → Cuts k m r x y →
      Cuts (k+1) l r x y

theorem Cuts.gap {k l r x y} (h : Cuts k l r x y) : y + 1 = x := by
  induction h with
  | last => rfl
  | left _ _ _ ih | right _ _ _ ih => exact ih

theorem cuts_exist (k l p : ℕ) (odd : p % 2 = 1) (lt : p < 2^(k+1)) :
    ∃ y, Cuts (k+1) l (l+2^(k+1)) (l+p) y := by
  induction k generalizing l p with
  | zero =>
    have e : p = 1 := by norm_num at lt; omega
    subst p
    exact ⟨_,by simpa using Cuts.last l⟩
  | succ k ih =>
    have even : 2^(k+1) % 2 = 0 := by rw [pow_succ]; omega
    have pos : 0 < 2^(k+1) := by positivity
    rw [pow_succ _ (k+1)] at lt ⊢
    by_cases a : p < 2^(k+1)
    · obtain ⟨y,tail⟩ := ih l p odd a
      exact ⟨y,.left (by omega) (by omega) tail⟩
    · obtain ⟨y,tail⟩ := ih (l+2^(k+1)) (p-2^(k+1)) (by omega) (by omega)
      rw [show l+2^(k+1)+(p-2^(k+1)) = l+p by omega] at tail
      rw [show l+2^(k+1)+2^(k+1) = l+2^(k+1)*2 by omega] at tail
      exact ⟨y,.right (m := l+2^(k+1)) (by omega) (by omega) tail⟩

/-- The last half-interval already realizes the GCD of the two arms. -/
theorem prepared_answer (k p : ℕ) (odd : p % 2 = 1) (lt : p < 2^(k+1)) :
    ∃ y, Cuts (k+1) 0 (2^(k+1)) p y ∧ p-y = p.gcd (2^(k+1)-p) := by
  obtain ⟨y,h⟩ := cuts_exist k 0 p odd lt
  simp only [zero_add] at h
  have cop := (Nat.coprime_two_right.mpr (Nat.odd_iff.mpr odd)).pow_right (k+1)
  refine ⟨y,h,?_⟩
  rw [Nat.gcd_sub_self_right lt.le,cop.gcd_eq_one]
  have := h.gap
  omega

/-- Apply the ordinary-only preparation certificate with Change excluded.
Adding any later solution work cannot improve this lower bound. -/
theorem dyadic_minimum {k r f c extra : ℕ}
    (ties : 2^k ≤ 2^(r+f)) (places : 2^k ≤ 2^c) :
    k ≤ c ∧ 2*k ≤ r+f+c+extra := by
  have h := (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp ties
  have g := (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp places
  omega


/-- In eighths of AB, no pair in the required five-point configuration
has the unit separation. The vacant midpoint 4 supplies it with X. -/
theorem parked :
    (∀ x ∈ ([-16,-8,0,3,8] : List ℤ), ∀ y ∈ ([-16,-8,0,3,8] : List ℤ),
      |x-y| ≠ 1) ∧
    (4 : ℤ) ∉ [-16,-8,0,3,8] ∧ 2*(4 : ℤ) = 0+8 ∧ |(4 : ℤ)-3| = 1 := by
  simp only [List.mem_cons,List.not_mem_nil,or_false]
  constructor
  · rintro x (rfl|rfl|rfl|rfl|rfl) y (rfl|rfl|rfl|rfl|rfl) <;> norm_num
  · norm_num

end ReasonGCD
