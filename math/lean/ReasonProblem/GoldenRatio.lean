import ReasonSpace.Consequences.Decisions.Model
import ReasonSpace.Consequences.Decisions.RationalWitness
import Mathlib.NumberTheory.Real.GoldenRatio

/-! How Many Similarity Questions Force the Golden Ratio? §§2 and 4.2.
Moved from ReasonSpace.Paper.Golden (ReasonSpace 75b0159) into the
mathematics library. The four questions use only finite Collections. -/
noncomputable section
namespace ReasonProblem.GoldenRatio
open ReasonSpace ReasonSpace.Paper
open scoped RealInnerProductSpace goldenRatio
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

private theorem bounds : 3 / 2 < φ ∧ φ < 2 :=
  ⟨by nlinarith [Real.goldenRatio_sq, Real.goldenRatio_pos], Real.goldenRatio_lt_two⟩

private theorem definite (t : ℝ) (lo : 3/2 < t) (hi : t < 2) (p q : V)
    (h : 3 * ((t-1)*⟪p,p⟫ + (t-2)*⟪p,q⟫ + ⟪q,q⟫) = 0) : p = 0 ∧ q = 0 := by
  simp only [real_inner_self_eq_norm_sq] at h
  have e : (2-t)*‖p-q‖^2 + (3*t-4)*‖p‖^2 + t*‖q‖^2 = 0 := by
    rw [norm_sub_sq_real]
    linarith
  have a : 0 < 2-t := by linarith
  have b : 0 < 3*t-4 := by linarith
  have c : 0 < t := by linarith
  have k := mul_nonneg a.le (sq_nonneg ‖p-q‖)
  constructor
  · by_contra hp
    linarith [mul_pos b (sq_pos_of_pos (norm_pos_iff.mpr hp)),mul_nonneg c.le (sq_nonneg ‖q‖)]
  · by_contra hq
    linarith [mul_pos c (sq_pos_of_pos (norm_pos_iff.mpr hq)),mul_nonneg b.le (sq_nonneg ‖p‖)]

private theorem rigidity (u v w z : V) (t : ℝ) (ht : t^2 = t+1)
    (lo : 3/2 < t) (hi : t < 2)
    (h₁ : ⟪u+v+v-w,v+w+z+z⟫ = 0)
    (h₂ : ⟪u-v-w-w+z,u-w⟫ = 0)
    (h₃ : ⟪u+v-w-w+z,u-v-w-z⟫ = 0)
    (h₄ : ⟪u+u+v+w-z-z,u+v+w+z⟫ = 0) :
    v = t • u ∧ z = t • w := by
  suffices h : v-t • u = 0 ∧ z-t • w = 0 from
    ⟨sub_eq_zero.mp h.1,sub_eq_zero.mp h.2⟩
  apply definite t lo hi
  have ht3 : t^3 = 2*t+1 := by linear_combination (t+1) * ht
  conv_rhs =>
    rw [show (0:ℝ) = -3*⟪u+v+v-w,v+w+z+z⟫ + (3+3*t)*⟪u-v-w-w+z,u-w⟫ -
      (3+2*t)*⟪u+v-w-w+z,u-v-w-z⟫ + t*⟪u+u+v+w-z-z,u+v+w+z⟫ by
        rw [h₁,h₂,h₃,h₄];ring]
  simp only [inner_sub_left,inner_sub_right,inner_add_left,inner_add_right,
    real_inner_smul_left,real_inner_smul_right]
  simp only [real_inner_comm u v,real_inner_comm u w,real_inner_comm u z,
    real_inner_comm v w,real_inner_comm v z,real_inner_comm w z]
  ring_nf
  simp only [ht3,ht]
  ring

private theorem factor (p x y l r : V) (k j : ℝ) (hk : k ≠ 0) (hj : j ≠ 0)
    (e : dist p x = dist p y) (a : k • l = x-y) (b : j • r = x+y-p-p) :
    ⟪l,r⟫ = 0 := by
  apply (mul_right_injective₀ hj)
  simp only [mul_zero]
  apply (mul_right_injective₀ hk)
  simp only [mul_zero]
  rw [← real_inner_smul_right,← real_inner_smul_left,a,b]
  rw [dist_eq_norm,dist_eq_norm] at e
  have g := congrArg (fun n : ℝ => n^2) e
  rw [norm_sub_sq_real,norm_sub_sq_real] at g
  simp only [inner_sub_left,inner_sub_right,inner_add_right,real_inner_self_eq_norm_sq]
  simp only [real_inner_comm x y,real_inner_comm x p,real_inner_comm y p] at g ⊢
  linarith

