import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Changing only the oldest separation in the refinement proposal.
At age k a clock gap is divided into L = 2^k parts. The algebra works
for every L ≥ 4. Distances here are measured in clock gaps. -/
set_option autoImplicit false
noncomputable section
namespace OlderRecord

def weight (q : ℝ) := 1/(q^3+q)
def fine (L r : ℝ) := max 2 ⌈L*r⌉₊
def held (L r : ℝ) := weight (fine L r / L)

/-- Combine the refinements of all unchanged records (ages zero through
k-1) with the correction for the single different record at age k. -/
def changed (L r s : ℝ) :=
  held (L/2) r + (held L s - held (L/2) s)

theorem smaller {x y : ℝ} (hx : 0 < x) (less : x < y) : weight y < weight x := by
  have hy := hx.trans less
  apply one_div_lt_one_div_of_lt (by positivity)
  exact add_lt_add (pow_lt_pow_left₀ less hx.le (by decide)) less

variable {L r : ℝ}

lemma halved {x : ℝ} (hx : 0 < x) (big : 7 ≤ ⌈x⌉₊) :
    max 2 ⌈x/2⌉₊ = (⌈x⌉₊ + 1) / 2 := by
  have a : ⌈x⌉₊ ≤ 2*⌈x/2⌉₊ := by
    apply Nat.ceil_le.mpr
    push_cast
    linarith [Nat.le_ceil (x/2)]
  have b : 2*⌈x/2⌉₊ < ⌈x⌉₊+2 := by
    have e : 2*(⌈x/2⌉₊:ℝ) < (⌈x⌉₊:ℝ) + 2 := by
      linarith [Nat.ceil_lt_add_one (show 0 ≤ x/2 by positivity), Nat.le_ceil x]
    exact_mod_cast e
  omega

lemma coarse (l : 0 < L) (hr : 0 < r) {j : ℕ} (big : 7 ≤ j)
    (raw : ⌈L*r⌉₊ = j) :
    held (L/2) r = weight (((2*((j+1)/2) : ℕ):ℝ) / L) := by
  have e : fine (L/2) r = (j+1)/2 := by
    unfold fine
    rw [div_mul_eq_mul_div, halved (by positivity) (by omega), raw]
  rw [held, e]
  congr 1
  rw [Nat.cast_mul, Nat.cast_ofNat]
  field_simp

/-- The first reading of a weak fall, if due to refinement, fixes
a unique integer m. At this scale the two-part minimum is inactive. -/
theorem weak (l : 4 ≤ L) (hr : 0 < r) (h : held L r ≤ 1/8) :
    8 ≤ fine L r ∧ ⌈L*r⌉₊ = fine L r ∧ 7/4 < fine L r / L ∧ 3/2 < r := by
  have l0 : 0 < L := by linarith
  have pos : 0 < (fine L r : ℝ) := by
    exact_mod_cast (show 0 < max 2 ⌈L*r⌉₊ by omega)
  have large : 7/4 < fine L r / L := by
    by_contra! e
    have aux := (div_le_iff₀ (show 0 < ((fine L r:ℝ)/L)^3 + fine L r/L by positivity)).mp h
    have bound := pow_le_pow_left₀ (show 0 ≤ fine L r / L by positivity) e 3
    linarith
  have big : 8 ≤ fine L r := by
    have n : (7:ℝ) < fine L r := by linarith [(lt_div_iff₀ l0).mp large]
    have : 7 < fine L r := by exact_mod_cast n
    omega
  have eq : ⌈L*r⌉₊ = fine L r := by unfold fine at *; omega
  have upper := Nat.ceil_lt_add_one (show 0 ≤ L*r by positivity)
  rw [eq] at upper
  exact ⟨big, eq, large, (mul_lt_mul_iff_right₀ l0).mp
    (by linarith [(lt_div_iff₀ l0).mp large])⟩

theorem unique (l : 0 < L) {m n : ℕ} (hm : 0 < m) (hn : 0 < n)
    (e : weight (m/L) = weight (n/L)) : m = n := by
  rcases lt_trichotomy m n with lt|eq|gt
  · have ne := smaller (x := m/L) (y := n/L) (by positivity)
      ((div_lt_div_iff_of_pos_right l).mpr (by exact_mod_cast lt))
    exact False.elim (ne.ne e.symm)
  · exact eq
  · have ne := smaller (x := n/L) (y := m/L) (by positivity)
      ((div_lt_div_iff_of_pos_right l).mpr (by exact_mod_cast gt))
    exact False.elim (ne.ne e)

