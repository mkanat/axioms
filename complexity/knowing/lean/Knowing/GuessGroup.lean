import Knowing.OracleAdvice

/-! # Predicting one answer by testing some of the opposite candidates -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

/-- Test q of the r possible ones if guessing zero by default, and q of
the s zeros in the opposite case. This choice of default makes the two
failure probabilities equal. -/
def guessZero (q r s : ℝ) := r*(s-q) / (r*(s-q) + s*(r-q))

theorem equal_error {q r s : ℝ} (hq : 0 ≤ q) (hr : q < r) (hs : q < s) :
    0 ≤ guessZero q r s ∧ guessZero q r s ≤ 1 ∧
    guessZero q r s * ((r-q)/r) = (1-guessZero q r s) * ((s-q)/s) ∧
    guessZero q r s * ((r-q)/r) ≤ 1/2 - q/(r+s) := by
  have pr := hq.trans_lt hr
  have ps := hq.trans_lt hs
  have er : 0 < r-q := by linarith
  have es : 0 < s-q := by linarith
  have d : 0 < r*(s-q) + s*(r-q) := by positivity
  unfold guessZero
  refine ⟨by positivity,?_,?_,?_⟩
  · rw [div_le_iff₀ d]
    simpa using mul_nonneg ps.le er.le
  · field_simp
    ring
  · field_simp
    linarith only [mul_nonneg hq (sq_nonneg (r-s))]

/-- With a uniformly random shift, testing a translate of T gives
each target exactly |T| successful shifts, including in small groups. -/
theorem shifts {G : Type} [AddCommGroup G] [Fintype G] [DecidableEq G]
    (T : Finset G) (g : G) :
    (univ.filter fun a => g-a ∈ T).card = T.card := by
  let e := Equiv.subLeft g
  rw [← card_image_of_injective _ e.injective]
  congr 1
  ext x
  constructor
  · intro h
    obtain ⟨y,hy,rfl⟩ := mem_image.mp h
    exact (mem_filter.mp hy).2
  intro h
  exact mem_image.mpr ⟨g-x,mem_filter.mpr ⟨mem_univ _,by simpa⟩,by simp [e]⟩

/-- A menu of unequal query budgets. Allocate floor(q_i/advantage)
candidates to entry i, charging for at most one rounding loss per entry. -/
theorem slots {I : Type} [Fintype I] (q : I → ℕ) {M : ℕ}
    {a : ℝ} (pos : 0 < a) (cap : a * (M + (Fintype.card I : ℝ)) ≤ ∑ i, (q i : ℝ)) :
    M ≤ ∑ i, ⌊(q i : ℝ) / a⌋₊ := by
  let t i := ⌊(q i : ℝ) / a⌋₊
  have h (i) : (q i : ℝ) ≤ ((t i : ℝ) + 1)*a := by
    exact (div_le_iff₀ pos).mp (Nat.lt_floor_add_one _).le
  have total := cap.trans (sum_le_sum (s := univ) fun i _ => h i)
  rw [← sum_mul,sum_add_distrib,sum_const,card_univ,nsmul_eq_mul,mul_one,
    ← Nat.cast_sum,mul_comm a] at total
  have le := le_of_mul_le_mul_right total pos
  exact Nat.cast_le (α := ℝ) |>.mp (le_of_add_le_add_right le)

end Knowing.MarkedOracle