variable {I : Type*} [Fintype I] {s : Laws I} {p : I → V} {a b c d e : I}

/-- The four rows of §2. Equal halves with identical entries have
already been suppressed when writing these Collections. -/
structure Four (s : Laws I) (a b c d e : I) : Prop where
  first : s.tie (pair (pair (atom a) (two b c)) (atom d))
    (pair (pair (two a b) (atom b)) (pair (two b c) (two d e)))
    (pair (atom a) (two c d))
  second : s.tie (pair (two a b) (two b d)) (two c e) (atom b)
  third : s.tie (pair (two a d) (atom d)) (two c e) (two a c)
  fourth : s.tie (pair (pair (two a b) (atom b)) (pair (atom b) (two b c)))
    (pair (two a d) (atom d)) (pair (atom a) (two a e))

/-- Each tie says that two combinations of u = C-A, v = 2B-A-C, w = D-E and
z = 2D-2B are perpendicular. -/
private theorem Four.orthogonal (f : Four s a b c d e) (h : RepresentsAll p s) :
    let u := p c-p a
    let v := p b+p b-p a-p c
    let w := p d-p e
    let z := p d+p d-p b-p b
    ⟪u+v+v-w,v+w+z+z⟫ = 0 ∧ ⟪u-v-w-w+z,u-w⟫ = 0 ∧
    ⟪u+v-w-w+z,u-v-w-z⟫ = 0 ∧ ⟪u+u+v+w-z-z,u+v+w+z⟫ = 0 := by
  have h₁ := h.tie_of f.first
  have h₂ := h.tie_of f.second
  have h₃ := h.tie_of f.third
  have h₄ := h.tie_of f.fourth
  simp only [two,mark_pair,mark_atom,midpoint_eq_smul_add,invOf_eq_inv] at h₁ h₂ h₃ h₄
  refine ⟨?_,?_,?_,?_⟩
  · apply factor _ _ _ _ _ (1/8) (-1/8) (by norm_num) (by norm_num) h₁ <;> module
  · apply factor _ _ _ _ _ (1/4) (1/2) (by norm_num) (by norm_num) h₂ <;> module
  · apply factor _ _ _ _ _ (1/4) (1/2) (by norm_num) (by norm_num) h₃ <;> module
  · rw [real_inner_comm]
    apply factor _ _ _ _ _ (1/4) (-1/4) (by norm_num) (by norm_num) h₄ <;> module

/-- In every representation, the ties force `2B - A - C = φ (C - A)` and
`2D - 2B = φ (D - E)`. -/
theorem Four.vectors (f : Four s a b c d e) (h : RepresentsAll p s) :
    p b+p b-p a-p c = φ • (p c-p a) ∧ p d+p d-p b-p b = φ • (p d-p e) := by
  obtain ⟨h₁,h₂,h₃,h₄⟩ := f.orthogonal h
  exact rigidity _ _ _ _ _ Real.goldenRatio_sq bounds.1 bounds.2 h₁ h₂ h₃ h₄

/-- In every representation, B is φ times as far as A from the midpoint of A and C. -/
theorem Four.distance (f : Four s a b c d e) (h : RepresentsAll p s) :
    dist (p b) (mark p (two a c)) = φ * dist (p a) (mark p (two a c)) := by
  have v := (f.vectors h).1
  have k : p b - mark p (two a c) = φ • (mark p (two a c) - p a) := by
    simp only [two,mark_pair,mark_atom,midpoint_eq_smul_add,invOf_eq_inv]
    calc
      _ = (1/2:ℝ) • (p b+p b-p a-p c) := by module
      _ = _ := by rw [v]; module
  rw [dist_comm (p a),dist_eq_norm,dist_eq_norm,k,norm_smul,Real.norm_eq_abs,
    abs_of_pos Real.goldenRatio_pos]

