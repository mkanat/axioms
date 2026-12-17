import Knowing.PairMargin
import Mathlib.Tactic.FieldSimp

/-! # Agreement with an advice-dependent predictor from small pairwise correlations -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

variable {W X I : Type} [Fintype X] {ρ : ℝ}

/-- An upper bound is enough off the diagonal. -/
structure Spread (f : W → X → ℝ) (ρ : ℝ) : Prop where
  nonneg : 0 ≤ ρ
  unit : ∀ w x, (f w x)^2 ≤ 1
  cross : ∀ w v, w ≠ v → ∑ x, f w x * f v x ≤ Fintype.card X * ρ

variable {f : W → X → ℝ}

def dot (a b : X → ℝ) := ∑ x, a x * b x

theorem Spread.energy (d : Spread f ρ) (S : Finset W) :
    ∑ x, (∑ w ∈ S, f w x)^2 ≤
      (Fintype.card X : ℝ) * S.card * (1 + ρ * S.card) := by
  let n := (Fintype.card X : ℝ)
  have self (w : W) : ∑ x, f w x * f w x ≤ n := by
    simpa [n,sq] using sum_le_sum (s := univ) (fun x _ => d.unit w x)
  have row (w : W) (hw : w ∈ S) :
      ∑ v ∈ S, ∑ x, f w x * f v x ≤ n * (1 + ρ * S.card) := by
    calc
      _ ≤ ∑ v ∈ S, ((if w = v then n else 0) + n * ρ) := by
        apply sum_le_sum
        intro v _
        by_cases e : w = v
        · subst v
          simp only [ite_true]
          exact (self w).trans (le_add_of_nonneg_right (mul_nonneg (by positivity) d.nonneg))
        · simpa [e,n] using d.cross w v e
      _ = _ := by simp [sum_add_distrib,hw]; ring
  calc
    _ = ∑ w ∈ S, ∑ v ∈ S, ∑ x, f w x * f v x := by
      simp only [sq,sum_mul,mul_sum]
      rw [sum_comm]
      apply sum_congr rfl
      intro w _
      rw [sum_comm]
      simp only [mul_comm]
    _ ≤ ∑ _w ∈ S, n * (1 + ρ * S.card) := sum_le_sum row
    _ = _ := by simp [n]; ring

private theorem charge {A n k b : ℝ} (hk : 0 ≤ k) (hn : 0 ≤ n) (h : 0 ≤ ρ)
    (bound : A^2 ≤ n^2 * k * (1 + ρ*k)) :
    2*b*A ≤ n*(1 + (ρ+b^2)*k) := by
  have main : (2*b*A)^2 ≤ (n*(1 + (ρ+b^2)*k))^2 := by
    have q := mul_le_mul_of_nonneg_left bound (sq_nonneg (2*b))
    linarith only [q,sq_nonneg (n*(1 + ρ*k - b^2*k))]
  have nonneg : 0 ≤ n*(1 + (ρ+b^2)*k) := by positivity
  nlinarith only [main,nonneg]

theorem Spread.group (d : Spread f ρ) (S : Finset W) (g : X → ℝ)
    (unit : ∀ x, (g x)^2 ≤ 1) (b : ℝ) :
    2*b*(∑ w ∈ S, dot (f w) g) ≤
      Fintype.card X * (1 + (ρ+b^2)*S.card) := by
  apply charge (by positivity) (by positivity) d.nonneg
  have upper : ∑ x, (g x)^2 ≤ (Fintype.card X : ℝ) := by
    simpa using sum_le_sum (s := univ) (fun x _ => unit x)
  have e : ∑ w ∈ S, dot (f w) g = ∑ x, (∑ w ∈ S, f w x) * g x := by
    simp only [dot,sum_mul]
    exact sum_comm
  rw [e]
  apply (sum_mul_sq_le_sq_mul_sq ..).trans
  apply (mul_le_mul (d.energy S) upper (sum_nonneg fun _ _ => sq_nonneg _)
    ((sum_nonneg fun _ _ => sq_nonneg _).trans (d.energy S))).trans
  exact le_of_eq (by ring)

variable [Fintype W] [Fintype I]

/-- The advice may be any function of the hidden word. The test used
after seeing the advice must be fixed independently of that word. -/
theorem Spread.advice (d : Spread f ρ) (pick : W → I) (g : I → X → ℝ)
    (unit : ∀ i x, (g i x)^2 ≤ 1) (b : ℝ) :
    2*b*(∑ w, dot (f w) (g (pick w))) ≤
      (Fintype.card X : ℝ) * (Fintype.card I + (ρ+b^2)*Fintype.card W) := by
  let S (i : I) := univ.filter (fun w => pick w = i)
  have split : ∑ w, dot (f w) (g (pick w)) =
      ∑ i, ∑ w ∈ S i, dot (f w) (g i) := by
    rw [← sum_fiberwise univ pick]
    exact sum_congr rfl fun i _ => sum_congr rfl fun w hw => by
      rw [(mem_filter.mp hw).2]
  rw [split,mul_sum]
  refine (sum_le_sum fun i _ => d.group (S i) (g i) (unit i) b).trans_eq ?_
  have count : ∑ i, ((S i).card : ℝ) = Fintype.card W := by
    rw [← Nat.cast_sum, ← card_univ]
    congr 1
    exact (card_eq_sum_card_fiberwise (f:=pick) (t:=univ) fun _ _ => mem_univ _).symm
  rw [← mul_sum,sum_add_distrib,← mul_sum,count]
  simp

theorem Spread.square [Nonempty W] [Nonempty X] (d : Spread f ρ)
    (pick : W → I) (g : I → X → ℝ) (unit : ∀ i x, (g i x)^2 ≤ 1) :
    (∑ w, dot (f w) (g (pick w)))^2 ≤ (Fintype.card X : ℝ)^2 *
      Fintype.card W * (Fintype.card I + ρ*Fintype.card W) := by
  let n := (Fintype.card X : ℝ)
  let m := (Fintype.card W : ℝ)
  have hn : 0 < n := Nat.cast_pos.mpr Fintype.card_pos
  have hm : 0 < m := Nat.cast_pos.mpr Fintype.card_pos
  let z := ∑ w, dot (f w) (g (pick w))
  have h := d.advice pick g unit (z/(n*m))
  change 2*(z/(n*m))*z ≤ n * (Fintype.card I + (ρ+(z/(n*m))^2)*m) at h
  change z^2 ≤ n^2*m*(Fintype.card I + ρ*m)
  field_simp at h
  linarith only [h]

end Knowing.MarkedOracle
