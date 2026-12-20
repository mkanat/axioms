import ReasonSpace.Consequences.Geometry.Cross
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.NumberTheory.Real.Irrational
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Which scores have the same loss on grouping a pair, wherever we
view it from? The hypothesis is on distances, without a power law,
a scale factor or a continuity assumption. Motion remains a separate
hypothesis. See squaring.md for the proposed physical interpretation. -/

set_option autoImplicit false
noncomputable section
namespace CollectionLoss

abbrev Plane := EuclideanSpace ℝ (Fin 2)

def loss {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (f : ℝ → ℝ) (a b t : V) : ℝ :=
  (f (dist a t) + f (dist b t)) / 2 - f (dist (midpoint ℝ a b) t)

/-- Independence of the reference in the plane already suffices. -/
structure Score (f : ℝ → ℝ) : Prop where
  zero : f 0 = 0
  nonneg : ∀ x : ℝ, 0 ≤ x → 0 ≤ f x
  same : ∀ a b t u : Plane, loss f a b t = loss f a b u

/-- Use a pair centered at zero on the first axis. Compare its loss at
the center with its loss from a point on the second axis. -/
theorem Score.right {f : ℝ → ℝ} (h : Score f) {r s : ℝ} (hr : 0 ≤ r) (hs : 0 ≤ s) :
    f (Real.sqrt (r^2+s^2)) = f r + f s := by
  let a : Plane := WithLp.toLp 2 ![r, 0]
  let t : Plane := WithLp.toLp 2 ![0, s]
  have na : ‖a‖ = r := by
    simp [a, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.norm_eq_abs, Real.sqrt_sq hr]
  have nt : ‖t‖ = s := by
    simp [t, EuclideanSpace.norm_eq, Fin.sum_univ_two, Real.norm_eq_abs, Real.sqrt_sq hs]
  have left : dist (-a) t = Real.sqrt (r^2+s^2) := by
    simp [a, t, EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq]
  have right : dist a t = Real.sqrt (r^2+s^2) := by
    simp [a, t, EuclideanSpace.dist_eq, Fin.sum_univ_two, Real.dist_eq]
  have e := h.same (-a) a t 0
  simp only [loss, midpoint_neg_self, left, right, dist_zero_left, nt,
    dist_zero_right, norm_neg, na, norm_zero, h.zero] at e
  linarith

/-- For an additive nonnegative function on the nonnegative reals, the
values at integers bound n times the value at x to within g(1). -/
lemma linear {g : ℝ → ℝ} (nn : ∀ x, 0 ≤ x → 0 ≤ g x)
    (add : ∀ x y, 0 ≤ x → 0 ≤ y → g (x + y) = g x + g y)
    (x : ℝ) (hx : 0 ≤ x) : g x = g 1 * x := by
  have mono {a b : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) : g a ≤ g b := by
    have he := add a (b-a) ha (sub_nonneg.mpr hab)
    rw [add_sub_cancel] at he
    linarith [nn _ (sub_nonneg.mpr hab)]
  have mul (n : ℕ) (t : ℝ) (ht : 0 ≤ t) : g (n * t) = n * g t := by
    induction n with
    | zero =>
      have h := add 0 0 le_rfl le_rfl
      simp only [zero_add] at h
      push_cast
      rw [zero_mul, zero_mul]
      linarith
    | succ n ih =>
      rw [Nat.cast_succ, add_mul, one_mul, add _ _ (by positivity) ht, ih]
      ring
  have nat (n : ℕ) : g n = n * g 1 := by simpa using mul n 1 zero_le_one
  have hc := nn 1 zero_le_one
  by_contra ne
  have hd := abs_pos.mpr (sub_ne_zero.mpr ne)
  obtain ⟨n, hn⟩ := exists_nat_gt (g 1 / |g x - g 1 * x|)
  have bad := (div_lt_iff₀ hd).mp hn
  let m := ⌊(n:ℝ) * x⌋₊
  have lo : ↑m ≤ (n:ℝ) * x := Nat.floor_le (by positivity)
  have hi : (n:ℝ) * x ≤ ↑(m+1) := by
    rw [Nat.cast_add, Nat.cast_one]
    exact (Nat.lt_floor_add_one _).le
  have l := mono (by positivity) lo
  have u := mono (by positivity) hi
  rw [nat, mul n x hx] at l
  rw [mul n x hx, nat] at u
  have lc := mul_le_mul_of_nonneg_right lo hc
  have uc := mul_le_mul_of_nonneg_right hi hc
  push_cast at u uc
  apply bad.not_ge
  rw [← abs_of_nonneg (Nat.cast_nonneg (α := ℝ) n), ← abs_mul, abs_le]
  constructor <;> linarith

theorem Score.square {f : ℝ → ℝ} (h : Score f) {x : ℝ} (hx : 0 ≤ x) :
    f x = f 1 * x^2 := by
  let g (u : ℝ) := f (Real.sqrt u)
  have nn : ∀ u, 0 ≤ u → 0 ≤ g u := fun u _ => h.nonneg _ (Real.sqrt_nonneg u)
  have add : ∀ u v, 0 ≤ u → 0 ≤ v → g (u+v) = g u + g v := by
    intro u v hu hv
    have e := h.right (Real.sqrt_nonneg u) (Real.sqrt_nonneg v)
    rwa [Real.sq_sqrt hu, Real.sq_sqrt hv] at e
  simpa [g, Real.sqrt_sq hx] using linear nn add (x^2) (sq_nonneg _)

/-- In every inner product drawing, the squared score works. This is the
space paper's median identity, valid even if the reference is an endpoint. -/
theorem median_loss {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (k : ℝ) (a b t : V) :
    loss (fun r => k * r^2) a b t = k * dist a b ^ 2 / 4 := by
  dsimp only [loss]
  rw [ReasonSpace.median]
  ring

theorem Score.loss_value {f : ℝ → ℝ} (h : Score f)
    {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V] (a b t : V) :
    loss f a b t = f 1 * dist a b ^ 2 / 4 := by
  unfold loss
  rw [h.square dist_nonneg, h.square dist_nonneg, h.square dist_nonneg,
      ReasonSpace.median]
  ring

theorem Score.tick_ratio {f : ℝ → ℝ} (h : Score f) (pos : 0 < f 1)
    {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (a b p t : V) (ab : a ≠ b) :
    loss f p t t / loss f a b t = dist p t ^ 2 / dist a b ^ 2 := by
  rw [h.loss_value, h.loss_value]
  have : 0 < dist a b := dist_pos.mpr ab
  field_simp

end CollectionLoss