/-- After the two vector identities hold, a linear combination of the first
two squared-distance differences gives the ratio of the triangle sides. -/
private theorem sides (u v w z : V) (t : ℝ) (ht : t^2 = t+1)
    (a : v = t • u) (b : z = t • w)
    (h₁ : ⟪u+v+v-w,v+w+z+z⟫ = 0)
    (h₂ : ⟪u-v-w-w+z,u-w⟫ = 0) :
    ‖u+v+z‖^2 = t^2 * ‖z‖^2 := by
  have ht3 : t^3 = 2*t+1 := by linear_combination (t+1) * ht
  have ht4 : t^4 = 3*t+2 := by linear_combination (t^2+t+2) * ht
  suffices e : 10 * (‖u+v+z‖^2 - t^2 * ‖z‖^2) =
      (1+3*t)*⟪u+v+v-w,v+w+z+z⟫ - (12+21*t)*⟪u-v-w-w+z,u-w⟫ by
    rw [h₁,h₂] at e
    linarith
  rw [a,b]
  simp only [← real_inner_self_eq_norm_sq,inner_sub_left,inner_sub_right,inner_add_left,
    inner_add_right,real_inner_smul_left,real_inner_smul_right]
  simp only [real_inner_comm u w]
  ring_nf
  simp only [ht4,ht3,ht]
  ring

/-- In every representation, AD is the golden ratio times BD. -/
theorem Four.triangle (f : Four s a b c d e) (h : RepresentsAll p s) :
    dist (p a) (p d) = φ * dist (p b) (p d) := by
  obtain ⟨v,z⟩ := f.vectors h
  obtain ⟨h₁,h₂,-⟩ := f.orthogonal h
  have k := sides _ _ _ _ _ Real.goldenRatio_sq v z h₁ h₂
  rw [show p c-p a+(p b+p b-p a-p c)+(p d+p d-p b-p b) = (2:ℝ) • (p d-p a) by module,
    show p d+p d-p b-p b = (2:ℝ) • (p d-p b) by module, norm_smul,norm_smul,
    Real.norm_eq_abs,abs_of_pos (by norm_num : (0:ℝ)<2),← dist_eq_norm,← dist_eq_norm,
    dist_comm (p d) (p a),dist_comm (p d) (p b)] at k
  apply (pow_left_inj₀ dist_nonneg (mul_nonneg Real.goldenRatio_pos.le dist_nonneg)
    two_ne_zero).mp
  rw [mul_pow]
  linarith

private def pt (x y : ℝ) : EuclideanSpace ℝ (Fin 2) := WithLp.toLp 2 ![x,y]

private theorem dist_pt (a b c d : ℝ) : dist (pt a b) (pt c d) ^ 2 = (a-c)^2 + (b-d)^2 := by
  simp [pt, EuclideanSpace.dist_sq_eq, Fin.sum_univ_two, Real.dist_eq, sq_abs]

private theorem pt_inj {a b c d : ℝ} (h : pt a b = pt c d) : a = c ∧ b = d := by
  have := dist_pt a b c d
  rw [h, dist_self] at this
  constructor <;> nlinarith [sq_nonneg (a-c), sq_nonneg (b-d)]

/-- First coordinates of A, B, C, D and E. -/
private def X (t : ℝ) : Fin 5 → ℝ := ![-1, t, 1, t, t]
/-- Second coordinates of A, B, C, D and E, with `r` standing for `√t`. -/
private def Y (t r : ℝ) : Fin 5 → ℝ := ![0, 0, 0, t * r, (t-2) * r]

private def witness (t r : ℝ) (i : Fin 5) : EuclideanSpace ℝ (Fin 2) := pt (X t i) (Y t r i)

private theorem mark_witness (t r : ℝ) (w : W (Fin 5)) :
    mark (witness t r) w = pt (∑ i, w i * X t i) (∑ i, w i * Y t r i) := by
  ext j
  fin_cases j <;> simp [mark, witness, pt, Fin.sum_univ_five]

private theorem witness_injective {t r : ℝ} (r0 : r ≠ 0) (lo : 3/2 < t) (hi : t < 2) :
    Function.Injective (witness t r) := by
  intro i j h
  obtain ⟨a,b⟩ := pt_inj h
  have t0 : t * r ≠ 0 := mul_ne_zero (by linarith) r0
  have t2 : (t-2) * r ≠ 0 := mul_ne_zero (by linarith) r0
  have t3 : t * r ≠ (t-2) * r := fun e => r0 (by nlinarith [mul_right_cancel₀ r0 (show t * r = (t-2) * r from e)])
  fin_cases i <;> fin_cases j <;> simp [X, Y] at a b ⊢ <;> first | (exfalso; linarith) | simp_all

