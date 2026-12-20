import Mathlib.Algebra.Order.Star.Real
import Mathlib.Analysis.Real.Cardinality
import Mathlib.Analysis.Real.Sqrt
import Mathlib.LinearAlgebra.Matrix.PosDef
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
The mathematical implication in finite_decisions.md. A path has a natural-number
code. Its possible triples of Gram entries are closed under taking midpoints.
We verify that projection of positive semidefinite Gram matrices subject to
linear equalities and strict inequalities has this closure property. The
connection between a path in the papers and its Gram constraints is in prose.
No assumption of rational coordinates is used here.
-/

set_option autoImplicit false

namespace FinitePull

open Set

abbrev Gram (n : ℕ) := Matrix (Fin n) (Fin n) ℝ
abbrev Measure (n : ℕ) := Gram n →ₗ[ℝ] ℝ

/-- A history may use as many positions as it needs. One actual comparison is
an equality or strict inequality on a linear measurement of their Gram matrix.
The three reported quantities are also linear measurements. -/
structure GramPath where
  size : ℕ
  ties : List (Measure size × ℝ)
  strict : List (Measure size × ℝ)
  s : Measure size
  z : Measure size
  w : Measure size

def GramPath.valid (P : GramPath) (G : Gram P.size) : Prop :=
  G.PosSemidef ∧
  (∀ t ∈ P.ties, t.1 G = t.2) ∧
  (∀ t ∈ P.strict, t.1 G < t.2)

def GramPath.reports (P : GramPath) (s z w : ℝ) : Prop :=
  ∃ G, P.valid G ∧ P.s G = s ∧ P.z G = z ∧ P.w G = w

theorem GramPath.mid (P : GramPath) {s z w t y u : ℝ}
    (h : P.reports s z w) (k : P.reports t y u) :
    P.reports ((s+t)/2) ((z+y)/2) ((w+u)/2) := by
  rcases h with ⟨G, ⟨hG, eqG, ltG⟩, rfl, rfl, rfl⟩
  rcases k with ⟨H, ⟨hH, eqH, ltH⟩, rfl, rfl, rfl⟩
  let M := (1/2 : ℝ) • (G + H)
  have mid : ∀ f : Measure P.size, f M = (f G + f H) / 2 := by
    intro f
    simp only [M, map_smul, map_add, smul_eq_mul]
    ring
  refine ⟨M, ⟨(hG.add hH).smul (by norm_num : (0:ℝ) ≤ 1/2), ?_, ?_⟩,
    mid P.s, mid P.z, mid P.w⟩
  · intro a ha
    rw [mid, eqG a ha, eqH a ha]
    ring
  · intro a ha
    rw [mid]
    linarith only [ltG a ha, ltH a ha]

/-- s = x ⋅ x, z = x ⋅ v and w = v ⋅ v. If v is radial then s w = z². -/
structure Protocol (I : Set ℝ) (c : ℝ → ℝ) where
  positive : I ⊆ Ioi 0
  allows : ℕ → ℝ → ℝ → ℝ → Prop
  midpoint : ∀ n s z w t y u, allows n s z w → allows n t y u →
    allows n ((s+t)/2) ((z+y)/2) ((w+u)/2)
  radial : ∀ n s z w, allows n s z w → s*w = z^2
  covers : ∀ s ∈ I, ∃ n, allows n s (s*c s) (s*(c s)^2)

variable {I : Set ℝ} {c : ℝ → ℝ}

/-- Two inputs following one path must receive the same fraction of the line. -/
theorem one_fraction (P : Protocol I c) (n : ℕ) {s t : ℝ} (hs : 0 < s) (ht : 0 < t)
    (h : P.allows n s (s*c s) (s*(c s)^2))
    (k : P.allows n t (t*c t) (t*(c t)^2)) : c s = c t := by
  have hmix := P.radial _ _ _ _ (P.midpoint _ _ _ _ _ _ _ h k)
  have hzero : (s*t)*(c s - c t)^2 = 0 := by
    linarith only [hmix]
  have hsquare := (mul_eq_zero.mp hzero).resolve_left (ne_of_gt (mul_pos hs ht))
  exact sub_eq_zero.mp (sq_eq_zero_iff.mp hsquare)

