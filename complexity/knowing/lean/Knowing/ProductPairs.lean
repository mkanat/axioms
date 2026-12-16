import Knowing.ProductWindow
import Knowing.PairCount

/-! # Four calls to a list circuit as a relation on two windows -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

abbrev Outputs := ℕ → ℕ → Finset ℕ

def subtractLists (m : ℕ) (Y Z : Finset ℕ) :=
  ((Y ×ˢ Z) ×ˢ (univ : Finset Bool)).image fun p =>
    digitWord m (difference m p.1.1 p.1.2 p.2)

/-- The common first operand runs over a single rectangle. For fixed
multipliers the only guesses besides answers are two incoming borrows. -/
def fourCalls (m : ℕ) (Y : Outputs) (x : Fin (2^m) → ℕ)
    (h t c d : ℕ) :=
  univ.biUnion fun i =>
    subtractLists m (Y (x i) (c+t)) (Y (x i) c) ×ˢ
      subtractLists m (Y (x i) (d+h*t)) (Y (x i) d)

def used (M j m : ℕ) (Y : Outputs) (x : Fin (2^m) → ℕ) (i : Fin (2^m)) :=
  (range M).filter fun a => window j m (a*x i) ∈ Y (x i) a

def fourTest (m : ℕ) (Y : Outputs) (x : Fin (2^m) → ℕ) (h t c d : ℕ) : Test (Fin m) :=
  fun u v => (u,v) ∈ fourCalls m Y x h t c d

variable {M m j t c d h Q : ℕ} {Y : Outputs} {x : Fin (2^m) → ℕ}

theorem pair_limit (few : ∀ u v, (Y u v).card ≤ Q) :
    (pairs (fourTest m Y x h t c d)).card ≤ 4*2^m*Q^4 := by
  have sub : pairs (fourTest m Y x h t c d) ⊆ fourCalls m Y x h t c d :=
    fun _ hv => (mem_filter.mp hv).2
  have per (i : Fin (2^m)) (a b : ℕ) :
      (subtractLists m (Y (x i) a) (Y (x i) b)).card ≤ Q*Q*2 := by
    refine card_image_le.trans ?_
    rw [card_product,card_product,card_univ,Fintype.card_bool]
    exact Nat.mul_le_mul_right _ (Nat.mul_le_mul (few _ _) (few _ _))
  refine (card_le_card sub).trans (card_biUnion_le.trans ?_)
  have high := sum_le_sum (s:=univ) fun i _ =>
    Nat.mul_le_mul (per i (c+t) c) (per i (d+h*t) d)
  simp only [card_product]
  refine high.trans_eq ?_
  rw [sum_const,card_univ,Fintype.card_fin,smul_eq_mul]
  ring

theorem sub_yes {x b t : ℕ}
    (plus : window j m ((b+t)*x) ∈ Y x (b+t)) (zero : window j m (b*x) ∈ Y x b) :
    digitWord m (window j m (t*x)) ∈ subtractLists m (Y x (b+t)) (Y x b) := by
  obtain ⟨e,eq⟩ := one_borrow m j (b*x) (t*x)
  exact mem_image.mpr ⟨((window j m ((b+t)*x),window j m (b*x)),e),
    mem_product.mpr ⟨mem_product.mpr ⟨plus,zero⟩,mem_univ _⟩,by rw [Nat.add_mul,eq]⟩

theorem four_yes (i : Fin (2^m))
    (hit : i ∈ commonInputs (used M j m Y x) h (t,c,d)) :
    fourTest m Y x h t c d (digitWord m (window j m (t*x i)))
      (digitWord m (window j m (h*(t*x i)))) := by
  obtain ⟨hc,hd,ha,hb⟩ := (mem_filter.mp hit).2
  rw [← Nat.mul_assoc]
  exact mem_biUnion.mpr ⟨i,mem_univ _,mem_product.mpr
    ⟨sub_yes (mem_filter.mp ha).2 (mem_filter.mp hc).2,
     sub_yes (mem_filter.mp hb).2 (mem_filter.mp hd).2⟩⟩

/-- Inputs with some close answer in the relation. -/
def haveAnswer (V : Test (Fin m)) [NeZero m] (s : Fin m) :=
  univ.filter fun z => ∃ v, V z v ∧ mismatch (move (rot s) z) v ≤ s.val

theorem many_yes [NeZero m] (s : Fin m) (M j : ℕ) :
    ((commonInputs (used M j m Y x) (2^s.val) (t,c,d)).image
      (fun i => window j m (t*x i))).card ≤
        (haveAnswer (fourTest m Y x (2^s.val) t c d) s).card := by
  refine card_le_card_of_injOn (digitWord m) ?_ ?_
  · intro v hv
    obtain ⟨i,hi,rfl⟩ := mem_image.mp hv
    exact mem_filter.mpr ⟨mem_univ _,_,four_yes _ hi,visible_bits ..⟩
  · intro a ha b hb eq
    obtain ⟨i,_,rfl⟩ := mem_image.mp ha
    obtain ⟨j,_,rfl⟩ := mem_image.mp hb
    exact number_unique (Nat.mod_lt _ (Nat.two_pow_pos _))
      (Nat.mod_lt _ (Nat.two_pow_pos _)) eq

end Knowing.Routing