private theorem calc_tie {t r : ℝ} (x y z : W (Fin 5))
    (h : (∑ i, x i * X t i - ∑ i, y i * X t i)^2 + (∑ i, x i * Y t r i - ∑ i, y i * Y t r i)^2 =
      (∑ i, x i * X t i - ∑ i, z i * X t i)^2 + (∑ i, x i * Y t r i - ∑ i, z i * Y t r i)^2) :
    dist (mark (witness t r) x) (mark (witness t r) y) =
      dist (mark (witness t r) x) (mark (witness t r) z) := by
  rw [← dist_sq_eq, mark_witness, mark_witness, mark_witness, dist_pt, dist_pt]
  exact h

/-- §4.2. The coordinates of the text satisfy the four ties, so `Four` is not vacuous. In units
of AM they are A = (-1,0), B = (φ,0), C = (1,0), D = (φ,φ√φ) and E = (φ,(φ-2)√φ). -/
theorem exists_four : ∃ s : Laws (Fin 5), Four s 0 1 2 3 4 := by
  obtain ⟨r0, hr, ht, lo, hi⟩ : 0 < √φ ∧ √φ^2 = φ ∧
      φ^2 = φ+1 ∧ 3/2 < φ ∧ φ < 2 :=
    ⟨Real.sqrt_pos.mpr Real.goldenRatio_pos, Real.sq_sqrt Real.goldenRatio_pos.le,
      Real.goldenRatio_sq, bounds.1, bounds.2⟩
  generalize Real.goldenRatio = t at *
  generalize √t = r at *
  have ht3 : t^3 = 2*t+1 := by linear_combination (t+1) * ht
  have h := converse _ (witness_injective r0.ne' lo hi)
  have row (x y z : Term (Fin 5)) (q : RationalWitness.permissible x y z = true)
      (e : (∑ i, weights x i * X t i - ∑ i, weights y i * X t i)^2 +
        (∑ i, weights x i * Y t r i - ∑ i, weights y i * Y t r i)^2 =
        (∑ i, weights x i * X t i - ∑ i, weights z i * X t i)^2 +
        (∑ i, weights x i * Y t r i - ∑ i, weights z i * Y t r i)^2) :=
    (h.tie ((RationalWitness.permissible_iff x y z).mp q)).mpr (calc_tie _ _ _ e)
  refine ⟨ofDrawing _ (witness_injective r0.ne' lo hi), ?_, ?_, ?_, ?_⟩
  · exact row (.joint (.joint (.point 0) (.joint (.point 1) (.point 2))) (.point 3))
      (.joint (.joint (.joint (.point 0) (.point 1)) (.point 1)) (.joint (.joint (.point 1) (.point 2)) (.joint (.point 3) (.point 4))))
      (.joint (.point 0) (.joint (.point 2) (.point 3))) (by decide +kernel)
      (by simp [Fin.sum_univ_five, X, Y]; ring_nf; simp only [hr]; linarith [ht, ht3])
  · exact row (.joint (.joint (.point 0) (.point 1)) (.joint (.point 1) (.point 3)))
      (.joint (.point 2) (.point 4))
      (.point 1) (by decide +kernel)
      (by simp [Fin.sum_univ_five, X, Y]; ring_nf; simp only [hr]; linarith [ht, ht3])
  · exact row (.joint (.joint (.point 0) (.point 3)) (.point 3))
      (.joint (.point 2) (.point 4))
      (.joint (.point 0) (.point 2)) (by decide +kernel)
      (by simp [Fin.sum_univ_five, X, Y]; ring_nf; simp only [hr]; linarith [ht, ht3])
  · exact row (.joint (.joint (.joint (.point 0) (.point 1)) (.point 1)) (.joint (.point 1) (.joint (.point 1) (.point 2))))
      (.joint (.joint (.point 0) (.point 3)) (.point 3))
      (.joint (.point 0) (.joint (.point 0) (.point 4))) (by decide +kernel)
      (by simp [Fin.sum_univ_five, X, Y]; ring_nf; simp only [hr]; linarith [ht, ht3])
end ReasonProblem.GoldenRatio
