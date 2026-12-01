import RelationalCrypto.Observer.Bisection
import RelationalSpace.Finite.RulerGrid
import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Algebra.Order.Archimedean.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity

/-! The tolerance in §4.4 is supplied by creating two endpoints. The ordered
coordinate calculations below interpret interval localization on the represented
line. A midpoint query returns which closed half contains the target. -/

open RelationalSpace

namespace RelationalCrypto.Bisection

variable {K : Type*} [Field K] [LinearOrder K] [IsStrictOrderedRing K]

def half (left : K → Bool) (I : K × K) : K × K :=
  let mid := (I.1 + I.2) / 2
  if left mid then (I.1, mid) else (mid, I.2)

def bracket (left : K → Bool) (I : K × K) : ℕ → K × K
  | 0 => I
  | n+1 => half left (bracket left I n)

theorem width (left : K → Bool) (I : K × K) (n : ℕ) :
    (bracket left I n).2 - (bracket left I n).1 = (I.2 - I.1) / 2^n := by
  induction n with
  | zero => simp [bracket]
  | succ n ih =>
    have step (J : K × K) : (half left J).2 - (half left J).1 = (J.2 - J.1)/2 := by
      simp only [half]
      split <;> dsimp <;> ring
    rw [bracket, step, ih, pow_succ, div_div]

omit [IsStrictOrderedRing K] in
theorem contains (left : K → Bool) {x : K} (correct : ∀ m, left m = true ↔ x ≤ m)
    (I : K × K) (start : I.1 ≤ x ∧ x ≤ I.2) (n : ℕ) :
    (bracket left I n).1 ≤ x ∧ x ≤ (bracket left I n).2 := by
  induction n with
  | zero => exact start
  | succ n ih =>
    simp only [bracket, half]
    split
    next h => exact ⟨ih.1, (correct _).mp h⟩
    next h => exact ⟨(lt_of_not_ge (fun le => h ((correct _).mpr le))).le, ih.2⟩

/-- In the identity example the first trisection point stays strictly inside
every bracket. Equality to that point never becomes constant on a bracket. -/
theorem trisection_stays_inside (n : ℕ) :
    let x : ℚ := 1/3
    let I := bracket (fun m => decide (x ≤ m)) (0,1) n
    I.1 < x ∧ x < I.2 := by
  let x : ℚ := 1/3
  let intervals := bracket (fun m => decide (x ≤ m)) (0,1)
  let shape (I : ℚ × ℚ) := I.1 < I.2 ∧
    (3*x = 2*I.1 + I.2 ∨ 3*x = I.1 + 2*I.2)
  have step (I : ℚ × ℚ) (before : shape I) : shape (half (fun m => decide (x ≤ m)) I) := by
    obtain ⟨a,b⟩ := I
    obtain ⟨increasing, ratio⟩ := before
    change a < b at increasing
    change 3*x = 2*a+b ∨ 3*x = a+2*b at ratio
    by_cases h : x ≤ (a+b)/2 <;> simp [half, h]
    · change a < (a+b)/2 ∧ _
      refine ⟨by linarith only [increasing], Or.inr ?_⟩
      change 3*x = a+2*((a+b)/2)
      rcases ratio with eq|eq
      · exact eq.trans (by ring)
      · exfalso
        linarith only [eq, increasing, (le_div_iff₀ (by norm_num : (0:ℚ) < 2)).mp h]
    · change (a+b)/2 < b ∧ _
      refine ⟨by linarith only [increasing], Or.inl ?_⟩
      change 3*x = 2*((a+b)/2)+b
      rcases ratio with eq|eq
      · exfalso
        linarith only [eq, increasing, (div_lt_iff₀ (by norm_num : (0:ℚ) < 2)).mp (lt_of_not_ge h)]
      · exact eq.trans (by ring)
  have invariant (j : ℕ) : shape (intervals j) := by
    induction j with
    | zero => norm_num [shape,intervals,bracket,x]
    | succ j ih => exact step (intervals j) ih
  change (intervals n).1 < x ∧ x < (intervals n).2
  obtain ⟨increasing, h|h⟩ := invariant n <;> constructor <;> linarith

omit [Field K] [IsStrictOrderedRing K] in
theorem increasing_query {T : K → K} (h : StrictMono T) (x m : K) :
    decide (T x ≤ T m) = true ↔ x ≤ m := by simp [h.le_iff_le]

