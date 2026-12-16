import Mathlib.InformationTheory.Coding.Kraft
import ReasonBounds
import ReasonSpace.Consequences.Decisions.Comparisons
import ReasonRepresentation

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

/-- No straightness hypothesis. The general counting theorem supplies
the first bound using the stock of 3+c and the number of placements. -/
theorem stock_budget {L r f c u : ℕ} (updates : u ≤ f)
    (count : L ≤ 3^r * 5^(1+(2+c)*(c+u))) :
    L ≤ 3^r * 5^(1+(2+c)*(c+f)) := by
  apply count.trans
  exact Nat.mul_le_mul_left _ (Nat.pow_le_pow_right (by decide)
    (Nat.add_le_add_left (Nat.mul_le_mul_left _ (Nat.add_le_add_left updates _)) _))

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

/-- The triples A=(0,0), X=(1,0), B=(3,0) and A=(0,0), X=(1,0),
B=(1,2) have the same elementary answers. Compare squared distances,
multiplying either side by four for a half-distance question. -/
def sides (b : ℕ) (i : Fin 3) := if i = 0 then 1 else if i = 1 then 4 else b

theorem bent_third : (∀ i j : Fin 3, ∀ a b : Bool,
    (if a then 4 else 1) * sides 9 i ≤ (if b then 4 else 1) * sides 9 j ↔
    (if a then 4 else 1) * sides 5 i ≤ (if b then 4 else 1) * sides 5 j) ∧
    (3:ℕ)^2 ≠ 1^2 + 2^2 := by decide

