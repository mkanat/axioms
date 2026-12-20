import Mathlib.Data.Rat.Floor
import ReasonSpace.Representation.Drawing

/-! A single release from three half-gaps. All quantities below are
rational numbers in units of one gap. The two Entities start at rest.
The second entry in a prediction is the change of the step on tick two. -/
set_option autoImplicit false
namespace OneRelease

inductive Rule where
  | screen | inverse | project | share | count | recorded | coastFirst | refine
  deriving DecidableEq, Repr

open Rule

def r : ℚ := 3/2

def projection (x : ℚ) := 1/(1+x^2)
def n (x : ℚ) := max 2 ⌈x⌉₊
def shareOf (x : ℚ) := 1 / ((n x : ℚ)*(1+(n x : ℚ)^2))
def counted (x : ℚ) := x / (⌈x⌉₊:ℚ)^3

def estimate (k : ℕ) (x : ℚ) : ℚ := n (2^k*x) / (2:ℚ)^k
def fraction (k : ℕ) (x : ℚ) : ℚ :=
  let y := estimate k x
  1 / (y * (1 + y^2))

/-- Oldest record, release, first free reading. -/
def history (old now next : ℚ) :=
  fraction 0 next + (fraction 1 now - fraction 0 now) + (fraction 2 old - fraction 1 old)

def first : Rule → ℚ
  | screen => r/4
  | inverse => 1/r^2
  | project | recorded => projection r
  | share | coastFirst => r * shareOf r
  | count => counted r
  | refine => r * (fraction 0 r + (fraction 1 r - fraction 0 r))

def second (rule : Rule) : ℚ :=
  let x := r - 2 * first rule
  match rule with
  | screen => x/4
  | inverse => 1/x^2
  | project => projection x
  | share => x * shareOf x
  | count => counted x
  | recorded => projection r
  | coastFirst => (2*x-r) * shareOf x
  | refine => x * history r r x

/-- Each comparison is a single three-way Similarity answer after
constructing the two participants. The last branch leaves one answer unused. -/
def identify (a b : ℚ) : Option Rule :=
  if 13*a < 4 then
    if 4*b < 3*a then some coastFirst else if 4*b = 3*a then some count else some share
  else if 13*a = 4 then
    if b < a then some refine else if b = a then some recorded else some project
  else
    if 8*a < 3 then none else if 8*a = 3 then some screen else some inverse

/-- The first step as a fraction of the separation, and the ratio b/a. -/
def table : Rule → ℚ × ℚ
  | screen => (1/4, 1/2)
  | inverse => (8/27, 729/121)
  | project => (8/39, 2197/1205)
  | share => (1/10, 4/5)
  | count => (1/8, 3/4)
  | recorded => (8/39, 1)
  | coastFirst => (1/10, 3/5)
  | refine => (8/39, 23/39)

set_option maxHeartbeats 1000000 in
theorem checks (u : Rule) :
    let a := first u
    let b := second u
    0 < a ∧ 0 < b ∧ 0 < r - 2*a ∧ r - 4*a - 2*b ≠ 0 ∧
    (a/r, b/a) = table u ∧ identify a b = some u := by
  cases u <;> decide +kernel

section Questions
open ReasonSpace ReasonSpace.Paper
noncomputable section

variable {I : Type*} [Fintype I] {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- n copies of x, padded to a power of two with the present. -/
def fill (t x : W I) (k n : ℕ) : W I := t + ((n : ℝ) / 2^k) • (x - t)

theorem valid_fill {t x : W I} (ht : Valid t) (hx : Valid x) (k n : ℕ)
    (bound : n ≤ 2^k) : Valid (fill t x k n) := by
  induction k generalizing n with
  | zero =>
    have : n = 0 ∨ n = 1 := by omega
    rcases this with rfl | rfl
    · simpa [fill] using ht
    · simpa [fill] using hx
  | succ k ih =>
    by_cases le : n ≤ 2^k
    · have e : fill t x (k+1) n = pair t (fill t x k n) := by
        unfold fill pair
        rw [pow_succ, div_mul_eq_div_div]
        module
      exact e ▸ ht.pairing (ih n le)
    · rw [pow_succ] at bound
      have e : fill t x (k+1) n = pair x (fill t x k (n-2^k)) := by
        have scalar : (n:ℝ) / 2^(k+1) = (1 + ((n-2^k : ℕ):ℝ) / 2^k) / 2 := by
          rw [Nat.cast_sub (by omega), Nat.cast_pow, Nat.cast_ofNat, pow_succ]
          field_simp
          ring
        unfold fill pair
        rw [scalar]
        module
      exact e ▸ hx.pairing (ih _ (by omega))

variable {t i j : I} {a b : W I} {m n : ℕ}

omit [Fintype I] in
lemma at_label (ti : t ≠ i) (a : W I) (n : ℕ) :
    fill (atom t) a 4 n i = (n:ℝ)/16 * a i := by
  classical
  norm_num [fill, ti]

/-- The first and second alternatives have witnesses i and j besides t.
The second need not be disjoint from the first. It omits label i. -/
theorem allowed (va : Valid a) (vb : Valid b) (ti : t ≠ i) (tj : t ≠ j)
    (ij : i ≠ j) (ai : 0 < a i) (bj : 0 < b j) (bi : b i = 0)
    (hm : 0 < m) (hn : 0 < n) (mf : m ≤ 16) (nf : n ≤ 16) :
    Ask (atom t) (fill (atom t) a 4 m) (fill (atom t) b 4 n) := by
  have l : 0 < fill (atom t) a 4 m i := by rw [at_label ti]; positivity
  have r : 0 < fill (atom t) b 4 n j := by rw [at_label tj]; positivity
  refine ⟨atom_valid _, valid_fill (atom_valid _) va 4 m mf,
    valid_fill (atom_valid _) vb 4 n nf, apart t ti l, apart t tj r, ?_,
    ⟨t, i, j, pos_atom _, l, r, ti, tj, ij⟩⟩
  intro e
  rw [e, at_label ti, bi, mul_zero] at l
  exact lt_irrefl _ l

theorem reads {s : Laws I} {x : I → V} (h : RepresentsAll x s)
    (q : Ask (atom t) (fill (atom t) a 4 m) (fill (atom t) b 4 n)) :
    s.r (atom t) (fill (atom t) a 4 m) (fill (atom t) b 4 n) ↔
    (m : ℝ) * dist (x t) (mark x a) ≤ (n : ℝ) * dist (x t) (mark x b) := by
  rw [h.weak q, fill, fill, distance_move _ _ _ (by positivity),
    distance_move _ _ _ (by positivity), mark_atom]
  rw [div_mul_eq_mul_div, div_mul_eq_mul_div, div_le_div_iff_of_pos_right (by positivity)]

/-- Both displacements are constructible from two reflections. -/
theorem two_steps (t x y z w u : V) (p : t = midpoint ℝ x w) (q : t = midpoint ℝ y u) :
    dist t (midpoint ℝ y w) = dist y x / 2 ∧
    dist t (midpoint ℝ (midpoint ℝ z x) u) = ‖z - y - (y - x)‖ / 4 := by
  constructor
  · rw [p, mid_dist, dist_comm]
  · rw [q, mid_dist, dist_comm, dist_eq_norm]
    have e : midpoint ℝ z x - y = (1/2:ℝ) • (z - y - (y - x)) := by
      rw [midpoint_eq_smul_add, invOf_eq_inv]
      module
    rw [e, norm_smul, Real.norm_eq_abs, abs_of_nonneg (by norm_num)]
    ring

end
end Questions
end OneRelease