omit [Field K] [IsStrictOrderedRing K] in
theorem decreasing_query {T : K → K} (h : StrictAnti T) (x m : K) :
    decide (T m ≤ T x) = true ↔ x ≤ m := by simp [h.le_iff_ge]

/-- Doubling a nonzero starting displacement eventually brackets either side
of the origin, including on an unbounded line. -/
theorem doubling_brackets [Archimedean K] (o x : K) {step : K} (hs : 0 < step) :
    ∃ n : ℕ, o - 2^n * step ≤ x ∧ x ≤ o + 2^n * step := by
  obtain ⟨n,hn⟩ := pow_unbounded_of_one_lt (|x-o| / step) (by norm_num : (1:K) < 2)
  have bound := (div_lt_iff₀ hs).mp hn
  exact ⟨n, by linarith [neg_abs_le (x-o)], by linarith [le_abs_self (x-o)]⟩

/-- One query per halving. W / 2ⁿ < δ is sufficient even when no query ever
hits the target. The positivity of the tolerance follows from its endpoints. -/
theorem localize [Archimedean K] (left : K → Bool) {x : K}
    (correct : ∀ m, left m = true ↔ x ≤ m) (I : K × K) (start : I.1 ≤ x ∧ x ≤ I.2)
    {u v : K} (endpoints : u ≠ v) :
    ∃ n : ℕ, (bracket left I n).1 ≤ x ∧ x ≤ (bracket left I n).2 ∧
      (bracket left I n).2 - (bracket left I n).1 < |u-v| := by
  have pos : 0 < |u-v| := abs_pos.mpr (sub_ne_zero.mpr endpoints)
  obtain ⟨n,hn⟩ := pow_unbounded_of_one_lt ((I.2 - I.1)/|u-v|) (by norm_num : (1:K) < 2)
  obtain ⟨lo,hi⟩ := contains left correct I start n
  refine ⟨n,lo,hi,?_⟩
  rw [width, div_lt_iff₀ (by positivity)]
  simpa [mul_comm] using (div_lt_iff₀ pos).mp hn

end RelationalCrypto.Bisection

/-! ## Interpretation of the observer's executable procedure -/

namespace RelationalCrypto.Bisection
open Ruler
variable {M : Type*}

def Bracket.coords (b : Bracket M) := (b.grid.value b.lo, b.grid.value b.hi)
def Bracket.tolerance (b : Bracket M) := |b.grid.value b.tolStart - b.grid.value b.tolEnd|

theorem Bracket.small_iff (b : Bracket M) :
    b.small = true ↔ |b.coords.1 - b.coords.2| < b.tolerance :=
  b.grid.less_iff _ _

/-- Both labels are created by this call, at the specified positive grid separation. -/
theorem withFreshTolerance_spec (g : Grid M) (lo hi : g.Point) (tail : List M) (h : g.Valid) :
    let b := withFreshTolerance g lo hi tail
    b.grid.Valid ∧ b.tolStart ≠ b.tolEnd ∧ b.coords = (g.value lo, g.value hi) ∧
      b.tolerance = (g.mark :: tail).length / (g.scale.length : ℚ) := by
  let start := g.mark :: collectAddresses g.steps g.address
  let first := g.fresh start
  let last := first.grid.fresh (start ++ (g.mark :: tail))
  have bound (p : g.Point) : (g.address p).length < start.length :=
    Nat.lt_succ_of_le (address_bound g.steps g.address p)
  have firstValid := g.fresh_valid start h (fun p => (bound p).ne)
  have lastValid : last.grid.Valid := by
    apply first.grid.fresh_valid _ firstValid
    intro p
    change Option g.Point at p
    cases p with
    | none => change start.length ≠ (start ++ (g.mark :: tail)).length; simp
    | some p =>
      change (g.address p).length ≠ (start ++ (g.mark :: tail)).length
      simp only [List.length_append, List.length_cons]
      have := bound p
      omega
  refine ⟨lastValid, Option.some_ne_none _, rfl, ?_⟩
  change |(start.length - (g.originAddress.length : ℚ)) / g.scale.length -
    ((start ++ (g.mark :: tail)).length - (g.originAddress.length : ℚ)) / g.scale.length| = _
  rw [← sub_div, sub_sub_sub_cancel_right, abs_div, abs_of_pos g.scale_pos, List.length_append, Nat.cast_add]
  simp only [List.length_cons, Nat.cast_add, Nat.cast_one, sub_add_cancel_left, abs_neg,
    abs_of_nonneg (by positivity : (0 : ℚ) ≤ tail.length + 1)]