/-- Both prescribed ties force the midpoint in every representation. -/
theorem force_midpoint {I : Type} [Fintype I] {V : Type}
    [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    {s : ReasonSpace.Paper.Laws I} {p : I → V}
    (h : ReasonSpace.Paper.RepresentsAll p s) {a x b : I}
    (ax : a ≠ x) (ab : a ≠ b) (xb : x ≠ b) :
    s.M (ReasonSpace.Paper.atom a) (ReasonSpace.Paper.atom x)
      (ReasonSpace.Paper.atom b) ↔ p x = midpoint ℝ (p a) (p b) :=
  h.midpoint_test ax ab xb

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

/-- For a placement forced straight at each step, the linear equation
from an elementary tie has coefficient of magnitude 1, 2 or 3. -/
def Grid (j : ℕ) (x : ℝ) := ∃ z : ℤ, (6:ℝ)^j * x = z

theorem Grid.step {j : ℕ} {x u v : ℝ} {d a b : ℤ}
    (hu : Grid j u) (hv : Grid j v) (div : d ∣ 6)
    (tie : (d : ℝ)*x = a*u + b*v) : Grid (j+1) x := by
  obtain ⟨m,hm⟩ := hu
  obtain ⟨n,hn⟩ := hv
  obtain ⟨e,he⟩ := div
  have eq : (6:ℝ) = d * (e:ℝ) := by exact_mod_cast he
  refine ⟨e*(a*m+b*n),?_⟩
  push_cast
  rw [pow_succ,← hm,← hn]
  calc
    _ = (6:ℝ)^j * e * (d*x) := by
      conv_lhs => arg 1; arg 2; rw [eq]
      ring
    _ = _ := by rw [tie]; ring

theorem Grid.persist {j : ℕ} {x : ℝ} (h : Grid j x) : Grid (j+1) x :=
  Grid.step (d := 1) (a := 1) (b := 0) h h (by decide) (by simp)

/-- The two-tie hypothesis is for individual placements forced straight
before proceeding. The paper proves its necessity in that class. -/
theorem dyadic_minimum {k p j r f c extra : ℕ} (odd : p % 2 = 1)
    (target : Grid j ((p:ℝ)/2^k)) (ties : 2*j ≤ f) (fresh : j = c) :
    k ≤ c ∧ 2*k ≤ f ∧ 3*k ≤ r+f+c+extra := by
  obtain ⟨z,hz⟩ := target
  have dv : 2^k ∣ 6^j*p := by
    apply Int.natCast_dvd_natCast.mp
    refine ⟨z,?_⟩
    rw [← mul_div_assoc] at hz
    have e := (div_eq_iff (by positivity : (2:ℝ)^k ≠ 0)).mp hz
    rw [mul_comm _ z]
    exact_mod_cast e
  have cop := (Nat.coprime_two_right.mpr (Nat.odd_iff.mpr odd)).symm.pow_left k
  have d := cop.dvd_of_dvd_mul_right dv
  rw [show (6:ℕ) = 2*3 from rfl,mul_pow] at d
  have h := ((show Nat.Coprime 2 3 by decide).pow_left k).pow_right j
  have := (Nat.pow_dvd_pow_iff_le_right (by decide : 1 < 2)).mp
    (h.dvd_of_dvd_mul_right d)
  omega

theorem bisection_cost (k : ℕ) : 0 + 2*k + k = 3*k := by omega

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

/-- Combine the two construction certificates with an execution bound
linear in the least exponent h for which n ≤ 3^h. -/
theorem construction_cap {n h r f c u w a : ℕ}
    (least : ∀ i : ℕ, n ≤ 3^i → h ≤ i)
    (ties : n ≤ 3^(r+f)) (places : n ≤ 3^(c+u))
    (solve : w ≤ a*h) :
    w ≤ a * min (r+f) (c+u) ∧ w ≤ a * (r+f+c) := by
  have hs := least _ ties
  exact ⟨solve.trans (Nat.mul_le_mul_left _ (le_min hs (least _ places))),
    solve.trans (Nat.mul_le_mul_left _ (by omega))⟩

/-- For construction budget b, k = floor(b/3). The stock counting
bound on the 2^(k-1) odd numerators gives a linear lower bound on w. -/
theorem construction_floor {b k s w : ℕ} (scale : k = b/3)
    (count : 2^(k-1) ≤ 3^w * 5^(1+(s-1)*w)) :
    b ≤ (6+9*(s-1))*w+14 := by
  have h : 2^(k-1) ≤ 2^(2*w + 3*(1+(s-1)*w)) := by
    rw [pow_add,pow_mul,pow_mul]
    exact count.trans (Nat.mul_le_mul (Nat.pow_le_pow_left (by decide) _)
      (Nat.pow_le_pow_left (by decide) _))
  have := (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp h
  rw [add_mul,mul_assoc]
  omega

/-- With unit short arm, all upward tests double until scale 2^(k-1).
At that scale the long arm is folded to one. -/
theorem first_cut_path {k : ℕ} (hk : 2 ≤ k) :
    (∀ i : ℕ, i < k-1 → 2 * 2^i < 2^k-1) ∧
    2^(k-1) < 2^k-1 ∧ 2^k-1 < 2 * 2^(k-1) ∧
    2 * 2^(k-1) - (2^k-1) = 1 := by
  have lo : 2^1 ≤ 2^(k-1) := Nat.pow_le_pow_right (by decide) (by omega)
  have eq : 2^k = 2^(k-1)*2 := by rw [← pow_succ,Nat.sub_add_cancel (by omega)]
  norm_num at lo
  refine ⟨fun i hi => ?_,by omega,by omega,by omega⟩
  have h : 2^(i+1) ≤ 2^(k-1) := Nat.pow_le_pow_right (by decide) hi
  rw [pow_succ] at h
  omega

/-- With both arms now one, the decreasing scales need no further
reflections. The test at the far endpoint ties precisely at scale two. -/
theorem last_cut_test {i : ℕ} (pos : 1 ≤ i) :
    1 < 2^i ∧ (2^i = 2 ↔ i = 1) := by
  have h : 2^1 ≤ 2^i := Nat.pow_le_pow_right (by decide) pos
  have up : 2^i ≤ 2^1 ↔ i ≤ 1 := Nat.pow_le_pow_iff_right (by decide)
  norm_num at h up
  omega

/-- Count orientation, upward tests and descending passes separately.
Each double, fold or halving includes returning a retired point. -/
theorem first_cut_cost {k : ℕ} (hk : 2 ≤ k) :
    let r := 1 + k + 3*(k-1)
    let u := 1 + 2*(k-1) + 2 + 2*(k-2)
    let f := 12+2*u
    r = 4*k-2 ∧ u = 4*k-3 ∧ f = 8*k+6 ∧
    r+f+6 = 4*(3*k)+10 ∧ (k+2)+6 = k+8 := by
  dsimp
  omega

/-- When a reduced input exists, comparing with any correct result
accepts exactly the correct proposals. -/
theorem check_result {t g y : ℝ} {p n : ℕ} (pos : 0 < p) (lt : p < n)
    (cop : p.Coprime n) (eq : t = (p:ℝ)/n) (computed : Correct t g) :
    y = g ↔ Correct t y := by
  constructor
  · rintro rfl
    exact computed
  · intro ok
    exact (ok p n pos lt cop eq).trans (computed p n pos lt cop eq).symm

/-- The disjoint-pair comparison works without any straightness assumption. -/
theorem compare_segments {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (p q u v : V) :
    dist (midpoint ℝ p u) (midpoint ℝ q u) =
      dist (midpoint ℝ p u) (midpoint ℝ p v) ↔ dist p q = dist u v := by
  rw [ReasonSpace.mid_dist,midpoint_comm p u,midpoint_comm p v,ReasonSpace.mid_dist]
  constructor <;> intro h <;> linarith

/-- Use the left input arm itself as the proposal. -/
theorem left_arm {t g : ℝ} {p n : ℕ} (pos : 0 < p) (lt : p < n)
    (cop : p.Coprime n) (eq : t = (p:ℝ)/n) (computed : Correct t g) :
    Correct t t ↔ p = 1 := by
  rw [← check_result pos lt cop eq computed,computed p n pos lt cop eq,eq]
  have hn : (n:ℝ) ≠ 0 := by exact_mod_cast (show n ≠ 0 by omega)
  rw [div_left_inj₀ hn]
  norm_cast

/-- On an accepting record for AX, AX itself supplies the continuous
output for the earlier isolation proof. -/
theorem accept_isolated {E : Type} [TopologicalSpace E] {s : Set E}
    (conn : IsPreconnected s) {t : E → ℝ} (ct : ContinuousOn t s)
    {ε : ℝ} (ep : 0 < ε)
    (valid : ∀ z ∈ s, t z ∈ Set.Icc (0:ℝ) 1 ∧ Correct (t z) (t z) ∧ ε ≤ t z)
    {p q : E} (hp : p ∈ s) (hq : q ∈ s) : t p = t q :=
  one_position conn ct ep valid hp hq

/-- For two unit arms, a common measure has integral reciprocal.
On a connected accepting set this reciprocal cannot take two values. -/
theorem common_isolated {E : Type} [TopologicalSpace E] {s : Set E}
    (conn : IsPreconnected s) {t : E → ℝ} (ct : ContinuousOn t s)
    (valid : ∀ z ∈ s, 0 < t z ∧ ∃ n : ℕ, (t z)⁻¹ = n)
    {p q : E} (hp : p ∈ s) (hq : q ∈ s) : t p = t q := by
  have ci := ct.inv₀ (fun z hz => (valid z hz).1.ne')
  have le {a b : E} (ha : a ∈ s) (hb : b ∈ s) : (t a)⁻¹ ≤ (t b)⁻¹ := by
    by_contra! h
    obtain ⟨m,hm⟩ := (valid b hb).2
    obtain ⟨n,hn⟩ := (valid a ha).2
    rw [hm,hn] at h
    have gap : (m:ℝ)+1 ≤ n := by exact_mod_cast (show m+1 ≤ n by exact_mod_cast h)
    obtain ⟨x,hx,hval⟩ := conn.intermediate_value hb ha ci
      (show (m:ℝ)+1/2 ∈ Set.Icc (t b)⁻¹ (t a)⁻¹ from
        ⟨by linarith,by linarith⟩)
    obtain ⟨k,hk⟩ := (valid x hx).2
    change (t x)⁻¹ = (m:ℝ)+1/2 at hval
    have e : 2*k = 2*m+1 := by
      exact_mod_cast (show 2*(k:ℝ) = 2*m+1 by linarith)
    omega
  exact inv_injective (le_antisymm (le hp hq) (le hq hp))

/-- The bounded-degree certificates of the counting lemma cannot cover
all accepted unit fractions, even with no requirement on rejected costs. -/
theorem common_unbounded (w : ℕ)
    (cert : (Fin w → Fin 3) → Polynomial ℝ)
    (ne : ∀ i, cert i ≠ 0)
    (deg : ∀ i, (cert i).natDegree ≤ 5^(1+(w+3)*w))
    (hit : ∀ j : ℕ, ∃ i, (cert i).IsRoot ((j+2:ℝ)⁻¹)) : False := by
  let L := 3^w * 5^(1+(w+3)*w)
  let t (i : Fin (L+1)) := (i.val+2:ℝ)⁻¹
  have inj : Function.Injective t := by
    intro i j e
    apply Fin.ext
    have h : (i.val:ℝ) + 2 = j.val + 2 := inv_injective e
    exact_mod_cast add_right_cancel h
  have h : L+1 ≤ L := count_roots (k := w) (d := w+3) t inj cert ne deg
    (fun i => hit i.val)
  omega

/-- A bound on an entire calculation applies to the sum of the costs of
preparation, use, and returning the answer in the original convention. -/
theorem paid_representation {L r₀ r₁ f₀ f₁ c₀ c₁ u₀ u₁ : ℕ}
    (up₀ : u₀ ≤ f₀) (up₁ : u₁ ≤ f₁)
    (count : L ≤ 3^(r₀+r₁) * 5^(1+(2+(c₀+c₁))*((c₀+c₁)+(u₀+u₁)))) :
    L ≤ 3^(r₀+r₁) * 5^(1+(2+(c₀+c₁))*((c₀+c₁)+(f₀+f₁))) :=
  stock_budget (Nat.add_le_add up₀ up₁) count

/-- Base-two estimate from the fixed-stock count, with w bounding the
composed procedure. The first reader can be a verifier. -/
theorem paid_floor {h s w L : ℕ} (cases : 2^h ≤ L)
    (count : L ≤ 3^w * 5^(1+(s-1)*w)) :
    h ≤ (2+3*(s-1))*w + 3 := by
  have le : 2^h ≤ 2^(2*w + 3*(1+(s-1)*w)) := by
    rw [pow_add,pow_mul,pow_mul]
    exact (cases.trans count).trans (Nat.mul_le_mul (Nat.pow_le_pow_left (by decide) _)
      (Nat.pow_le_pow_left (by decide) _))
  have := (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp le
  rw [add_mul,mul_assoc]
  omega

/-- If the other k-1 readers must each act, reserve their work before
applying the counting estimate to preparation and the first reader. -/
theorem repeated_floor {h s N k B : ℕ} (cases : 2^h ≤ N-1)
    (reserve : k-1 ≤ B)
    (count : N-1 ≤ 3^(B-(k-1)) * 5^(1+(s-1)*(B-(k-1)))) :
    h + (2+3*(s-1))*(k-1) ≤ (2+3*(s-1))*B + 3 := by
  have le := paid_floor cases count
  have eq := congrArg (fun w => (2+3*(s-1))*w) (Nat.sub_add_cancel reserve)
  rw [Nat.mul_add] at eq
  omega

end ReasonGCD

namespace ReasonGCD.Profiles
open ReasonRepresentation.Frontier

/-- Counts in units of the greatest common measure, for the proof only. -/
structure Input where
  left : ℕ
  right : ℕ
  posL : 0 < left
  posR : 0 < right
  reduced : left.Coprime right
  deriving DecidableEq

def size (x : Input) := x.left + x.right

def unitArm (j : ℕ) : Input := ⟨1,j+1,by omega,by omega,by simp⟩

instance : Infinite Input :=
  Infinite.of_injective unitArm fun i j h => by
    simpa [unitArm] using congrArg Input.right h

/-- Put X at zero in the drawing. These are consecutive outward
reflections. The first point on each ray is an original endpoint. -/
def ray (a i : ℕ) : ℤ := (i+1:ℤ)*a

theorem extend (a i : ℕ) (ha : 0 < a) :
    ray a i < ray a (i+1) ∧ 0 < ray a i ∧
    2 * ray a i = (i:ℤ)*a + ray a (i+1) := by
  unfold ray
  push_cast
  refine ⟨by nlinarith,by positivity,by ring⟩

theorem test (y x : Input) :
    ray x.left (y.right-1) = ray x.right (y.left-1) ↔ x = y := by
  have hy := y.posR
  have hz := y.posL
  have step (a b : ℕ) (pos : 0 < b) : ray a (b-1) = ((b*a:ℕ) : ℤ) := by
    unfold ray
    rw [Nat.cast_sub (by omega : 1 ≤ b),Nat.cast_one,sub_add_cancel,Nat.cast_mul]
  rw [step _ _ hy, step _ _ hz, Int.ofNat_inj]
  constructor
  · intro eq
    have xy : x.left ∣ y.left := x.reduced.dvd_of_dvd_mul_right
      (by rw [← eq]; exact dvd_mul_left _ _)
    have yx : y.left ∣ x.left := y.reduced.dvd_of_dvd_mul_right
      (by rw [mul_comm,eq]; exact dvd_mul_right _ _)
    have l := Nat.dvd_antisymm xy yx
    rw [l,mul_comm y.right] at eq
    have r := Nat.eq_of_mul_eq_mul_left y.posL eq
    cases x; cases y; congr; exact r.symm
  · rintro rfl
    exact mul_comm _ _

/-- A trace of interior extensions. Each step reduces the working
interval and retires the old endpoint outside it. -/
inductive Walk : ℕ → ℕ → List Bool → ℕ → Prop
  | tie (a : ℕ) : Walk a a [] a
  | left {a b g l} : b < a → Walk (a-b) b l g → Walk a b (true::l) g
  | right {a b g l} : a < b → Walk a (b-a) l g → Walk a b (false::l) g

/-- This list specifies the tie branch in advance. The same recurrence
on the actual arms describes the fallback, reading at each node. -/
def plan (a b : ℕ) : List Bool :=
  if a = 0 ∨ b = 0 then [] else
  if b < a then true :: plan (a-b) b else
  if a < b then false :: plan a (b-a) else []
termination_by a+b
decreasing_by all_goals omega

theorem planned (a b : ℕ) (ha : 0 < a) (hb : 0 < b) :
    Walk a b (plan a b) (Nat.gcd a b) ∧ (plan a b).length + 2 ≤ a+b := by
  rw [plan,ite_eq_right (by omega : ¬ (a = 0 ∨ b = 0))]
  split
  · rename_i h
    obtain ⟨run,len⟩ := planned (a-b) b (by omega) hb
    rw [Nat.gcd_sub_self_left h.le] at run
    exact ⟨.left h run,by rw [List.length_cons]; omega⟩
  · split
    · rename_i h
      obtain ⟨run,len⟩ := planned a (b-a) ha (by omega)
      rw [Nat.gcd_sub_self_right h.le] at run
      exact ⟨.right h run,by rw [List.length_cons]; omega⟩
    · have eq : a = b := by omega
      subst b
      rw [Nat.gcd_self]
      exact ⟨.tie _,by simp; omega⟩
termination_by a+b
decreasing_by all_goals omega

def trace (x : Input) := plan x.left x.right

theorem valid (x : Input) : Walk x.left x.right (trace x) 1 ∧ (trace x).length+2 ≤ size x := by
  have h := planned _ _ x.posL x.posR
  rwa [x.reduced.gcd_eq_one] at h

/-- The first question is the only read before this choice. -/
def tied (y x : Input) := decide (ray x.left (y.right-1) = ray x.right (y.left-1))

theorem branch (y x : Input) :
    Walk x.left x.right (if tied y x then trace y else trace x) 1 := by
  by_cases h : x = y
  · subst x; simpa using (valid y).1
  · simpa [tied,test,h] using (valid x).1

def writes (y x : Input) := (size y - 2) + (trace x).length

def special (y x : Input) : Costs :=
  (↑(if tied y x then 1 else (trace x).length+2 : ℕ),↑(2*writes y x),↑(writes y x))

/-- Recount the extensions on the two rays separately, then charge
the interior trace actually selected. A fallback reads before each
extension and once more to stop. -/
theorem totals (y x : Input) :
    let inside := if tied y x then trace y else trace x
    let c := (y.right-1) + (y.left-1) + inside.length
    let r := 1 + (if tied y x then 0 else inside.length+1)
    special y x = (↑r,↑(2*c),↑c) := by
  have hr := y.posR
  have hl := y.posL
  have add : (y.right-1)+(y.left-1) = size y - 2 := by unfold size; omega
  simp only [special, writes, add, tied, decide_eq_true_eq, test]
  split
  · subst x; rfl
  · rw [Nat.add_comm 1, Nat.add_assoc]

def exampleInput : Input := ⟨3,5,by decide,by decide,by decide⟩

theorem example_bill : special exampleInput exampleInput = (1,18,9) := by
  have h : trace exampleInput = [false,true,false] := by
    unfold trace exampleInput
    simp [plan]
  simp only [special, writes, h]
  norm_num [tied, size, exampleInput, ray]

theorem exact_test (y x : Input) :
    (special y x).1 ≤ 1 ↔ x = y := by
  refine (WithTop.coe_le_one (a := if tied y x then 1 else (trace x).length+2)).trans ?_
  simp only [tied,decide_eq_true_eq,test]
  split <;> simp_all

theorem bill (x : Input) : writes x x ≤ 2*(size x-2) := by
  have := (valid x).2
  unfold writes
  omega

abbrev Profile := Input → Costs
abbrev Charges := WithTop ℕ × WithTop ℕ
abbrev Slice := Input → Charges

/-- Keep the write budgets only where every run uses at most one read.
A top value makes no demand at that input. -/
def project (v : Profile) : Slice :=
  fun x => if (v x).1 ≤ 1 then (v x).2 else ⊤

theorem monotone : Monotone project := by
  intro u v le x
  unfold project
  split
  · split
    · exact (le x).2
    · exact le_top
  · rename_i no
    rw [ite_eq_right (fun h => no ((le x).1.trans h))]

def target (x : Input) : Charges := (↑(2*writes x x),↑(writes x x))

theorem point (y x : Input) :
    project (special y) x = if x = y then target y else ⊤ := by
  unfold project
  simp only [exact_test]
  split
  · subst x; rfl
  · rfl

def support (v : Slice) := {x | v x ≠ ⊤}

theorem target_ne (x : Input) : target x ≠ ⊤ := by
  intro h
  exact WithTop.coe_ne_top (a := 2*writes x x) (congrArg Prod.fst h)

theorem singleton (x : Input) : support (project (special x)) = {x} := by
  ext y
  by_cases h : y = x <;> simp [support,point,h,target_ne]

/-- Bounded first instructions need only finitely many labels. For a
fixed setup bound there are finitely many possible one-read domains. -/
def cheap (b : ℕ) (v : Slice) := ∃ x, v x ≤ (↑b,↑b)

def domains (S : Set Slice) (b : ℕ) :=
  {D : Set Input | ∃ v ∈ S, cheap b v ∧ support v = D}

/-- Use a code for the placements, first comparison and mask of
answers followed by no further read. Its meaning can be arbitrary. -/
theorem finite_domains {S : Set Slice} {b : ℕ} {K : Type} [Finite K]
    (possible : K → Input → Set (Fin 3)) (mask : K → Set (Fin 3))
    (code : ∀ v ∈ S, cheap b v → ∃ k, ∀ x, x ∈ support v ↔ possible k x ⊆ mask k) :
    (domains S b).Finite := by
  apply (Set.finite_range (fun k => {x | possible k x ⊆ mask k})).subset
  rintro _ ⟨v,hv,low,rfl⟩
  obtain ⟨k,hk⟩ := code v hv low
  exact ⟨k,Set.ext fun x => (hk x).symm⟩

def nearby (S : Set Slice) (b : ℕ) := ⋃₀ domains S b

theorem local_finite {S : Set Slice} (finite : ∀ v ∈ S, (support v).Finite)
    (codes : ∀ b, (domains S b).Finite) (b : ℕ) : (nearby S b).Finite := by
  apply (codes b).sUnion
  rintro _ ⟨v,hv,_,rfl⟩
  exact finite v hv

theorem bounded_target (x : Input) : target x ≤ (↑(2*writes x x),↑(2*writes x x)) :=
  ⟨le_rfl,WithTop.coe_le_coe.mpr (show writes x x ≤ 2*writes x x by omega)⟩

theorem neighbor {S : Set Slice} {v : Slice} {x : Input} (hv : v ∈ S)
    (le : v x ≤ target x) : support v ⊆ nearby S (2*writes x x) :=
  Set.subset_sUnion_of_mem ⟨v,hv,⟨x,le.trans (bounded_target x)⟩,rfl⟩

theorem hit {v : Slice} {x : Input} (h : v x ≤ target x) : x ∈ support v :=
  fun eq => target_ne x (top_unique (eq ▸ h))

/-- For every k there are k actual input-specific budgets no two
of which can be met by the same competitor. -/
theorem separate {S : Set Slice} (loc : ∀ b, (nearby S b).Finite) (k : ℕ) :
    ∃ t : Finset Input, t.card = k ∧
      ∀ v ∈ S, ∀ x ∈ t, ∀ y ∈ t, v x ≤ target x → v y ≤ target y → x = y := by
  classical
  induction k with
  | zero => exact ⟨∅,by simp,by simp⟩
  | succ k ih =>
    obtain ⟨t,len,ok⟩ := ih
    let bad := ⋃ x ∈ (t : Set Input), nearby S (2*writes x x)
    have small : bad.Finite := t.finite_toSet.biUnion (fun x _ => loc _)
    obtain ⟨z,hz⟩ := (small.union t.finite_toSet).exists_notMem
    obtain ⟨out,fresh⟩ := not_or.mp hz
    refine ⟨insert z t,by rw [Finset.card_insert_of_notMem fresh,len],?_⟩
    intro v hv x hx y hy a b
    have miss (i : Input) (hi : i ∈ t) (le : v i ≤ target i) (yes : v z ≤ target z) : False :=
      out (Set.mem_biUnion hi (neighbor hv le (hit yes)))
    rcases Finset.mem_insert.mp hx with rfl|old
    · rcases Finset.mem_insert.mp hy with eq|more
      · exact eq.symm
      · exact (miss y more b a).elim
    · rcases Finset.mem_insert.mp hy with rfl|more
      · exact (miss x old a b).elim
      · exact ok v hv x old y more a b

/-- A full profile that improves on one of our solvers also has to
pass its one-read test. No finiteness of the full order is presumed. -/
theorem no_finite_cover {S : Set Profile} (avail : ∀ x, special x ∈ S)
    (finite : ∀ p ∈ S, (support (project p)).Finite)
    {U : Set Profile} (sub : U ⊆ S) (fin : U.Finite) :
    ∃ x, special x ∈ S ∧ ∀ p ∈ U, ¬ p ≤ special x := by
  have small := fin.biUnion (fun p hp => finite p (sub hp))
  obtain ⟨x,hx⟩ := small.exists_notMem
  refine ⟨x,avail x,fun p hp le => hx (Set.mem_biUnion hp (hit ?_))⟩
  simpa [point] using monotone le x

/-- If every possible improvement is top outside a fixed finite set,
minimizing on those coordinates suffices even for the infinite family. -/
theorem finite_coordinates {S : Set Slice} {b : ℕ} {v : Slice}
    (loc : (nearby S b).Finite) (hv : v ∈ S) (low : cheap b v) :
    ∃ u ∈ best S, u ≤ v := by
  let D := nearby S b
  let : Finite D := loc
  let keep (z : Slice) : D → Charges := fun x => z x
  let T := {z ∈ S | z ≤ v}
  obtain ⟨_,⟨u,⟨hu,uv⟩,rfl⟩,min⟩ :=
    WellFoundedLT.exists_minimal inferInstance (keep '' T) ⟨keep v,v,⟨hv,le_rfl⟩,rfl⟩
  refine ⟨u,⟨hu,?_⟩,uv⟩
  intro w hw wu x
  have wv := wu.trans uv
  by_cases hx : x ∈ D
  · exact min (show keep w ∈ keep '' T from ⟨w,⟨hw,wv⟩,rfl⟩)
      (fun i => wu i) ⟨x,hx⟩
  · have h : w x = ⊤ := by
      obtain ⟨y,le⟩ := low
      by_contra bad
      exact hx (Set.mem_sUnion.mpr ⟨support w,⟨w,hw,⟨y,(wv y).trans le⟩,rfl⟩,bad⟩)
    rw [h]
    exact le_top

theorem infinite_slice {S : Set Slice}
    (avail : ∀ x, project (special x) ∈ S)
    (loc : ∀ b, (nearby S b).Finite) : (best S).Infinite := by
  intro finite
  let T := {u ∈ best S | ∃ b, cheap b u}
  have fin : T.Finite := finite.subset (fun _ hu => hu.1)
  have small (u) (hu : u ∈ T) : (support u).Finite := by
    obtain ⟨m,b,low⟩ := hu
    exact (loc b).subset (Set.subset_sUnion_of_mem ⟨u,m.1,low,rfl⟩)
  obtain ⟨x,miss⟩ := (fin.biUnion small).exists_notMem
  have low : cheap (2*writes x x) (project (special x)) :=
    ⟨x,by simpa [point] using bounded_target x⟩
  obtain ⟨u,hu,le⟩ := finite_coordinates (loc _) (avail x) low
  have h : u x ≤ target x := by simpa [point] using le x
  exact miss (Set.mem_biUnion (show u ∈ T from
    ⟨hu,_,x,h.trans (bounded_target x)⟩) (hit h))

theorem complete_slice {S : Set Slice} (avail : ∀ x, project (special x) ∈ S)
    (loc : ∀ b, (nearby S b).Finite)
    (bounded : ∀ v ∈ S, v ≠ ⊤ → ∃ b, cheap b v) :
    ∀ v ∈ S, ∃ u ∈ best S, u ≤ v := by
  intro v hv
  by_cases eq : v = ⊤
  · let x := unitArm 0
    have low : cheap (2*writes x x) (project (special x)) :=
      ⟨x,by simpa [point] using bounded_target x⟩
    obtain ⟨u,hu,_⟩ := finite_coordinates (loc _) (avail x) low
    exact ⟨u,hu,by rw [eq]; exact le_top⟩
  · obtain ⟨b,low⟩ := bounded v hv eq
    exact finite_coordinates (loc b) hv low

/-- Full triples at every reduced input through N. -/
def through (N : ℕ) := {x : Input // size x ≤ N}

instance (N : ℕ) : Finite (through N) := by
  let key (x : through N) : Fin (N+1) × Fin (N+1) :=
    (⟨x.val.left,by have h := x.property; unfold size at h; omega⟩,
     ⟨x.val.right,by have h := x.property; unfold size at h; omega⟩)
  have inj : Function.Injective key := by
    rintro ⟨⟨a,b,_,_,_⟩,_⟩ ⟨⟨c,d,_,_,_⟩,_⟩ eq
    have ac : a = c := congrArg (fun z => z.1.val) eq
    have bd : b = d := congrArg (fun z => z.2.val) eq
    subst c; subst d; rfl
  exact Finite.of_injective key inj

def restrict (N : ℕ) (p : Profile) : through N → Costs := fun x => p x.val

theorem cutoff_finite (S : Set Profile) (N : ℕ) :
    (best (restrict N '' S)).Finite :=
  WellQuasiOrderedLE.finite_of_isAntichain (setOfPred_minimal_antichain _)

theorem grows {S : Set Profile} (avail : ∀ x, special x ∈ S)
    (loc : ∀ b, (nearby (project '' S) b).Finite) (k : ℕ) :
    ∃ N, ∀ M ≥ N, k ≤ (best (restrict M '' S)).ncard := by
  classical
  obtain ⟨t,len,sep⟩ := separate loc k
  refine ⟨t.sup size,fun M ge => ?_⟩
  let T := restrict M '' S
  have pick (x : t) : ∃ p ∈ S, restrict M p ∈ best T ∧ project p x ≤ target x := by
    have h : restrict M (special x) ∈ T := ⟨_,avail x,rfl⟩
    obtain ⟨v,le,min⟩ := exists_minimal_le_of_wellFoundedLT (· ∈ T) _ h
    obtain ⟨p,hp,rfl⟩ := min.1
    have bound : size x ≤ M := (Finset.le_sup (f:=size) x.property).trans ge
    have sub : p x ≤ special x x := le ⟨x,bound⟩
    refine ⟨p,hp,min,?_⟩
    have good := (exact_test x x).mpr rfl
    exact (show project p x = (p x).2 from ite_eq_left (sub.1.trans good)).le.trans sub.2
  choose p hp hmin hle using pick
  let key (x : t) : best T := ⟨restrict M (p x),hmin x⟩
  have inj : Function.Injective key := by
    intro x y eq
    have bound : size y ≤ M := (Finset.le_sup (f:=size) y.property).trans ge
    have e : p x y = p y y := congrFun (congrArg Subtype.val eq) ⟨y,bound⟩
    apply Subtype.ext
    apply sep (project (p x)) ⟨_,hp x,rfl⟩ x x.property y y.property (hle x)
    unfold project
    rw [e]
    exact hle y
  let : Finite (best T) := cutoff_finite S M
  have h := Nat.card_le_card_of_injective key inj
  rw [Nat.card_coe_set_eq, Nat.card_eq_fintype_card,Fintype.card_coe,len] at h
  exact h

/-- An elementary question chooses the kind of comparison and three roles.
A slot records the layer, placement group, subject and (for an imposed
decision) question and answer. A blank slot pads a shorter prefix. -/
abbrev Question (b : ℕ) := Bool × Fin (3+b) × Fin (3+b) × Fin (3+b)
abbrev Slot (b : ℕ) :=
  Fin (2*b+1) × Fin (2*b+1) × Fin (3+b) × Option (Question b × Fin 3)
abbrev Prefix (b : ℕ) := (Fin (2*b) → Option (Slot b)) × Question b

/-- After f imposed decisions and c creations, a prefix code determines
the possible first answers. The solver fixes which answers stop before
the next read and the two additional charges on each such branch. -/
structure First (K : ℕ → ℕ → Type) where
  f : ℕ
  c : ℕ
  key : K f c
  stops : Set (Fin 3)
  extraF : Fin 3 → ℕ
  extraC : Fin 3 → ℕ

variable {K : ℕ → ℕ → Type}
abbrev Answers (K : ℕ → ℕ → Type) := ∀ f c, K f c → Input → Set (Fin 3)

open scoped Classical in
def First.result (r : First K) (possible : Answers K) (x : Input) : Charges :=
  let a := possible r.f r.c r.key x
  if a ⊆ r.stops then (↑(r.f + a.toFinset.sup r.extraF),↑(r.c + a.toFinset.sup r.extraC))
  else ⊤

theorem First.domain (r : First K) (possible : Answers K) (x : Input) :
    x ∈ support (r.result possible) ↔ possible r.f r.c r.key x ⊆ r.stops := by
  simp only [support, Set.mem_ofPred_eq, result]
  split
  · rename_i h
    exact iff_of_true (fun e => WithTop.coe_ne_top (congrArg Prod.fst e)) h
  · simp_all

theorem First.setup (r : First K) (possible : Answers K) {b : ℕ}
    (low : cheap b (r.result possible)) : r.f ≤ b ∧ r.c ≤ b := by
  obtain ⟨x,h⟩ := low
  simp only [result] at h
  split at h
  · exact ⟨(Nat.le_add_right _ _).trans (WithTop.coe_le_coe.mp h.1),
           (Nat.le_add_right _ _).trans (WithTop.coe_le_coe.mp h.2)⟩
  · exact (WithTop.not_top_le_coe b h.2).elim

theorem First.bound (r : First K) (possible : Answers K) :
    ∃ b : ℕ, ∀ x ∈ support (r.result possible), r.result possible x ≤ (↑b,↑b) := by
  classical
  refine ⟨max (r.f + Finset.univ.sup r.extraF) (r.c + Finset.univ.sup r.extraC), ?_⟩
  intro x hx
  rw [First.domain] at hx
  simp only [result, ite_eq_left hx]
  exact ⟨WithTop.coe_le_coe.mpr (le_max_of_le_left
    (Nat.add_le_add_left (Finset.sup_mono (Finset.subset_univ _)) _)),
    WithTop.coe_le_coe.mpr (le_max_of_le_right
    (Nat.add_le_add_left (Finset.sup_mono (Finset.subset_univ _)) _))⟩

/-- Section 3.3 for the inputs where one read and b of each other
action suffice. A run there costs at most 1+2*b. -/
def Count (v : Slice) := ∀ (b : ℕ) (t : Finset Input), (∀ x ∈ t, v x ≤ (↑b,↑b)) →
  t.card ≤ 3^(1+2*b) * 5^(1+(2+(1+2*b))*(1+2*b))

theorem finite_support (r : First K) (possible : Answers K) (count : Count (r.result possible)) :
    (support (r.result possible)).Finite := by
  obtain ⟨b,h⟩ := r.bound possible
  by_contra bad
  obtain ⟨t,sub,eq⟩ := Set.Infinite.exists_subset_card_eq bad
    (3^(1+2*b) * 5^(1+(2+(1+2*b))*(1+2*b))+1)
  have bound := count b t (fun x hx => h x (sub hx))
  omega

/-- For geometric solvers, take K f c to be Prefix (max f c).
Any finite encoding of the same information also suffices. -/
theorem frontiers [∀ f c, Finite (K f c)] {S : Set Profile} (avail : ∀ x, special x ∈ S)
    (possible : Answers K)
    (first : ∀ p ∈ S, ∃ r : First K, project p = r.result possible)
    (count : ∀ p ∈ S, Count (project p)) :
    (∀ U ⊆ S, U.Finite → ∃ x, special x ∈ S ∧ ∀ p ∈ U, ¬ p ≤ special x) ∧
    (best (project '' S)).Infinite ∧
    (∀ v ∈ project '' S, ∃ u ∈ best (project '' S), u ≤ v) ∧
    (∀ k : ℕ, ∃ N, ∀ M ≥ N, k ≤ (best (restrict M '' S)).ncard) := by
  have fin (p) (hp : p ∈ S) : (support (project p)).Finite := by
    obtain ⟨r,e⟩ := first p hp
    rw [e]
    exact finite_support r possible (e ▸ count p hp)
  have loc : ∀ b, (nearby (project '' S) b).Finite := by
    apply local_finite
    · rintro _ ⟨p,hp,rfl⟩
      exact fin p hp
    · intro b
      let Key := Σ f c : Fin (b+1), K f c
      apply finite_domains (K := Key × Set (Fin 3))
        (fun k => possible _ _ k.1.2.2) Prod.snd
      rintro _ ⟨p,hp,rfl⟩ low
      obtain ⟨r,e⟩ := first p hp
      rw [e] at low ⊢
      obtain ⟨hf,hc⟩ := r.setup possible low
      exact ⟨(⟨⟨r.f,Nat.lt_succ_of_le hf⟩,⟨r.c,Nat.lt_succ_of_le hc⟩,r.key⟩,r.stops),
        r.domain possible⟩
  have ready (x) : project (special x) ∈ project '' S := ⟨_,avail x,rfl⟩
  refine ⟨fun _ => no_finite_cover avail fin, infinite_slice ready loc,
    complete_slice ready loc ?_, grows avail loc⟩
  rintro _ ⟨p,hp,rfl⟩ ne
  have h : ∃ x, project p x ≠ ⊤ := by
    by_contra! eq
    exact ne (funext eq)
  obtain ⟨x,hx⟩ := h
  obtain ⟨r,e⟩ := first p hp
  rw [e] at hx ⊢
  obtain ⟨b,hb⟩ := r.bound possible
  exact ⟨b,x,hb x hx⟩

/-- For the constructed solvers, the two ray lengths determine the prefix.
The construction uses c = size y - 2 exterior creations. -/
abbrev Rays (_ c : ℕ) := through (c+2)

def rayAnswers : Answers Rays := fun _ _ y x =>
  {if tied y.val x then 0 else if ray x.left (y.val.right-1) < ray x.right (y.val.left-1)
    then 1 else 2}

def rayFirst (y : Input) : First Rays where
  f := 2*(size y-2)
  c := size y-2
  key := ⟨y, by omega⟩
  stops := {0}
  extraF := fun _ => 2*(trace y).length
  extraC := fun _ => (trace y).length

theorem ray_result (y : Input) : project (special y) = (rayFirst y).result rayAnswers := by
  ext x : 1
  rw [point]
  by_cases h : x = y
  · subst x
    have eq : rayAnswers _ _ (rayFirst y).key y = {0} := by
      simp [rayAnswers, rayFirst, tied, test]
    simp only [First.result, eq]
    rw [Set.toFinset_singleton]
    simp [rayFirst, target, writes, Nat.mul_add, rayAnswers, tied, test]
  · have no : ¬ rayAnswers _ _ (rayFirst y).key x ⊆ (rayFirst y).stops := by
      by_cases lt : ray x.left (y.right-1) < ray x.right (y.left-1) <;>
        simp [rayAnswers, rayFirst, tied, test, h, lt]
    simp only [First.result, ite_eq_right no, ite_eq_right h]

theorem ray_count (y : Input) : Count (project (special y)) := by
  intro b t h
  have sub : t ⊆ ({y} : Finset Input) := by
    intro x hx
    have le := h x hx
    rw [point] at le
    split at le
    · simpa using (by assumption : x = y)
    · exact (WithTop.not_top_le_coe b le.2).elim
  apply (Finset.card_le_card sub).trans
  rw [Finset.card_singleton]
  exact Nat.succ_le_of_lt (by positivity)

/-- Apply the same theorem with no hypotheses to the constructed family. -/
theorem constructed :
    let S := Set.range special
    (∀ U ⊆ S, U.Finite → ∃ x, special x ∈ S ∧ ∀ p ∈ U, ¬ p ≤ special x) ∧
    (best (project '' S)).Infinite ∧
    (∀ v ∈ project '' S, ∃ u ∈ best (project '' S), u ≤ v) ∧
    (∀ k : ℕ, ∃ N, ∀ M ≥ N, k ≤ (best (restrict M '' S)).ncard) := by
  apply frontiers (S := Set.range special) (fun x => ⟨x,rfl⟩) rayAnswers
  · rintro _ ⟨y,rfl⟩
    exact ⟨rayFirst y,ray_result y⟩
  · rintro _ ⟨y,rfl⟩
    exact ray_count y

open scoped Classical

/-- Keep all three costs if every run finishes in at most k reads. -/
def clip (k : ℕ) (p : Profile) : Profile :=
  fun x => if (p x).1 ≤ ↑k then p x else ⊤

theorem clip_mono (k : ℕ) : Monotone (clip k) := by
  intro p q pq x
  unfold clip
  split
  · split
    · exact pq x
    · exact le_top
  · rename_i h
    rw [ite_eq_right (fun e => h ((pq x).1.trans e))]

/-- A clipped profile has at most m stopping records. At bounded cost
only finitely many records need to be preserved to reproduce the entry.
Codes are natural numbers. Their notation is immaterial. -/
structure Records (S : Set Profile) (m : ℕ) where
  paths : Profile → Finset ℕ
  bound : ∀ p ∈ S, (paths p).card ≤ m
  finite : ∀ p ∈ S, ∀ x, p x ≠ ⊤ → ∃ b : ℕ, p x ≤ (↑b,↑b,↑b)
  copy : ∀ b : ℕ, ∃ t : Finset ℕ, ∀ p ∈ S, ∀ q ∈ S, ∀ x,
    p x ≤ (↑b,↑b,↑b) → paths p ∩ t ⊆ paths q → p x = q x

/-- Take as many records as possible that recur together infinitely
often. Any finite list of other records is eventually absent along
that subsequence. -/
theorem recurrent {m : ℕ} (s : ℕ → Finset ℕ) (h : ∀ i, (s i).card ≤ m) :
    ∃ I : Set ℕ, I.Infinite ∧ ∀ i ∈ I, ∀ n : ℕ, ∀ t : Finset ℕ,
      ∃ j ∈ I, n < j ∧ s j ∩ t ⊆ s i := by
  let hits (r : Finset ℕ) := {i | r ⊆ s i}
  let sizes := {n : ℕ | ∃ r, (hits r).Infinite ∧ r.card = n}
  have ne : sizes.Nonempty := ⟨0,∅,by simpa [hits] using (Set.infinite_univ : (Set.univ : Set ℕ).Infinite),rfl⟩
  have bd : BddAbove sizes := by
    refine ⟨m,?_⟩
    rintro _ ⟨r,inf,rfl⟩
    obtain ⟨i,hi⟩ := inf.nonempty
    exact (Finset.card_le_card (show r ⊆ s i from hi)).trans (h i)
  have maximum : ∃ a ∈ sizes, ∀ z ∈ sizes, z ≤ a := ⟨sSup sizes,Nat.sSup_mem ne bd,fun _ hz => le_csSup bd hz⟩
  obtain ⟨_,⟨r,inf,rfl⟩,big⟩ := maximum
  refine ⟨hits r,inf,?_⟩
  intro i hi n t
  have rare (z) (hz : z ∈ t \ r) : (hits (insert z r)).Finite := by
    by_contra bad
    have le : (insert z r).card ≤ r.card := big _ ⟨_,bad,rfl⟩
    rw [Finset.card_insert_of_notMem (Finset.mem_sdiff.mp hz).2] at le
    omega
  have small := (t \ r).finite_toSet.biUnion rare
  obtain ⟨j,hj,gt⟩ := (inf.sdiff small).exists_gt n
  refine ⟨j,hj.1,gt,?_⟩
  intro z hz
  obtain ⟨a,b⟩ := Finset.mem_inter.mp hz
  apply (show r ⊆ s i from hi)
  by_contra out
  exact hj.2 (Set.mem_biUnion (show z ∈ (↑(t \ r) : Set ℕ) from
    Finset.mem_sdiff.mpr ⟨b,out⟩) (show j ∈ hits (insert z r) from
      Finset.insert_subset a hj.1))

theorem stable {S : Set Profile} {m : ℕ} (r : Records S m)
    (p : ℕ → Profile) (mem : ∀ i, p i ∈ S) (down : Antitone p) :
    ∃ i, ∀ j ≥ i, p j = p i := by
  obtain ⟨I,inf,back⟩ := recurrent (fun i => r.paths (p i)) (fun i => r.bound _ (mem i))
  obtain ⟨i,hi⟩ := inf.nonempty
  refine ⟨i,fun j ge => le_antisymm (down ge) ?_⟩
  intro x
  by_cases top : p j x = ⊤
  · rw [top]; exact le_top
  obtain ⟨b,hb⟩ := r.finite _ (mem j) x top
  obtain ⟨t,copy⟩ := r.copy b
  obtain ⟨v,_,gt,sub⟩ := back i hi j t
  have le := down gt.le x
  rw [← copy _ (mem v) _ (mem i) x (le.trans hb) sub]
  exact le

theorem cap_minimal {S : Set Profile} {m : ℕ} (r : Records S m)
    {p : Profile} (hp : p ∈ S) : ∃ q ∈ best S, q ≤ p := by
  have wf : WellFounded ((· < ·) : S → S → Prop) := by
    rw [wellFounded_iff_isEmpty_descending_chain]
    constructor
    rintro ⟨f,strict⟩
    have anti := strictAnti_nat_of_succ_lt strict
    obtain ⟨i,e⟩ := stable r (fun i => f i) (fun i => (f i).property)
      (fun _ _ le => anti.antitone le)
    exact (strict i).ne (Subtype.ext (e (i+1) (by omega)))
  let : WellFoundedLT S := wf
  obtain ⟨q,le,hq⟩ := exists_minimal_le_of_wellFoundedLT (fun _ : S => True) ⟨p,hp⟩ trivial
  refine ⟨q,⟨q.property,?_⟩,le⟩
  intro x hx lx
  exact show q ≤ (⟨x,hx⟩ : S) from hq.2 trivial (show (⟨x,hx⟩ : S) ≤ q from lx)

theorem project_clip {k : ℕ} (pos : 0 < k) (p : Profile) :
    project (clip k p) = project p := by
  ext x : 1
  have le : (1 : WithTop ℕ) ≤ ↑k := WithTop.coe_le_coe.mpr pos
  unfold project clip
  split
  · rfl
  · rename_i gt
    simp [show ¬ (p x).1 ≤ 1 from fun h => gt (h.trans le)]

theorem cap_infinite {S : Set Profile} {k m : ℕ} (pos : 0 < k)
    (avail : ∀ x, special x ∈ S) (finite : ∀ p ∈ S, (support (project p)).Finite)
    (r : Records (clip k '' S) m) : (best (clip k '' S)).Infinite := by
  intro small
  have fin (p) (hp : p ∈ best (clip k '' S)) : (support (project p)).Finite := by
    obtain ⟨q,hq,rfl⟩ := hp.1
    rw [project_clip pos]
    exact finite q hq
  obtain ⟨x,miss⟩ := (small.biUnion fin).exists_notMem
  obtain ⟨p,hp,le⟩ := cap_minimal r (show clip k (special x) ∈ clip k '' S from ⟨_,avail x,rfl⟩)
  apply miss
  apply Set.mem_biUnion hp
  exact hit (by simpa [project_clip pos,point] using monotone le x)

/-- Later improvements cannot touch even a single entry with at most k reads,
including newly attained entries. -/
theorem escape {S : Set Profile} (records : ∀ k, Records (clip k '' S) (3^k))
    (p : ℕ → Profile) (mem : ∀ i, p i ∈ S) (down : Antitone p) (k : ℕ) :
    ∃ i, ∀ j ≥ i, ∀ x, (p j x).1 ≤ ↑k → p j x = p i x := by
  obtain ⟨i,h⟩ := stable (records k) (fun i => clip k (p i)) (fun i => ⟨_,mem i,rfl⟩)
    (fun _ _ le => clip_mono k (down le))
  refine ⟨i,?_⟩
  intro j hj x hx
  have eq := congrFun (h j hj) x
  unfold clip at eq
  rw [ite_eq_left hx] at eq
  split at eq
  · exact eq
  · rw [eq] at hx
    exact (WithTop.not_top_le_coe k hx).elim

/-- For the constructed family, a single code for the target determines
every stopping record. A bounded entry limits the target's size. -/
def label (x : Input) := Nat.pair x.left x.right

theorem label_inj : Function.Injective label := by
  rintro ⟨a,b,_,_,_⟩ ⟨c,d,_,_,_⟩ h
  have eq : (a,b) = (c,d) := by simpa [label] using congrArg Nat.unpair h
  cases eq
  rfl

def rayRecords (k : ℕ) : Records (clip k '' Set.range special) (3^k) := by
  let S := clip k '' Set.range special
  have pick : ∀ p : S, ∃ x, p.val = clip k (special x) := by
    rintro ⟨_,_,⟨x,rfl⟩,rfl⟩
    exact ⟨x,rfl⟩
  choose key eq using pick
  let get (p : Profile) := if h : p ∈ S then key ⟨p,h⟩ else unitArm 0
  have same (p) (h : p ∈ S) : p = clip k (special (get p)) := by
    unfold get
    rw [dite_eq_left h]
    exact eq ⟨p,h⟩
  refine ⟨fun p => {label (get p)},fun _ _ => by
    rw [Finset.card_singleton]; exact Nat.one_le_pow _ _ (by decide),?_,?_⟩
  · intro p hp x
    rw [same p hp]
    unfold clip
    split
    · intro _
      refine ⟨max ((trace x).length+2) (2 * writes (get p) x),?_,?_,?_⟩
      · exact WithTop.coe_le_coe.mpr (show (if tied (get p) x then 1 else (trace x).length+2) ≤
          max ((trace x).length+2) (2 * writes (get p) x) by split <;> omega)
      · exact WithTop.coe_le_coe.mpr (le_max_right ..)
      · exact WithTop.coe_le_coe.mpr (show writes (get p) x ≤
          max ((trace x).length+2) (2 * writes (get p) x) by omega)
    · simp
  · intro b
    let := Fintype.ofFinite (through (b+2))
    refine ⟨Finset.univ.image (fun i : through (b+2) => label i.val),?_⟩
    intro p hp q hq x low sub
    have bd : size (get p) ≤ b+2 := by
      rw [same p hp] at low
      unfold clip at low
      split at low
      · have le : writes (get p) x ≤ b := WithTop.coe_le_coe.mp low.2.2
        unfold writes at le
        omega
      · exact (WithTop.not_top_le_coe b low.1).elim
    have e : label (get p) ∈ ({label (get q)} : Finset ℕ) := sub
      (Finset.mem_inter.mpr ⟨by simp,Finset.mem_image.mpr ⟨⟨get p,bd⟩,Finset.mem_univ _,rfl⟩⟩)
    have g := label_inj (Finset.mem_singleton.mp e)
    exact congrFun ((same p hp).trans (by rw [g, ← same q hq])) x

theorem all_caps (k : ℕ) (pos : 0 < k) :
    (best (clip k '' Set.range special)).Infinite ∧
    ∀ p ∈ clip k '' Set.range special, ∃ q ∈ best (clip k '' Set.range special), q ≤ p := by
  refine ⟨cap_infinite pos (fun x => ⟨x,rfl⟩) ?_ (rayRecords k),fun _ => cap_minimal (rayRecords k)⟩
  rintro _ ⟨x,rfl⟩
  rw [singleton]
  exact Set.finite_singleton _

open InformationTheory

abbrev History := List (Fin 3)

/-- Share the weight of each terminating read history among the inputs
using it. The geometry gives the bound on the size of that fiber. -/
theorem shared (s : Finset Input) (h : Input → History)
    (free : IsPrefixFree (↑(s.image h) : Set History))
    (limit : History → ℕ)
    (count : ∀ a ∈ s.image h, (s.filter fun x => h x = a).card ≤ limit a)
    (weight : Input → ℝ)
    (cost : ∀ x ∈ s, weight x ≤ (1/3:ℝ)^(h x).length / limit (h x)) :
    ∑ x ∈ s, weight x ≤ 1 := by
  have maps : ∀ x ∈ s, h x ∈ s.image h := fun x hx => Finset.mem_image_of_mem _ hx
  rw [← Finset.sum_fiberwise_of_maps_to maps weight]
  refine le_trans (Finset.sum_le_sum ?_) free.finsetSum_one_div_card_pow_length_le_one
  intro a ha
  let t := s.filter fun x => h x = a
  let w := (1/3:ℝ)^a.length
  have le (x) (hx : x ∈ t) : weight x ≤ w / limit a := by
    obtain ⟨mem,eq⟩ := Finset.mem_filter.mp hx
    simpa [eq,w] using cost x mem
  apply (Finset.sum_le_card_nsmul t weight _ le).trans
  have pos : 0 < (limit a : ℝ) := by
    obtain ⟨x,hx,rfl⟩ := Finset.mem_image.mp ha
    have mem : x ∈ s.filter (fun z => h z = h x) := Finset.mem_filter.mpr ⟨hx,rfl⟩
    exact_mod_cast (Finset.card_pos.mpr ⟨x,mem⟩).trans_le (count _ ha)
  rw [nsmul_eq_mul, ← mul_div_assoc, div_le_iff₀ pos, Fintype.card_fin]
  norm_num
  rw [mul_comm]
  exact mul_le_mul_of_nonneg_left (by exact_mod_cast count a ha) (by positivity)

def volume (f c : ℕ) := 5^(1+(2+c)*(c+f))

theorem volume_mono {f c f' c' : ℕ} (hf : f ≤ f') (hc : c ≤ c') :
    volume f c ≤ volume f' c' := by
  unfold volume
  gcongr

/-- The prefix through the last read for a given history needs only
the indicated f and c. Reported budgets may be higher, and may vary
even among inputs with the same selected history. -/
theorem joint (s : Finset Input) (h : Input → History)
    (free : IsPrefixFree (↑(s.image h) : Set History))
    (f c : History → ℕ) (R F C : Input → ℕ)
    (count : ∀ a ∈ s.image h, (s.filter fun x => h x = a).card ≤ volume (f a) (c a))
    (bill : ∀ x ∈ s, (h x).length ≤ R x ∧ f (h x) ≤ F x ∧ c (h x) ≤ C x) :
    ∑ x ∈ s, (1/3:ℝ)^R x / volume (F x) (C x) ≤ 1 := by
  apply shared s h free _ count
  intro x hx
  obtain ⟨hr,hf,hc⟩ := bill x hx
  refine div_le_div₀ (by positivity) (pow_le_pow_of_le_one (by norm_num : (0:ℝ) ≤ 1/3) (by norm_num) hr)
    (by unfold volume; positivity) ?_
  exact_mod_cast volume_mono hf hc

/-- A one-read run with a straight prefix forces expenditure on every
other input, even when its own suffix is expensive. -/
theorem common_floor (y : Input) (f c : ℕ)
    (rank : size y ≤ 3^(1+f)) (R F C : Input → ℕ)
    (paid : ∀ x, f ≤ F x ∧ c ≤ C x ∧ 1 ≤ R x) (x : Input) :
    Nat.clog 3 (size y) - 1 ≤ F x ∧ Nat.clog 3 (size y) + c ≤ R x + F x + C x := by
  have h := (Nat.clog_le_iff_le_pow (by decide : 1 < 3)).mpr rank
  obtain ⟨a,b,d⟩ := paid x
  omega

/-- Midpoint instructions in units of a single arm. At level k the
fraction is m / 2^k. A low step halves the previous fraction and
a high step averages it with one. The last index counts placements. -/
inductive Probe : ℕ → ℕ → ℕ → Prop where
  | center (k) : Probe (k+1) (2^k) 1
  | low {k m j} : Probe k m j → Probe (k+1) m (j+1)
  | high {k m j} : Probe k m j → Probe (k+1) (m+2^k) (j+1)

theorem probe_exists (k m : ℕ) (pos : 0 < m) (lt : m < 2^k) :
    ∃ j ≤ k, Probe k m j := by
  induction k generalizing m with
  | zero => simp at lt; omega
  | succ k ih =>
    rw [pow_succ] at lt
    rcases lt_trichotomy m (2^k) with h|h|h
    · obtain ⟨j,le,e⟩ := ih m pos h
      exact ⟨_,Nat.succ_le_succ le,.low e⟩
    · exact ⟨1,by omega,h ▸ .center k⟩
    · obtain ⟨j,le,e⟩ := ih (m-2^k) (by omega) (by omega)
      exact ⟨j+1,by omega,by simpa [Nat.sub_add_cancel h.le] using Probe.high e⟩

/-- Each midpoint has a new reduced denominator, so it is vacant. -/
theorem probe_reduced {k m j : ℕ} (h : Probe k m j) :
    0 < m ∧ m < 2^k ∧ ∃ u, Odd u ∧ m * 2^j = u * 2^k := by
  induction h with
  | center k =>
    rw [pow_succ]
    exact ⟨by positivity,by have : 0 < 2^k := Nat.two_pow_pos k; omega,1,by decide,by ring⟩
  | @low k m j _ ih =>
    obtain ⟨p,lt,u,o,e⟩ := ih
    rw [pow_succ]
    exact ⟨p,by omega,u,o,by rw [pow_succ,← mul_assoc,e,mul_assoc]⟩
  | @high k m j _ ih =>
    obtain ⟨p,lt,u,o,e⟩ := ih
    have jp : 0 < j := by
      by_contra! le
      rw [show j = 0 by omega,pow_zero,mul_one] at e
      have up : 0 < u := Nat.pos_of_ne_zero (by intro z; simp [z] at o)
      have := Nat.le_mul_of_pos_left (2^k) up
      omega
    rw [pow_succ]
    refine ⟨by omega,by omega,u+2^j,o.add_even (even_two.pow_of_ne_zero jp.ne'),?_⟩
    rw [pow_succ]
    nlinarith only [e]

theorem probe_test (y x : Input) (k : ℕ) :
    (y.right * x.left : ℝ) / 2^k = (y.left * x.right : ℝ) / 2^k ↔ x = y := by
  have pos := y.posR
  have pos' := y.posL
  rw [div_left_inj₀ (by positivity : (2:ℝ)^k ≠ 0), ← test y x]
  unfold ray
  rw [Nat.cast_sub (by omega : 1 ≤ y.right),Nat.cast_sub (by omega : 1 ≤ y.left)]
  simp only [Nat.cast_one,sub_add_cancel]
  norm_cast

theorem probe_budget (y : Input) :
    let k := Nat.clog 2 (size y)
    ∃ i j, Probe k y.right i ∧ Probe k y.left j ∧
      2*(i+j) ≤ 4*k ∧ min i 2 + min j 2 ≤ 4 := by
  have le := Nat.le_pow_clog (by decide : 1 < 2) (size y)
  have l : y.left < size y := Nat.lt_add_of_pos_right y.posR
  have r : y.right < size y := Nat.lt_add_of_pos_left y.posL
  obtain ⟨i,hi,a⟩ := probe_exists _ _ y.posR (r.trans_le le)
  obtain ⟨j,hj,b⟩ := probe_exists _ _ y.posL (l.trans_le le)
  exact ⟨i,j,a,b,by omega,by omega⟩

/-- Each of q elementary decisions uses at most three positions.
Unused slots are blank. Only ties give equations. -/
abbrev Equations (q : ℕ) := Fin q → Option (Question (3*q))

def variableCount (q : ℕ) := 1 + (1+3*q)*(3*q)

/-- The locally constant values lemma of the bounds paper is applied
to each system separately. The union is independent of all algorithms. -/
theorem universal_limit (q : ℕ) (values : Equations q → Set Input)
    (count : ∀ e, ∀ s : Finset Input, (↑s : Set Input) ⊆ values e →
      s.card ≤ 5 ^ variableCount q) :
    ∃ N, ∀ e x, x ∈ values e → size x ≤ N := by
  have fin (e) : (values e).Finite := by
    by_contra bad
    obtain ⟨s,sub,eq⟩ := Set.Infinite.exists_subset_card_eq bad (5^variableCount q+1)
    have := count e s sub
    omega
  obtain ⟨n,bd⟩ := ((Set.finite_iUnion fin).image size).bddAbove
  exact ⟨n,fun e x hx => bd (Set.mem_image_of_mem size (Set.mem_iUnion.mpr ⟨e,hx⟩))⟩

/-- A first read that can terminate after b or fewer imposed decisions
has a witness among the bounded systems. Thus at sufficiently large
targets every input pays more than b imposed decisions. -/
theorem setup_unbounded {S : Set Profile} (b : ℕ)
    (values : Equations (b+1) → Set Input)
    (count : ∀ e, ∀ t : Finset Input, (↑t : Set Input) ⊆ values e →
      t.card ≤ 5 ^ variableCount (b+1))
    (witness : ∀ p ∈ S, ∀ x y, (p x).2.1 ≤ ↑b → (p y).1 ≤ 1 → ∃ e, y ∈ values e) :
    ∃ N, ∀ p ∈ S, ∀ y, (p y).1 ≤ 1 → N < size y → ∀ x, ↑b < (p x).2.1 := by
  obtain ⟨n,bd⟩ := universal_limit _ values count
  refine ⟨n,?_⟩
  intro p hp y hy gt x
  by_contra! le
  obtain ⟨e,h⟩ := witness p hp x y le hy
  exact (not_le.mpr gt) (bd e y h)

end ReasonGCD.Profiles
