import Knowing.SparseVote

/-! # Signed sums with a hidden set of active labels -/

noncomputable section
namespace Knowing.Probes
open Blocks Fast Finset
open scoped Classical

structure Atoms (T J : Type) where
  row : Word → Finset T
  label : Word → T → J
  weight : Word → T → ℤ

namespace Atoms

variable {T J : Type} [DecidableEq J] {a : Atoms T J} {x y : Word} {s : Finset J}

def contribution (a : Atoms T J) (x : Word) (j : J) : ℝ :=
  ∑ t ∈ a.row x, if j = a.label x t then (a.weight x t : ℝ) else 0

def gram (a : Atoms T J) (x y : Word) : ℤ :=
  ∑ t ∈ a.row x, ∑ u ∈ a.row y,
    if a.label x t = a.label y u then a.weight x t * a.weight y u else 0

def score (a : Atoms T J) (x : Word) (active : Finset J) : ℤ :=
  ∑ t ∈ a.row x, if a.label x t ∈ active then a.weight x t else 0

theorem pair_with (w : J → ℝ) (mem : ∀ t ∈ a.row x, a.label x t ∈ s) :
    ∑ j ∈ s, w j * a.contribution x j =
      ∑ t ∈ a.row x, w (a.label x t) * (a.weight x t : ℝ) := by
  simp only [contribution,mul_sum,mul_ite,mul_zero]
  rw [sum_comm]
  exact sum_congr rfl fun t ht => by simp [mem t ht]

theorem dot (mem : ∀ u ∈ a.row y, a.label y u ∈ s) :
    (a.gram x y : ℝ) = ∑ j ∈ s, a.contribution x j * a.contribution y j := by
  rw [pair_with _ mem,gram,sum_comm]
  simp only [Int.cast_sum,Int.cast_ite,Int.cast_mul,Int.cast_zero,contribution,sum_mul,
    ite_mul,zero_mul,eq_comm]

theorem reading (active : Finset J) (mem : ∀ t ∈ a.row x, a.label x t ∈ s) :
    ∑ j ∈ s, Sparse.bit (j ∈ active)*a.contribution x j = (a.score x active:ℝ) := by
  rw [pair_with _ mem,score,Int.cast_sum]
  refine sum_congr rfl fun t _ => ?_
  by_cases h : a.label x t ∈ active <;> simp [Sparse.bit,h]

theorem cost_limit (small : ∀ t ∈ a.row x, (a.weight x t).natAbs ≤ 1) :
    a.gram x x ≤ ((a.row x).card : ℤ)^2 := by
  have per (t) (ht : t ∈ a.row x) (u) (hu : u ∈ a.row x) :
      (if a.label x t = a.label x u then a.weight x t * a.weight x u else 0) ≤ (1:ℤ) := by
    split
    · have l := small t ht
      have r := small u hu
      have : (a.weight x t * a.weight x u).natAbs ≤ 1 := by
        rw [Int.natAbs_mul]
        exact Nat.mul_le_mul l r
      omega
    · decide
  exact (sum_le_sum fun t ht => sum_le_sum (per t ht)).trans_eq (by simp [sq])

theorem hidden_norm (active s : Finset J) :
    ∑ j ∈ s, Sparse.bit (j ∈ active)^2 ≤ (active.card:ℝ) := by
  have id (j : J) : Sparse.bit (j ∈ active)^2 = Sparse.bit (j ∈ active) := by
    by_cases h : j ∈ active <;> simp [Sparse.bit,h]
  simp_rw [id]
  have same (j : J) : Sparse.bit (j ∈ active) = if j ∈ active then (1:ℝ) else 0 := by
    by_cases h : j ∈ active <;> simp [Sparse.bit,h]
  simp only [same,← sum_filter,sum_const,nsmul_eq_mul,mul_one]
  exact Nat.cast_le.mpr (card_le_card (fun _ h => (mem_filter.mp h).2))


variable [Code T] [Code J]

theorem gram_cost (row : E raw a.row) (lab : Point raw a.label) (wt : Point raw a.weight) :
    Point raw a.gram := by
  let W := fun _ : Word => Word
  let e := extra raw W
  let p := fun x : Sigma W => a.row x.1
  let r := fun x : Σ i, ↥(p i) => a.row x.1.2
  have left := outer raw W
  have right := inner raw W
  have t := item e p
  have u := item (inside e p) r
  have h := ((lab.up W).over p).eval t
  have g := ((wt.up W).over p).eval t
  have b := (((lab.pull _ right).over p).over r).eval u
  have f := (((wt.pull _ right).over p).over r).eval u
  exact (row.up W).zsum (f:=fun x t => ∑ u ∈ a.row x.2,
    if a.label x.1 t = a.label x.2 u then a.weight x.1 t * a.weight x.2 u else 0)
    (((right.fromRaw row).over p).zsum (f:=fun x u =>
      if a.label x.1.1 x.2.val = a.label x.1.2 u then
        a.weight x.1.1 x.2.val * a.weight x.1.2 u else 0)
      (((h.over r).eq b).choose ((g.over r).zmul f) (fixed (0:ℤ))))

theorem kernel {D : Word → Bool}
    (row : E raw a.row) (lab : Point raw a.label) (wt : Point raw a.weight)
    (small : ∀ x t, t ∈ a.row x → (a.weight x t).natAbs ≤ 1)
    {bound : ℕ → ℕ} (cost : E unary bound)
    (active : ∀ n, ∃ H : Finset J, H.card ≤ bound n ∧
      ∀ x : Word, x.length ≤ n → a.score x H = Pairs.sign (D x)) :
    KernelTest D := by
  obtain ⟨b,time,cap⟩ := row.card.write.maxLength
  refine ⟨a.gram,gram_cost row lab wt,bound,_,cost,time.sq,fun n => ⟨?_,?_⟩⟩
  · intro x hx
    have le : (a.row x).card ≤ b n := by
      rw [← length_nat (a.row x).card]
      exact cap n x hx
    exact (cost_limit (small x)).trans (by exact_mod_cast Nat.pow_le_pow_left le 2)
  obtain ⟨H,lim,fit⟩ := active n
  let all := (Sparse.through n).biUnion fun w => (a.row w).image (a.label w)
  have has (x : Word) (hx : x.length ≤ n) (t : T) (ht : t ∈ a.row x) :
      a.label x t ∈ all :=
    mem_biUnion.mpr ⟨x,Sparse.mem_through.mpr hx,mem_image_of_mem _ ht⟩
  refine ⟨J,all,a.contribution,fun j => Sparse.bit (j ∈ H),(hidden_norm H all).trans
    (Nat.cast_le.mpr lim),fun x y _ hy => dot (has y hy),?_⟩
  intro x hx
  rw [reading H (has x hx),fit x hx]
  cases D x <;> norm_num [Pairs.sign]

end Atoms

end Knowing.Probes
