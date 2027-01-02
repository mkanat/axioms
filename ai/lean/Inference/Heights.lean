import ReasonSpace.Language.Comparisons
import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.LinearAlgebra.Dimension.Constructions
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith

/-! Part III. Lower bound for arbitrary nesting. One extra coordinate
suffices to witness failure. Pin the judge and one farthest alternative,
then move any unpinned point beyond that alternative. -/

noncomputable section
namespace Inference.Heights

variable {I D : Type} [Fintype D]

open ReasonSpace (Term)

/-- Each coordinate of each mark is linear in the original coordinates. -/
def coord : Term I → (I → ℝ) →ₗ[ℝ] ℝ
  | .point i => LinearMap.proj i
  | .joint p q => (1/2 : ℝ) • (coord p + coord q)

structure Question (I : Type) where
  judge : Term I
  left : Term I
  right : Term I
  legal : ReasonSpace.Paper.Permitted judge left right

def squared (p : D → I → ℝ) (a b : Term I) :=
  ∑ d, (coord a (p d) - coord b (p d)) ^ 2

def score (p : D → I → ℝ) (q : Question I) :=
  squared p q.judge q.left - squared p q.judge q.right

def extend (p : D → I → ℝ) (t : I → ℝ) : Option D → I → ℝ
  | none => t
  | some d => p d

omit [Fintype D] in
theorem distinct (p : D → I → ℝ) (t : I → ℝ)
    (h : Function.Injective fun i d => p d i) :
    Function.Injective fun i d => extend p t d i := by
  intro i j eq
  exact h (funext fun d => congrFun eq (some d))

theorem extra (p : D → I → ℝ) (t : I → ℝ) (a b : Term I) :
    squared (extend p t) a b = (coord a t - coord b t)^2 + squared p a b := by
  unfold squared
  rw [Fintype.sum_option]
  rfl

theorem preserve (p : D → I → ℝ) (t : I → ℝ) (q : Question I)
    (h : coord q.left t = coord q.right t) :
    score (extend p t) q = score p q := by
  rw [score, extra, extra, h, add_sub_add_left_eq_sub, score]

open ReasonSpace.Term
variable [Fintype I] {k : ℕ}

/-- It is enough to require that extensions preserving even the exact
scores of the k questions preserve the individual weak comparisons.
Forcing all answers in arbitrary finite dimension implies this hypothesis. -/
theorem nested_lower (p : D → I → ℝ) (qs : Fin k → Question I)
    (force : ∀ t : I → ℝ, (∀ j, score (extend p t) (qs j) = score p (qs j)) →
      ∀ a b c : I, a ≠ b → a ≠ c → b ≠ c →
        squared p (.point a) (.point b) ≤ squared p (.point a) (.point c) →
        squared (extend p t) (.point a) (.point b) ≤
          squared (extend p t) (.point a) (.point c)) :
    Fintype.card I - 2 ≤ k := by
  classical
  by_cases small : Fintype.card I ≤ 2
  · omega
  obtain ⟨a⟩ := Fintype.card_pos_iff.mp (show 0 < Fintype.card I by omega)
  have ne : (Finset.univ.erase a).Nonempty :=
    Finset.card_pos.mp (by
      rw [Finset.card_erase_of_mem (Finset.mem_univ a), Finset.card_univ]
      omega)
  let d (i : I) := squared p (point a) (point i)
  obtain ⟨c,hc,far⟩ := Finset.exists_max_image _ d ne
  let rows : (I → ℝ) →ₗ[ℝ] (Fin k → ℝ) :=
    LinearMap.pi fun j => coord (qs j).left - coord (qs j).right
  let f := rows.prod ((coord (point a)).prod (coord (point c)))
  have inj : Function.Injective f := by
    rw [← LinearMap.ker_eq_bot, eq_bot_iff]
    intro t ht
    have zero : f t = 0 := ht
    change (rows t, t a, t c) = (0,0,0) at zero
    simp only [Prod.mk.injEq] at zero
    obtain ⟨hr,ha,hc'⟩ := zero
    change t = 0
    funext b
    change t b = 0
    by_contra nz
    have ba : b ≠ a := by rintro rfl; contradiction
    have bc : b ≠ c := by rintro rfl; contradiction
    let L := (d c - d b + 1) / t b
    have fix (j : Fin k) : score (extend p (L • t)) (qs j) = score p (qs j) := by
      apply preserve
      rw [map_smul,map_smul]
      have r : coord (qs j).left t - coord (qs j).right t = 0 := congrFun hr j
      rw [sub_eq_zero.mp r]
    have h := force _ fix a b c ba.symm (Finset.mem_erase.mp hc).1.symm bc
      (far b (by simp [ba]))
    rw [extra,extra] at h
    change ((L * t a - L * t b)^2 + d b) ≤ ((L * t a - L * t c)^2 + d c) at h
    rw [ha,hc', show L * t b = d c - d b + 1 from div_mul_cancel₀ _ nz] at h
    nlinarith [sq_nonneg (d c - d b + 1/2)]
  have bound := LinearMap.finrank_le_finrank_of_injective inj
  simp [Module.finrank_prod] at bound
  omega

end Inference.Heights