/-- The allowed fractions form a countable set. The numbers of questions on
different paths need not have a common upper bound. -/
theorem countably_many (P : Protocol I c) : (c '' I).Countable := by
  let S : ℕ → Set ℝ := fun n =>
    {a | ∃ s ∈ I, P.allows n s (s*c s) (s*(c s)^2) ∧ c s = a}
  have small : ∀ n, (S n).Subsingleton := by
    rintro n a ⟨s, hs, h, rfl⟩ b ⟨t, ht, k, rfl⟩
    exact one_fraction P n (P.positive hs) (P.positive ht) h k
  refine (countable_iUnion (fun n => (small n).countable)).mono ?_
  rintro a ⟨s, hs, rfl⟩
  obtain ⟨n, hn⟩ := P.covers s hs
  exact mem_iUnion.mpr ⟨n, s, hs, hn, rfl⟩

/-- In particular, any continuous fractional response must be constant. -/
theorem continuous_constant (P : Protocol I c) (hI : IsPreconnected I)
    (hc : ContinuousOn c I) {s t : ℝ} (hs : s ∈ I) (ht : t ∈ I) : c s = c t := by
  have hconn := hI.image c hc
  have hs' : c s ∈ c '' I := ⟨s, hs, rfl⟩
  have ht' : c t ∈ c '' I := ⟨t, ht, rfl⟩
  exact le_antisymm
    (Cardinal.Real.Icc_countable_iff.mp ((countably_many P).mono (hconn.Icc_subset ht' hs')))
    (Cardinal.Real.Icc_countable_iff.mp ((countably_many P).mono (hconn.Icc_subset hs' ht')))

noncomputable def projection (s : ℝ) := 1 / (Real.sqrt s * (1 + s))

lemma projection_decreases {s t : ℝ} (hs : 0 < s) (hst : s < t) :
    projection t < projection s := by
  unfold projection
  refine div_lt_div_of_pos_left zero_lt_one (by positivity) ?_
  calc
    Real.sqrt s * (1 + s) < Real.sqrt s * (1 + t) :=
      mul_lt_mul_of_pos_left (by linarith) (Real.sqrt_pos_of_pos hs)
    _ ≤ Real.sqrt t * (1 + t) :=
      mul_le_mul_of_nonneg_right (Real.sqrt_le_sqrt hst.le) (by linarith)

/-- Even if all near-collision inputs are excluded, the projection fails on
any nontrivial interval of positive squared separations. -/
theorem no_projection (hI : IsPreconnected I) (varies : I.Nontrivial) :
    IsEmpty (Protocol I projection) := by
  constructor
  intro P
  have hc : ContinuousOn projection I := by
    apply continuousOn_const.div (Real.continuous_sqrt.continuousOn.mul
      (continuousOn_const.add continuousOn_id))
    intro x hx
    have h : 0 < x := P.positive hx
    change Real.sqrt x * (1 + x) ≠ 0
    positivity
  obtain ⟨s, hs, t, ht, hst⟩ := varies
  have h := continuous_constant P hI hc hs ht
  rcases lt_or_gt_of_ne hst with hlt | hgt
  · exact (projection_decreases (P.positive hs) hlt).ne h.symm
  · exact (projection_decreases (P.positive ht) hgt).ne h

/-- Each path can have its own finite matrix size, and the paths can
include constraints on the initial range of separations. -/
theorem no_projection_by_gram_tests (paths : ℕ → GramPath)
    (pos : I ⊆ Ioi 0) (hI : IsPreconnected I) (varies : I.Nontrivial)
    (radial : ∀ n s z w, (paths n).reports s z w → s*w = z^2)
    (covers : ∀ s ∈ I,
      ∃ n, (paths n).reports s (s*projection s) (s*(projection s)^2)) : False := by
  exact (no_projection hI varies).false
    ⟨pos, fun n => (paths n).reports, fun n _ _ _ _ _ _ => (paths n).mid, radial, covers⟩

end FinitePull