/-- A midpoint query selects a side by comparing its image with the target image.
The real coordinate describes the target only in this correctness specification. -/
def AnswersFor (ask : Query M) (x : ℝ) : Prop :=
  ∀ (g : Grid M) (p : g.Point), ask g p = true ↔ x ≤ (g.value p : ℝ)

theorem Reading.hit_iff {T : ℝ → ℝ} (inj : Function.Injective T) {trial x : ℝ}
    (r : Reading M) (v : r.grid.Valid) (im : (r.grid.value r.image : ℝ) = T trial)
    (target : (r.grid.value r.target : ℝ) = T x) : r.hit = true ↔ trial = x := by
  rw [Reading.hit, decide_eq_true_eq, ← v.eq_iff, ← inj.eq_iff, ← im, ← target]
  exact_mod_cast Iff.rfl

/-- Two ordered, distinct known inputs determine the direction. Comparing the
returned and target image handles then implements the side test at any queried point. -/
theorem chosenQuery_correct {T : ℝ → ℝ} (order : StrictMono T ∨ StrictAnti T)
    {x a b : ℝ} (ab : a < b) (known : Grid M) (first second : known.Point)
    (firstImage : (known.value first : ℝ) = T a) (secondImage : (known.value second : ℝ) = T b)
    (oracle : (g : Grid M) → g.Point → Reading M)
    (images : ∀ g p, let r := oracle g p
      (r.grid.value r.image : ℝ) = T (g.value p) ∧ (r.grid.value r.target : ℝ) = T x) :
    AnswersFor (chosenQuery (known.atMost first second) oracle) x := by
  intro g p
  obtain ⟨im, target⟩ := images g p
  have dir : known.atMost first second = true ↔ T a ≤ T b := by
    rw [known.atMost_iff, ← firstImage, ← secondImage]
    exact_mod_cast Iff.rfl
  rcases order with inc | dec
  · have d := dir.mpr (inc ab).le
    simp only [chosenQuery, d, ite_true, Grid.atMost_iff]
    rw [← inc.le_iff_le, ← target, ← im]
    exact_mod_cast Iff.rfl
  · have d := Bool.eq_false_iff.mpr (fun h => (dec ab).not_ge (dir.mp h))
    simp only [chosenQuery, d, Bool.false_eq_true, ite_false, Grid.atMost_iff]
    rw [← dec.le_iff_ge, ← target, ← im]
    exact_mod_cast Iff.rfl

private noncomputable def side (x : ℝ) (m : ℚ) := decide (x ≤ (m : ℝ))

theorem narrow_spec (ask : Query M) {x : ℝ} (correct : AnswersFor ask x)
    (b : Bracket M) (h : b.grid.Valid) :
    let next := b.narrow ask
    next.grid.Valid ∧ next.coords = half (side x) b.coords ∧ next.tolerance = b.tolerance := by
  let m := b.grid.midpoint b.lo b.hi
  obtain ⟨valid, old, mid⟩ := b.grid.midpoint_spec b.lo b.hi h
  have ans : ask m.grid m.point = side x ((b.coords.1 + b.coords.2) / 2) := by
    apply Bool.eq_iff_iff.mpr
    rw [correct, side, decide_eq_true_eq, mid]
    rfl
  refine ⟨valid, ?_, ?_⟩
  · change ask (b.grid.midpoint b.lo b.hi).grid (b.grid.midpoint b.lo b.hi).point =
        side x ((b.grid.value b.lo + b.grid.value b.hi) / 2) at ans
    cases yes : ask (b.grid.midpoint b.lo b.hi).grid (b.grid.midpoint b.lo b.hi).point <;>
      simp [Bracket.coords, Bracket.narrow, Bracket.chooseHalf, half, yes, ans.symm.trans yes, old, mid]
  · unfold Bracket.tolerance Bracket.narrow Bracket.chooseHalf
    dsimp only
    rw [old, old]

