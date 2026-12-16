import Knowing.KernelClass

/-!
# A query set as a vector, with a bias coordinate

Represent "more than c members" by a weight of -2 per member and
a bias of 2c+1. Only the dot product of the two query vectors has
to be computed. Counting a query twice would change the reduction.
-/

noncomputable section
namespace Knowing.Sparse
open Blocks Fast Finset
open scoped Classical

abbrev Queries := Word → Finset Word

def lifted (s : Finset Word) := insert (none : Option Word) (s.image some)

def bit (p : Prop) : ℝ := if p then 1 else 0

def weights (A : Word → Bool) : Option Word → ℝ
  | none => 1
  | some a => -2 * bit (A a = true)

def features (q : Finset Word) (c : ℕ) : Option Word → ℝ
  | none => 2*c+1
  | some a => bit (a ∈ q)

def kernel (q : Queries) (c : Word → ℕ) (x y : Word) : ℤ :=
  (2*(c x:ℤ)+1)*(2*(c y:ℤ)+1) + ((q x ∩ q y).card:ℤ)

theorem lift_sum (s : Finset Word) (f : Option Word → ℝ) :
    ∑ a ∈ lifted s, f a = f none + ∑ a ∈ s, f (some a) := by
  rw [lifted,sum_insert (by simp),sum_image (by exact (Option.some_injective Word).injOn)]

theorem bit_sum (s : Finset Word) (p : Word → Prop) [DecidablePred p] :
    ∑ a ∈ s, bit (p a) = ((s.filter p).card : ℝ) := by
  have e (a : Word) : bit (p a) = if p a then (1:ℝ) else 0 := by
    by_cases h : p a <;> simp [bit,h]
  simp only [e,← sum_filter]
  simp

theorem count_filter (s t : Finset Word) (sub : t ⊆ s) (p : Word → Prop) [DecidablePred p] :
    ∑ a ∈ s, bit (p a) * bit (a ∈ t) = ((t.filter p).card : ℝ) := by
  have e (a : Word) : bit (p a) * bit (a ∈ t) = bit (a ∈ t ∧ p a) := by
    by_cases h : a ∈ t <;> simp [bit,h]
  simp only [e,bit_sum]
  have same : s.filter (fun a => a ∈ t ∧ p a) = t.filter p := by
    ext a
    simp only [mem_filter]
    exact ⟨fun h => h.2,fun h => ⟨sub h.1,h⟩⟩
  rw [same]

theorem norm_weights (s : Finset Word) (A : Word → Bool) :
    ∑ a ∈ lifted s, weights A a ^ 2 = 1 + 4 * ((s.filter (fun a => A a)).card:ℝ) := by
  have e (a : Word) : weights A (some a) ^ 2 = 4 * bit (A a = true) := by
    cases h : A a <;> norm_num [weights,bit,h]
  rw [lift_sum]
  simp only [e,← mul_sum,bit_sum]
  simp [weights]

theorem product (q : Queries) (c : Word → ℕ) (s : Finset Word) (x y : Word)
    (le : q y ⊆ s) :
    (kernel q c x y : ℝ) =
      ∑ a ∈ lifted s, features (q x) (c x) a * features (q y) (c y) a := by
  rw [lift_sum]
  simp only [features,count_filter s (q y) le (fun a => a ∈ q x),filter_mem_eq_inter]
  rw [inter_comm (q y)]
  simp [kernel]

theorem margin (q : Finset Word) (c : ℕ) (A : Word → Bool) (b : Bool)
    {s : Finset Word} (le : q ⊆ s) (ok : b = true ↔ c < (q.filter fun a => A a).card) :
    1 ≤ (Pairs.sign b : ℝ) * ∑ a ∈ lifted s, weights A a * features q c a := by
  rw [lift_sum]
  simp only [weights,features,one_mul,mul_assoc,← mul_sum,count_filter s q le (fun a => A a)]
  by_cases h : b = true
  · have u : (c:ℝ)+1 ≤ ((q.filter fun a => A a).card : ℝ) := by exact_mod_cast ok.mp h
    simp [Pairs.sign,h]; linarith
  have u : ((q.filter fun a => A a).card : ℝ) ≤ c := by exact_mod_cast le_of_not_gt (mt ok.mpr h)
  simp [Pairs.sign,h]; linarith

end Knowing.Sparse