def closer (m : ℕ) (r : ℝ) := ((m:ℝ)-1) * r / m

lemma adjacent (l : 0 < L) (hr : 0 < r) {m : ℕ} (big : 8 ≤ m)
    (raw : ⌈L*r⌉₊ = m) : ⌈L * closer m r⌉₊ = m-1 := by
  have n : (8:ℝ) ≤ m := by exact_mod_cast big
  have pos : (0:ℝ) < m := by linarith
  have low := Nat.ceil_lt_add_one (show 0 ≤ L*r by positivity)
  have high := Nat.le_ceil (L*r)
  rw [raw] at low high
  rw [Nat.ceil_eq_iff (by omega), Nat.cast_sub (by omega),
    Nat.cast_sub (by omega), Nat.cast_one, closer]
  constructor
  · field_simp
    nlinarith [mul_lt_mul_of_pos_right low (show 0 < (m:ℝ)-1 by linarith)]
  · field_simp
    nlinarith [mul_le_mul_of_nonneg_right high (show 0 ≤ (m:ℝ)-1 by linarith)]

theorem pulse (l : 4 ≤ L) (hr : 0 < r) (h : held L r ≤ 1/8) :
    let m := fine L r
    let s := closer m r
    0 < s ∧ s < r ∧ fine L s = m-1 ∧
    (if m % 2 = 0 then
      changed L r s = weight (((m-1 : ℕ):ℝ)/L) ∧ held L r < changed L r s
    else
      changed L r s = weight (((m+1 : ℕ):ℝ)/L) ∧ changed L r s < held L r) := by
  let m := fine L r
  let s := closer m r
  obtain ⟨big, raw, _, _⟩ := weak l hr h
  have l0 : 0 < L := by linarith
  have big' : 8 ≤ m := big
  have pos : (1:ℝ) < m := by exact_mod_cast (by omega : 1 < m)
  have s0 : 0 < s := div_pos (mul_pos (by linarith) hr) (by linarith)
  have sr : s < r := (div_lt_iff₀ (by linarith : 0 < (m:ℝ))).mpr (by nlinarith)
  have cut : ⌈L*s⌉₊ = m-1 := adjacent l0 hr big raw
  have new : fine L s = m-1 := by unfold fine; omega
  refine ⟨s0, sr, new, ?_⟩
  have e : changed L r s = weight (((2*((m+1)/2) : ℕ):ℝ)/L) +
      (weight (((m-1 : ℕ):ℝ)/L) - weight (((2*((m-1+1)/2) : ℕ):ℝ)/L)) := by
    rw [changed, coarse l0 hr (show 7 ≤ m by omega) raw,
      coarse l0 s0 (show 7 ≤ m-1 by omega) cut, held, new]
  have before : held L r = weight (m/L) := rfl
  split
  · have eq : changed L r s = weight (((m-1 : ℕ):ℝ)/L) := by
      rw [e, show 2*((m+1)/2) = m by unfold m at *; omega,
        show 2*((m-1+1)/2) = m by unfold m at *; omega]
      ring
    refine ⟨eq, ?_⟩
    change held L r < changed L r s
    rw [before, eq]
    have j : 0 < m-1 := by omega
    exact smaller (by positivity) ((div_lt_div_iff_of_pos_right l0).mpr
      (by exact_mod_cast (by omega : m-1 < m)))
  · have eq : changed L r s = weight (((m+1 : ℕ):ℝ)/L) := by
      rw [e, show 2*((m+1)/2) = m+1 by unfold m at *; omega,
        show 2*((m-1+1)/2) = m-1 by unfold m at *; omega]
      ring
    refine ⟨eq, ?_⟩
    change changed L r s < held L r
    rw [before, eq]
    exact smaller (by positivity) ((div_lt_div_iff_of_pos_right l0).mpr
      (by exact_mod_cast (by omega : m < m+1)))

end OlderRecord