private theorem bracket_half (left : ℚ → Bool) (I : ℚ × ℚ) (n : ℕ) :
    bracket left (half left I) n = bracket left I (n+1) := by
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg (half left) ih

private theorem abs_width (left : ℚ → Bool) (I : ℚ × ℚ) (n : ℕ) :
    |(bracket left I n).1 - (bracket left I n).2| = |I.1 - I.2| / 2^n := by
  rw [abs_sub_comm, width, abs_div, abs_of_pos (by positivity : (0 : ℚ) < 2^n), abs_sub_comm]

private theorem cast_bracket (x : ℝ) (I : ℚ × ℚ) (n : ℕ) :
    let J := bracket (side x) I n
    ((J.1 : ℝ), (J.2 : ℝ)) = bracket (fun m => decide (x ≤ m)) ((I.1 : ℝ), (I.2 : ℝ)) n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change (_, _) = half _ _
    rw [← ih]
    simp only [bracket, half, side, Rat.cast_div, Rat.cast_add, Rat.cast_ofNat]
    split <;> simp_all

private theorem bisect_bound (ask : Query M) {x : ℝ} (correct : AnswersFor ask x)
    (small : Bracket M → Bool) (δ : Bracket M → ℝ)
    (test : ∀ b, b.grid.Valid → (small b = true ↔ (|b.coords.1 - b.coords.2| : ℚ) < δ b))
    (stable : ∀ b, b.grid.Valid → δ (b.narrow ask) = δ b)
    (b : Bracket M) (valid : b.grid.Valid) (n : ℕ)
    (enough : ((|b.coords.1 - b.coords.2| : ℚ) : ℝ) / 2^n < δ b) :
    ∃ out log, bisectUntil ask small b = some (out, log) ∧ log.length ≤ n ∧
      out.grid.Valid ∧ out.coords = bracket (side x) b.coords log.length ∧
      small out = true ∧ δ out = δ b := by
  induction n generalizing b with
  | zero =>
    have yes := (test b valid).mpr (by simpa using enough)
    exact ⟨b, [], by rw [bisectUntil.eq_1]; simp [yes], by simp, valid, rfl, yes, rfl⟩
  | succ n ih =>
    by_cases yes : small b = true
    · exact ⟨b, [], by rw [bisectUntil.eq_1]; simp [yes], by simp, valid, rfl, yes, rfl⟩
    · obtain ⟨v, pos, _⟩ := narrow_spec ask correct b valid
      have next : ((|(b.narrow ask).coords.1 - (b.narrow ask).coords.2| : ℚ) : ℝ) / 2^n <
          δ (b.narrow ask) := by
        rw [pos, stable b valid]
        change ((|(bracket (side x) b.coords 1).1 - (bracket (side x) b.coords 1).2| : ℚ) : ℝ) / _ < _
        rw [abs_width, pow_one, Rat.cast_div, Rat.cast_ofNat, div_div, ← pow_succ']
        exact enough
      obtain ⟨out, log, ran, bound, vo, eq, stop, tol⟩ := ih (b.narrow ask) v next
      refine ⟨out, b.grid.mark :: log, ?_, Nat.succ_le_succ bound, vo, ?_, stop,
        tol.trans (stable b valid)⟩
      · rw [bisectUntil.eq_1]; simp [yes, ran]
      · rw [eq, pos, bracket_half, List.length_cons]

/-- Interpretation theorem for any positive, persistent tolerance. Its size may
be incommensurable with the starting interval. The observer only reads the test.
The number of midpoint queries is the least exponent giving strict localization. -/
theorem bisect_localizes (ask : Query M) {x : ℝ} (correct : AnswersFor ask x)
    (small : Bracket M → Bool) (δ : Bracket M → ℝ)
    (test : ∀ b, b.grid.Valid → (small b = true ↔ (|b.coords.1 - b.coords.2| : ℚ) < δ b))
    (stable : ∀ b, b.grid.Valid → δ (b.narrow ask) = δ b)
    (b : Bracket M) (valid : b.grid.Valid) (positive : 0 < δ b)
    (start : (b.coords.1 : ℝ) ≤ x ∧ x ≤ (b.coords.2 : ℝ)) :
    ∃ out log, bisectUntil ask small b = some (out,log) ∧ out.grid.Valid ∧
      (out.coords.1 : ℝ) ≤ x ∧ x ≤ (out.coords.2 : ℝ) ∧ small out = true ∧
      ((|out.coords.1 - out.coords.2| : ℚ) : ℝ) < δ b ∧
      |out.coords.1 - out.coords.2| = |b.coords.1 - b.coords.2| / 2^log.length ∧
      ∀ k : ℕ, ((|b.coords.1 - b.coords.2| : ℚ) : ℝ) / 2^k < δ b → log.length ≤ k := by
  let w : ℝ := (|b.coords.1 - b.coords.2| : ℚ)
  obtain ⟨n, power⟩ := pow_unbounded_of_one_lt (w / δ b) (by norm_num : (1:ℝ) < 2)
  have enough : w / 2^n < δ b := (div_lt_iff₀ (by positivity)).mpr
    (by simpa [mul_comm] using (div_lt_iff₀ positive).mp power)
  have bounded := bisect_bound ask correct small δ test stable b valid
  obtain ⟨out, log, ran, _, vo, pos, stop, tol⟩ := bounded n enough
  have cx := contains (fun m : ℝ => decide (x ≤ m)) (by simp)
    ((b.coords.1 : ℝ), (b.coords.2 : ℝ)) start log.length
  rw [← cast_bracket x b.coords log.length] at cx
  change ((bracket (side x) b.coords log.length).1 : ℝ) ≤ x ∧
    x ≤ ((bracket (side x) b.coords log.length).2 : ℝ) at cx
  rw [← pos] at cx
  refine ⟨out, log, ran, vo, cx.1, cx.2, stop, ((test out vo).mp stop).trans_eq tol, ?_, ?_⟩
  · rw [pos, abs_width]
  · intro k hk
    obtain ⟨other, otherLog, ran', length, _⟩ := bounded k hk
    cases Option.some.inj (ran.symm.trans ran')
    exact length

/-- Specialize the readout to the ordinal comparison of the two actual pairs. -/
theorem run_localizes (ask : Query M) {x : ℝ} (correct : AnswersFor ask x)
    (b : Bracket M) (valid : b.grid.Valid) (distinct : b.tolStart ≠ b.tolEnd)
    (start : (b.coords.1 : ℝ) ≤ x ∧ x ≤ (b.coords.2 : ℝ)) :
    ∃ out log, run ask b = some (out,log) ∧ out.grid.Valid ∧
      (out.coords.1 : ℝ) ≤ x ∧ x ≤ (out.coords.2 : ℝ) ∧ out.small = true ∧
      |out.coords.1 - out.coords.2| < b.tolerance ∧
      |out.coords.1 - out.coords.2| = |b.coords.1 - b.coords.2| / 2^log.length ∧
      ∀ k : ℕ, |b.coords.1 - b.coords.2| / 2^k < b.tolerance → log.length ≤ k := by
  have pos : 0 < b.tolerance := abs_pos.mpr (sub_ne_zero.mpr fun eq => distinct (valid eq))
  obtain ⟨out, log, ran, v, l, r, small, within, widthEq, least⟩ :=
    bisect_localizes ask correct Bracket.small (fun s => (s.tolerance : ℝ))
      (fun s _ => by rw [s.small_iff]; exact_mod_cast Iff.rfl)
      (fun s v => congrArg Rat.cast (narrow_spec ask correct s v).2.2)
      b valid (by exact_mod_cast pos) start
  exact ⟨out, log, ran, v, l, r, small, by exact_mod_cast within, widthEq,
    fun k hk => least k (by exact_mod_cast hk)⟩

private theorem grow_left_spec (b : Bracket M) (v : b.grid.Valid) :
    b.growLeft.grid.Valid ∧ b.growLeft.coords =
      (2 * b.coords.1 - b.coords.2, b.coords.2) ∧ b.growLeft.tolerance = b.tolerance := by
  obtain ⟨valid, old, new⟩ := b.grid.double_spec b.hi b.lo v
  exact ⟨valid, Prod.ext new (old _), congrArg₂ (fun u v : ℚ => |u-v|) (old _) (old _)⟩

private theorem grow_right_spec (b : Bracket M) (v : b.grid.Valid) :
    b.growRight.grid.Valid ∧ b.growRight.coords =
      (b.coords.1, 2 * b.coords.2 - b.coords.1) ∧ b.growRight.tolerance = b.tolerance := by
  obtain ⟨valid, old, new⟩ := b.grid.double_spec b.lo b.hi v
  exact ⟨valid, Prod.ext (old _) new, congrArg₂ (fun u v : ℚ => |u-v|) (old _) (old _)⟩

/-- At most two endpoint queries per doubling and two for the final bracket check.
The exponent bounds the target's displacement in units of the initial bracket. -/
theorem search_bound (ask : Query M) {x : ℝ} (correct : AnswersFor ask x)
    (b : Bracket M) (valid : b.grid.Valid) (ordered : b.coords.1 < b.coords.2) (n : ℕ)
    (leftBound : (b.coords.2 : ℝ) - x < 2^n * ((b.coords.2 : ℝ) - b.coords.1))
    (rightBound : x - b.coords.1 ≤ 2^n * ((b.coords.2 : ℝ) - b.coords.1)) :
    ∃ out log, Search ask b out log ∧ log.length ≤ 2*(n+1) ∧ out.grid.Valid ∧
      (out.coords.1 : ℝ) ≤ x ∧ x ≤ (out.coords.2 : ℝ) ∧ out.tolerance = b.tolerance := by
  induction n generalizing b with
  | zero =>
    simp only [pow_zero, one_mul] at leftBound rightBound
    have l : (b.coords.1 : ℝ) < x := by linarith
    have r : x ≤ (b.coords.2 : ℝ) := by linarith
    exact ⟨b, _, .found b (Bool.eq_false_iff.mpr (fun h => l.not_ge ((correct _ _).mp h)))
      ((correct _ _).mpr r), by simp, valid, l.le, r, rfl⟩
  | succ n ih =>
    have widthPos : (0 : ℝ) < (b.coords.2 : ℝ) - b.coords.1 := sub_pos.mpr (by exact_mod_cast ordered)
    have wide : (b.coords.2 : ℝ) - b.coords.1 ≤ 2^n * ((b.coords.2 : ℝ) - b.coords.1) :=
      le_mul_of_one_le_left widthPos.le (one_le_pow₀ (by norm_num))
    rw [pow_succ] at leftBound rightBound
    by_cases l : ask b.grid b.lo = true
    · have le : x ≤ (b.coords.1 : ℝ) := (correct _ _).mp l
      obtain ⟨v, pos, tol⟩ := grow_left_spec b valid
      obtain ⟨out, log, history, cost, vo, lo, hi, t⟩ := ih b.growLeft v
        (by rw [pos]; dsimp; linarith)
        (by rw [pos]; dsimp; push_cast; linarith only [leftBound])
        (by rw [pos]; dsimp; push_cast; linarith only [le, wide, widthPos])
      exact ⟨out, _, .left l history, by simp only [List.length_cons]; omega, vo, lo, hi, t.trans tol⟩
    · have le : (b.coords.1 : ℝ) < x := lt_of_not_ge (fun h => l ((correct _ _).mpr h))
      by_cases r : ask b.grid b.hi = true
      · exact ⟨b, _, .found b (Bool.eq_false_iff.mpr l) r, by simp, valid, le.le,
          (correct _ _).mp r, rfl⟩
      · have gt : (b.coords.2 : ℝ) < x := lt_of_not_ge (fun h => r ((correct _ _).mpr h))
        obtain ⟨v, pos, tol⟩ := grow_right_spec b valid
        obtain ⟨out, log, history, cost, vo, lo, hi, t⟩ := ih b.growRight v
          (by rw [pos]; dsimp; linarith)
          (by rw [pos]; dsimp; push_cast; linarith only [gt, wide, widthPos])
          (by rw [pos]; dsimp; push_cast; linarith only [rightBound])
        exact ⟨out, _, .right (Bool.eq_false_iff.mpr l) (Bool.eq_false_iff.mpr r) history,
          by simp only [List.length_cons]; omega, vo, lo, hi, t.trans tol⟩

/-- In the initial grid unit, any ratio of two nonempty mark records can be
requested as a tolerance. Both endpoint labels are fresh. -/
theorem fresh_ratio_tolerance (g : Grid M) (lo hi : g.Point) (numTail denTail : List M)
    (h : g.Valid) :
    let b := withFreshTolerance (g.rescale denTail) lo hi numTail
    b.grid.Valid ∧ b.tolStart ≠ b.tolEnd ∧ b.coords = (g.value lo, g.value hi) ∧
      b.tolerance = ((numTail.length + 1 : ℚ) / (denTail.length + 1 : ℚ)) / g.scale.length := by
  obtain ⟨v, distinct, coords, tol⟩ := withFreshTolerance_spec (g.rescale denTail) lo hi numTail
    (g.rescale_valid denTail h)
  refine ⟨v, distinct, coords.trans ?_, tol.trans ?_⟩
  · simp only [g.rescale_value]
  · rw [div_div, Grid.rescale_scale]
    simp

/-- Finite outward bracketing from any strictly ordered starting endpoints. -/
theorem seek_brackets (ask : Query M) {x : ℝ} (correct : AnswersFor ask x) (start : Bracket M)
    (v : start.grid.Valid) (good : start.coords.1 < start.coords.2) :
    ∃ b log, seek ask start = some (b, log) ∧ b.grid.Valid ∧
      (b.coords.1 : ℝ) ≤ x ∧ x ≤ (b.coords.2 : ℝ) ∧ b.tolerance = start.tolerance := by
  let w : ℝ := start.coords.2 - start.coords.1
  have wp : 0 < w := sub_pos.mpr (by exact_mod_cast good)
  obtain ⟨n, bound⟩ := pow_unbounded_of_one_lt
    (max ((start.coords.2 : ℝ) - x) (x - start.coords.1) / w) (by norm_num : (1:ℝ) < 2)
  have both := (div_lt_iff₀ wp).mp bound
  obtain ⟨b, log, search, _, bv, left, right, tol⟩ := search_bound ask correct start v good n
    ((le_max_left ..).trans_lt both) ((le_max_right ..).trans both.le)
  exact ⟨b, log, search.exec, bv, left, right, tol⟩

/-- Starting with two ordered creations, find a bracket by outward doubling,
then localize using two newly created tolerance endpoints. -/
theorem search_and_localize (g : Grid M) (lo hi : g.Point) (valid : g.Valid)
    (ordered : g.value lo < g.value hi) (numTail denTail : List M)
    (ask : Query M) {x : ℝ} (correct : AnswersFor ask x) :
    let start := withFreshTolerance (g.rescale denTail) lo hi numTail
    ∃ b probes out log, seek ask start = some (b, probes) ∧ run ask b = some (out, log) ∧
      out.grid.Valid ∧ (out.coords.1 : ℝ) ≤ x ∧ x ≤ (out.coords.2 : ℝ) ∧
      |out.coords.1 - out.coords.2| < start.tolerance ∧
      ∀ k : ℕ, |b.coords.1 - b.coords.2| / 2^k < start.tolerance → log.length ≤ k := by
  let start := withFreshTolerance (g.rescale denTail) lo hi numTail
  obtain ⟨v, fresh, coords, _⟩ := fresh_ratio_tolerance g lo hi numTail denTail valid
  change start.coords = _ at coords
  have good : start.coords.1 < start.coords.2 := by simpa only [coords] using ordered
  obtain ⟨b, log, ranSearch, bv, left, right, tol⟩ := seek_brackets ask correct start v good
  have tp : 0 < start.tolerance := abs_pos.mpr (sub_ne_zero.mpr fun eq => fresh (v eq))
  have distinct : b.tolStart ≠ b.tolEnd := by
    rintro e
    have zero : b.tolerance = 0 := by simp [Bracket.tolerance, e]
    linarith
  obtain ⟨out, halves, ran, outValid, l, r, _, within, _, minimal⟩ :=
    run_localizes ask correct b bv distinct ⟨left,right⟩
  exact ⟨b, log, out, halves, ranSearch, ran, outValid, l, r, within.trans_eq tol,
    fun k hk => minimal k (tol.symm ▸ hk)⟩

/-- If every query executes the same record of primitive inspections, repeating
it once per query gives the oracle contribution. Local inspections add to it. -/
theorem scheduled_query_ticks (probes halves inspectionMarks : List M) :
    (Eudoxus.copies (probes ++ halves) inspectionMarks).length =
      (probes.length + halves.length) * inspectionMarks.length := by
  rw [Eudoxus.copies_length, List.length_append]

end RelationalCrypto.Bisection
