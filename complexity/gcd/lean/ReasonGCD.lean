import ReasonBounds
import ReasonSpace.DecisionsPaper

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
