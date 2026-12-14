import ReasonSpace.Requests

namespace ReasonSpace
variable {P V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- An endpoint diameter bounds *all* terms without testing their equality. -/
theorem diameter (p : P → V) (a b : Term P) {L : ℝ}
    (h : ∀ i j, dist (p i) (p j) ≤ L) : dist (value p a) (value p b) ≤ L := by
  have aux (x y z : V) (hx : dist x z ≤ L) (hy : dist y z ≤ L) :
      dist (midpoint ℝ x y) z ≤ L := by
    rw [dist_eq_norm,midpoint_eq_smul_add,invOf_eq_inv,
      show (2:ℝ)⁻¹ • (x+y)-z = (2:ℝ)⁻¹ • ((x-z)+(y-z)) by module,
      norm_smul,Real.norm_eq_abs,abs_of_pos (by norm_num : (0:ℝ) < 2⁻¹)]
    rw [dist_eq_norm] at hx hy
    linarith [norm_add_le (x-z) (y-z)]
  induction a with
  | joint i j hi hj => exact aux _ _ _ hi hj
  | point i =>
    rw [dist_comm]
    induction b with
    | point j => exact h j i
    | joint k l hk hl => exact aux _ _ _ hk hl

def Question.legal (q : Question P) (p : P → V) :=
  Legal (value p q.a) (value p q.b) (value p q.c) (value p q.d)

theorem safe_probe (p : P → V) (x y : P) (a b : Term P)
    (small : dist (value p a) (value p b) < dist (p x) (p y)) :
    (probe a b (.point x) (.point y) x y).legal p := by
  have xy := (dist_pos.mp (lt_of_le_of_lt dist_nonneg small))
  let r := value p a
  let t := value p b
  have inj (c : V) : Function.Injective (fun z => midpoint ℝ z c) := (euclidean V).cancel c
  have ne : midpoint ℝ r (p x) ≠ midpoint ℝ t (p y) := by
    intro e
    have k := mid_dist r t (p x)
    rw [e,midpoint_comm t (p y),midpoint_comm t (p x),mid_dist,dist_comm (p y)] at k
    change dist r t < _ at small
    linarith
  have e : midpoint ℝ r (p x) ≠ midpoint ℝ r (p y) := by
    rw [midpoint_comm r,midpoint_comm r]; exact (inj r).ne xy
  refine ⟨(inj (p x)).ne ne,(inj (p y)).ne e,?_,?_⟩
  · rintro ⟨h,_⟩
    exact (inj (midpoint ℝ r (p x))).ne xy
      ((midpoint_comm _ _).trans (h.trans (midpoint_comm _ _)))
  · rintro ⟨h,_⟩
    change midpoint ℝ (midpoint ℝ r (p x)) (p x) =
      midpoint ℝ (midpoint ℝ r (p y)) (p y) at h
    simp only [midpoint_eq_smul_add,invOf_eq_inv] at h
    apply xy
    calc
      p x = (4/3:ℝ) • ((2:ℝ)⁻¹ • ((2:ℝ)⁻¹ • (r+p x)+p x)) - (1/3:ℝ) • r := by module
      _ = p y := by rw [h];module

/-- A fixed pair of questions detects a vanishing displacement, even on
the negative branch. Both questions are legal before the answer is known. -/
theorem old_zero_test (x y : P) (a b : Term P) :
    ∃ q r : Question P, ∀ (p : P → V), p x ≠ p y →
      (∀ i j, dist (p i) (p j) ≤ dist (p x) (p y)) →
      q.legal p ∧ r.legal p ∧ (q.holds p ∧ r.holds p ↔ value p a = value p b) := by
  let i := Term.joint a (.point x)
  let j := Term.joint b (.point x)
  refine ⟨probe i j (.point x) (.point y) x y,probe i j (.point y) (.point x) y x,
    fun p ne h => ?_⟩
  have e : dist (value p i) (value p j) < dist (p x) (p y) := by
    change dist (midpoint ℝ (value p a) (p x)) (midpoint ℝ (value p b) (p x)) < _
    rw [mid_dist]
    linarith [diameter p a b h,dist_pos.mpr ne]
  refine ⟨safe_probe p x y i j e,?_,?_⟩
  · exact safe_probe p y x i j (by rwa [dist_comm (p y)])
  · rw [probe_iff i j (.point x) (.point y) (.point y) (.point x) x y p ne ne ne.symm]
    exact ((euclidean V).cancel (p x)).eq_iff

def pad (a : Term P) (x : P) := Term.joint (.joint a (.point x)) (.point x)

theorem pad_dist (a b : Term P) (p : P → V) (x : P) :
    dist (value p (pad a x)) (value p (pad b x)) = dist (value p a) (value p b)/2/2 := by
  simp only [value,pad,Term.eval,mid_dist]

/-- Two nonzero displacements may have the same unordered endpoints.
Putting each pair near its own anchor makes the resulting question legal. -/
theorem old_compare (a b c d : Term P) (x y : P) (p : P → V) (ne : p x ≠ p y)
    (h : ∀ i j, dist (p i) (p j) ≤ dist (p x) (p y))
    (ab : value p a ≠ value p b) (cd : value p c ≠ value p d) :
    Legal (value p (pad a x)) (value p (pad b x)) (value p (pad c y)) (value p (pad d y)) ∧
    (dist (value p (pad a x)) (value p (pad b x)) ≤
      dist (value p (pad c y)) (value p (pad d y)) ↔
      dist (value p a) (value p b) ≤ dist (value p c) (value p d)) := by
  have sep (i j : Term P) : value p (pad i x) ≠ value p (pad j y) := by
    have bound (t : Term P) (z : P) : dist (value p (pad t z)) (p z) ≤ dist (p x) (p y)/2/2 := by
      have k := pad_dist t (.point z) p z
      have e : value p (pad (.point z) z) = p z := by simp [value,pad,Term.eval]
      rw [e] at k
      rw [k]
      exact div_le_div_of_nonneg_right (div_le_div_of_nonneg_right
        (diameter p t (.point z) h) (by norm_num)) (by norm_num)
    intro eq
    have k := dist_triangle (p x) (value p (pad i x)) (p y)
    rw [dist_comm (p x) (value p (pad i x))] at k
    have t := bound j y
    rw [← eq] at t
    linarith [dist_pos.mpr ne,bound i x]
  refine ⟨⟨dist_pos.mp ?_,dist_pos.mp ?_,fun k => sep a c k.1,fun k => sep a d k.1⟩,?_⟩
  · rw [pad_dist];exact half_pos (half_pos (dist_pos.mpr ab))
  · rw [pad_dist];exact half_pos (half_pos (dist_pos.mpr cd))
  · rw [pad_dist,pad_dist];constructor <;> intro t <;> linarith

end ReasonSpace
