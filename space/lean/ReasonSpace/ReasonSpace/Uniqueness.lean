import ReasonSpace.Euclidean

noncomputable section
namespace ReasonSpace
variable {E D V W : Type*} [LinearOrder D] [OrderBot D]
  [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  [NormedAddCommGroup W] [InnerProductSpace ℝ W]

/-- A candidate realization. Existence and uniqueness are separate questions. -/
structure Realization (s : System E D) (V : Type*) [NormedAddCommGroup V]
    [InnerProductSpace ℝ V] where
  f : E → V
  mean : ∀ x y, f (s.j x y) = midpoint ℝ (f x) (f y)
  order : ∀ a b c d, s.d a b ≤ s.d c d ↔ dist (f a) (f b) ≤ dist (f c) (f d)

namespace Realization
variable {s : System E D} (F : Realization s V) (G : Realization s W)

theorem inj : Function.Injective F.f := by
  intro x y h
  have k := (F.order x y x x).mpr (by rw [h])
  rw [(s.same _ _).mpr rfl] at k
  exact (s.same _ _).mp (le_bot_iff.mp k)

theorem tie (a b c d : E) :
    s.d a b = s.d c d ↔ dist (F.f a) (F.f b) = dist (F.f c) (F.f d) := by
  rw [le_antisymm_iff, F.order, F.order, le_antisymm_iff]

theorem strict (a b c d : E) :
    s.d a b < s.d c d ↔ dist (F.f a) (F.f b) < dist (F.f c) (F.f d) := by
  rw [← not_le, F.order, not_le]

def AtFraction (x y z : E) (r : ℝ) :=
  F.f z = (1-r) • F.f x + r • F.f y

theorem length {x y z : E} {r : ℝ} (hz : F.AtFraction x y z r) (hr : 0 ≤ r) :
    dist (F.f x) (F.f z) = r * dist (F.f x) (F.f y) := by
  have h : F.f x - F.f z = r • (F.f x - F.f y) := by rw [hz]; module
  rw [dist_eq_norm, h, norm_smul, Real.norm_eq_abs, abs_of_nonneg hr, dist_eq_norm]

theorem bisect {x y a b : E} {r t : ℝ} (ha : F.AtFraction x y a r)
    (hb : F.AtFraction x y b t) : F.AtFraction x y (s.j a b) ((r+t)/2) := by
  unfold AtFraction at *
  rw [F.mean, ha, hb, midpoint_eq_smul_add, invOf_eq_inv]
  module

/-- One finite term whose fraction in both realizations lies strictly
between the given bounds. No appeal to arbitrarily created probe points. -/
theorem separate (x y : E) {l h : ℝ} (hl : 0 ≤ l) (hh : h ≤ 1) (gap : l < h) :
    ∃ z r, l < r ∧ r < h ∧ F.AtFraction x y z r ∧ G.AtFraction x y z r := by
  obtain ⟨n,hn⟩ := exists_pow_lt_of_lt_one (sub_pos.mpr gap) (by norm_num : (1/2:ℝ) < 1)
  have aux : ∀ k : ℕ, ∀ i : ℕ, ∀ (a b : E) (r t : ℝ), r ≤ l → h ≤ t → t-r = (1/2:ℝ)^i →
        F.AtFraction x y a r → G.AtFraction x y a r →
        F.AtFraction x y b t → G.AtFraction x y b t →
        (1/2:ℝ)^(i+k) < h-l →
        ∃ z u, l < u ∧ u < h ∧ F.AtFraction x y z u ∧ G.AtFraction x y z u := by
      intro k
      induction k with
      | zero =>
        intro i a b r t hr ht he _ _ _ _ e
        rw [Nat.add_zero] at e
        linarith
      | succ k ih =>
        intro i a b r t hr ht he fa ga fb gb e
        have ef := F.bisect fa fb
        have eg := G.bisect ga gb
        rw [show i+k.succ = i.succ+k by omega] at e
        by_cases lo : (r+t)/2 ≤ l
        · exact ih i.succ _ b _ t lo ht (by rw [pow_succ]; linarith) ef eg fb gb e
        by_cases hi : h ≤ (r+t)/2
        · exact ih i.succ a _ r _ hr hi (by rw [pow_succ]; linarith) fa ga ef eg e
        exact ⟨_,_,lt_of_not_ge lo,lt_of_not_ge hi,ef,eg⟩
  exact aux n 0 x y 0 1 hl hh (by norm_num) (by simp [AtFraction])
    (by simp [AtFraction]) (by simp [AtFraction]) (by simp [AtFraction]) (by simpa using hn)

theorem ratio_le (a b x y : E) (xy : x ≠ y) (small : s.d a b ≤ s.d x y) :
    dist (F.f a) (F.f b) / dist (F.f x) (F.f y) ≤
    dist (G.f a) (G.f b) / dist (G.f x) (G.f y) := by
  have fx := dist_pos.mpr (F.inj.ne xy)
  have gx := dist_pos.mpr (G.inj.ne xy)
  by_contra! gap
  obtain ⟨z,r,lo,hi,hg,hf⟩ := G.separate F x y (div_nonneg dist_nonneg gx.le)
    ((div_le_one fx).mpr ((F.order ..).mp small)) gap
  have pos := (div_nonneg dist_nonneg gx.le).trans lo.le
  have low := (G.strict a b x z).mpr (by rw [G.length hg pos]; exact (div_lt_iff₀ gx).mp lo)
  have high := (F.strict x z a b).mpr (by rw [F.length hf pos]; exact (lt_div_iff₀ fx).mp hi)
  exact lt_asymm low high

theorem proportional (a b x y : E) :
    dist (F.f a) (F.f b) * dist (G.f x) (G.f y) =
    dist (G.f a) (G.f b) * dist (F.f x) (F.f y) := by
  have aux (u v w z : E) (h : s.d u v ≤ s.d w z) :
      dist (F.f u) (F.f v) * dist (G.f w) (G.f z) =
      dist (G.f u) (G.f v) * dist (F.f w) (F.f z) := by
    by_cases e : w = z
    · simp [e]
    exact (div_eq_div_iff (dist_pos.mpr (F.inj.ne e)).ne'
      (dist_pos.mpr (G.inj.ne e)).ne').mp
        (le_antisymm (F.ratio_le G u v w z e h) (G.ratio_le F u v w z e h))
  rcases le_total (s.d a b) (s.d x y) with h|h
  · exact aux a b x y h
  · simpa only [mul_comm] using (aux x y a b h).symm

end Realization
end ReasonSpace
