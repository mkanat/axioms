import RelationalCrypto.RatioPlane
import RelationalCrypto.RootComparison

/-! The first irrational intersection in the equilateral coordinate frame. The data
for a squared separation are two rationals. All comparison branches use rational
arithmetic. The real interpretation is used only to verify the construction. -/

namespace RelationalCrypto.DiagonalIntersection

abbrev Point := Option RatioPlane.Point

/-- Strict positivity of a + b√3, by comparing squares only after checking signs. -/
def positive (a b : ℚ) : Bool :=
  if b < 0 then decide (0 < a ∧ 3*b^2 < a^2)
  else if a < 0 then decide (a^2 < 3*b^2)
  else decide (0 < a ∨ 0 < b)

theorem positive_iff (a b : ℚ) :
    positive a b = true ↔ 0 < (a : ℝ) + b * Real.sqrt 3 := by
  have root : 0 < Real.sqrt 3 := Real.sqrt_pos.2 (by norm_num)
  have square : Real.sqrt 3 ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  have prodSq : ((b : ℝ) * Real.sqrt 3)^2 = 3 * (b : ℝ)^2 := by rw [mul_pow, square, mul_comm]
  unfold positive
  split_ifs with hb ha
  · simp only [decide_eq_true_eq]
    have neg : (b : ℝ) * Real.sqrt 3 < 0 := mul_neg_of_neg_of_pos (by exact_mod_cast hb) root
    constructor
    · rintro ⟨h, sq⟩
      have h' : (0 : ℝ) < a := by exact_mod_cast h
      have sq' : (-(b * Real.sqrt 3) : ℝ)^2 < a^2 := by
        rw [neg_sq, prodSq]; exact_mod_cast sq
      linarith [(sq_lt_sq₀ (by linarith : 0 ≤ -((b : ℝ) * Real.sqrt 3)) h'.le).mp sq']
    · intro h
      have h' : (0 : ℝ) < a := by linarith
      refine ⟨by exact_mod_cast h', ?_⟩
      have sq := (sq_lt_sq₀ (neg_nonneg.mpr neg.le) h'.le).mpr
        (by linarith : -((b : ℝ) * Real.sqrt 3) < a)
      rw [neg_sq, prodSq] at sq
      exact_mod_cast sq
  · simp only [decide_eq_true_eq]
    have ha' : (a : ℝ) < 0 := by exact_mod_cast ha
    have hb' : (0 : ℝ) ≤ b := by exact_mod_cast le_of_not_gt hb
    have cmp := sq_lt_sq₀ (neg_nonneg.mpr ha'.le) (mul_nonneg hb' root.le)
    rw [neg_sq, prodSq] at cmp
    constructor
    · intro h
      have h' : (a : ℝ)^2 < 3*(b : ℝ)^2 := by exact_mod_cast h
      linarith [cmp.mp h']
    · intro h
      exact_mod_cast cmp.mpr (by linarith)
  · simp only [decide_eq_true_eq]
    have ha' : (0 : ℝ) ≤ a := by exact_mod_cast le_of_not_gt ha
    have hb' : (0 : ℝ) ≤ b := by exact_mod_cast le_of_not_gt hb
    constructor
    · rintro (h | h)
      · exact add_pos_of_pos_of_nonneg (by exact_mod_cast h) (mul_nonneg hb' root.le)
      · exact add_pos_of_nonneg_of_pos ha' (mul_pos (by exact_mod_cast h) root)
    · contrapose!
      rintro ⟨a₀, b₀⟩
      simp [le_antisymm a₀ (le_of_not_gt ha), le_antisymm b₀ (le_of_not_gt hb)]

/-- The new point is the positive diagonal intersection. Its squared separation
from (u,v) is 1 + u² + uv + v² − (u+v)√3. -/
def coefficients : Point × Point → ℚ × ℚ
  | (some p, some q) => (RatioPlane.separation (p,q), 0)
  | (none, none) => (0,0)
  | (some p, none) | (none, some p) => (1 + RatioPlane.normSq p.1 p.2, -(p.1 + p.2))

def less (p q : Point × Point) : Bool :=
  positive ((coefficients q).1 - (coefficients p).1) ((coefficients q).2 - (coefficients p).2)

noncomputable def t : ℝ := Real.sqrt 3 / 3

private theorem three_t_sq : 3 * t^2 = 1 := by
  unfold t
  nlinarith [Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 3)]

noncomputable def coords : Point → ℝ × ℝ
  | none => (t,t)
  | some (u,v) => (u,v)

private def normSq (u v : ℝ) := u^2 + u*v + v^2

private noncomputable def separation (p : Point × Point) :=
  normSq ((coords p.2).1 - (coords p.1).1) ((coords p.2).2 - (coords p.1).2)

private theorem value (x y : Point) :
    ((coefficients (x,y)).1 : ℝ) + (coefficients (x,y)).2 * Real.sqrt 3 = separation (x,y) := by
  have hs : Real.sqrt 3 = 3*t := by unfold t; ring
  cases x <;> cases y <;>
    simp [coefficients, separation, coords, RatioPlane.separation, RatioPlane.normSq, normSq, hs] <;>
    nlinarith only [three_t_sq]

private theorem less_iff (p q : Point × Point) :
    less p q = true ↔ separation p < separation q := by
  obtain ⟨a,b⟩ := p
  obtain ⟨c,d⟩ := q
  rw [less, positive_iff, ← value a b, ← value c d]
  push_cast
  constructor <;> intro h <;> linarith

private theorem t_ne_rat (q : ℚ) : t ≠ (q : ℝ) := by
  intro h
  have sq := three_t_sq
  rw [h] at sq
  have sq' : 3*q^2 = 1 := by exact_mod_cast sq
  apply RatioPlane.unit_circle_misses_diagonal
  refine ⟨q, RatioPlane.congruent_iff.mpr ?_⟩
  simp [RatioPlane.separation, RatioPlane.normSq]
  nlinarith only [sq']

private theorem coords_injective : Function.Injective coords := by
  rintro (_ | ⟨a,b⟩) (_ | ⟨c,d⟩) h
  · rfl
  · exact (t_ne_rat c (congrArg Prod.fst h)).elim
  · exact (t_ne_rat a (congrArg Prod.fst h).symm).elim
  · simp [coords] at h
    simp [h]

private theorem normSq_zero {u v : ℝ} (h : normSq u v ≤ 0) : u = 0 ∧ v = 0 := by
  unfold normSq at h
  constructor
  · nlinarith [sq_nonneg (u+2*v), sq_nonneg u]
  · nlinarith [sq_nonneg (2*u+v), sq_nonneg v]

private noncomputable def interpreted : Comparison Point := Comparison.ofMeasure separation
  (by intro a b; unfold separation normSq; ring)
  (by simp [separation, normSq])
  (by
    intro a b h
    have diag : separation (a,a) = 0 := by simp [separation, normSq]
    rw [diag]
    by_contra! hn
    obtain ⟨hu,hv⟩ := normSq_zero hn
    exact h (coords_injective (Prod.ext (sub_eq_zero.mp hu).symm (sub_eq_zero.mp hv).symm)))

/-- The ranking is executable even though its correctness proof uses a real embedding. -/
def comparison : Comparison Point where
  lt p q := less p q = true
  decidableLt _ _ := inferInstance
  order := {
    irrefl := fun p h => lt_irrefl _ ((less_iff p p).mp h)
    trans := fun p q r hp hq => (less_iff p r).mpr (lt_trans ((less_iff p q).mp hp) ((less_iff q r).mp hq))
    incomp_trans := by
      intro p q r hp hq
      simp only [less_iff] at hp hq ⊢
      exact interpreted.order.incomp_trans p q r hp hq }
  reverse := by intro a b; unfold Tied; simp only [less_iff]; exact interpreted.reverse a b
  diagonal := by intro a b; unfold Tied; simp only [less_iff]; exact interpreted.diagonal a b
  positive := by intro a b h; exact (less_iff _ _).mpr (interpreted.positive h)

theorem preserves_old (a b c d : RatioPlane.Point) :
    comparison.lt (some a, some b) (some c, some d) ↔ RatioPlane.comparison.lt (a,b) (c,d) := by
  change less _ _ = true ↔ RatioPlane.separation _ < RatioPlane.separation _
  simp [less, positive_iff, coefficients]

theorem on_unit_circle :
    comparison.Congruent (some (0,0), none) (some (0,0), some (1,0)) := by
  norm_num [Comparison.Congruent, Tied, comparison, less, coefficients, positive,
    RatioPlane.separation, RatioPlane.normSq]

/-- Definition 1 on the extended domain places the new point on the segment
from (0,0) to (1,1), in addition to its prescribed unit-radius tie. -/
theorem on_diagonal_segment : comparison.Between (some (0,0)) none (some (1,1)) := by
  apply comparison.between_iff.mpr
  intro x hx hy
  have bound {a b x : Point} (h : x ∈ comparison.ball a b) :
      separation (a,x) ≤ separation (a,b) :=
    le_of_not_gt fun gt => comparison.le_iff.mp h ((less_iff _ _).mpr gt)
  have left := bound hx
  have right := bound hy
  simp [separation, coords, normSq] at left right
  have ht : 0 ≤ t := by unfold t; positivity
  have ht' : t ≤ 1 := by nlinarith [three_t_sq]
  let u := (coords x).1
  let v := (coords x).2
  change u^2 + u*v + v^2 ≤ t^2 + t*t + t^2 at left
  change (u-1)^2 + (u-1)*(v-1) + (v-1)^2 ≤ (t-1)^2 + (t-1)*(t-1) + (t-1)^2 at right
  have zero : normSq (u-t) (v-t) ≤ 0 := by
    unfold normSq
    nlinarith only [mul_nonneg (sub_nonneg.mpr ht') (sub_nonneg.mpr left),
      mul_nonneg ht (sub_nonneg.mpr right)]
  obtain ⟨hu,hv⟩ := normSq_zero zero
  exact coords_injective (Prod.ext (sub_eq_zero.mp hu) (sub_eq_zero.mp hv))

end RelationalCrypto.DiagonalIntersection
