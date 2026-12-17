import Knowing.RareDraws
import Knowing.ParityDraws

/-! # Amplifying a fixed reply before taking a majority -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

open Knowing.Advice
variable {Ω : Type} [Fintype Ω] {k : ℕ}

def anyHit (P : Ω → Prop) (r : ℕ) (w : Fin r → Ω) := ∃ i, P (w i)

theorem many_misses (P : Ω → Prop) (pos : 0 < k)
    (often : Fintype.card Ω ≤ k*count P) :
    16*count (fun w => ¬ anyHit P (k*4) w) ≤ Fintype.card (Fin (k*4) → Ω) := by
  let miss := fun w => ¬ P w
  have sum : count miss + count P = Fintype.card Ω := by
    unfold count
    rw [← sum_add_distrib]
    refine Eq.trans (b:=∑ _ : Ω, (1:ℕ)) (sum_congr rfl fun i _ => ?_) (by simp)
    by_cases h : P i <;> simp [miss,h]
  have h := Knowing.SparseParity.avoid_bound (a:=count miss) (b:=count P)
    pos (sum.trans_le often) 4
  have eq : (fun w => ¬ anyHit P (k*4) w) = fun w => ∀ i : Fin (k*4), miss (w i) := by
    funext
    exact propext not_exists
  rw [eq,count_pi (fun _ => miss),prod_const,card_univ,Fintype.card_fun,Fintype.card_fin]
  rw [sum] at h
  exact h

theorem any_hit_upper (P : Ω → Prop) (n : ℕ) (low : 16*n*count P ≤ Fintype.card Ω) :
    16*count (anyHit P n) ≤ Fintype.card (Fin n → Ω) := by
  let g := fun i : Fin n => count (fun w : Fin n → Ω => P (w i))
  by_cases zero : Fintype.card Ω = 0
  · have empty := Fintype.card_eq_zero_iff.mp zero
    have none : ∀ w, ¬anyHit P n w := fun w ⟨i,_⟩ => isEmptyElim (w i)
    simp [count,none]
  apply Nat.le_of_mul_le_mul_left _ (Nat.pos_of_ne_zero zero)
  have big : count (anyHit P n) ≤ ∑ i, g i := count_union (fun (w : Fin n → Ω) i => P (w i))
  refine (Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ big)).trans ?_
  rw [mul_left_comm (Fintype.card Ω),mul_sum]
  have eq (i : Fin n) : Fintype.card Ω*g i = Fintype.card (Fin n → Ω)*count P :=
    marginal i P
  simp_rw [eq]
  rw [sum_const,card_univ,Fintype.card_fin,Nat.nsmul_eq_mul]
  refine le_trans ?_ (Nat.mul_le_mul_right _ low)
  exact le_of_eq (by ring)


/-- A reply must have an accepting certificate in at least half of the
batches. Any possible choice of the per-batch certificates is allowed. -/
def many (P : Ω → Prop) (n : ℕ) (w : Fin (2*n) → Ω) :=
  n ≤ #(univ.filter fun i => P (w i))

theorem half_rare (P : Ω → Prop) (low : 16*count P ≤ Fintype.card Ω) (n : ℕ) :
    2^(2*n) * count (many P n) ≤ Fintype.card (Fin (2*n) → Ω) := by
  have e := rare P low n (Fin (2*n))
  rw [Fintype.card_fin,show (16:ℕ)^n = 2^(2*n) * 2^(2*n) by
    rw [pow_mul,← mul_pow]; rfl,mul_assoc] at e
  rw [count_card]
  apply Nat.le_of_mul_le_mul_left _ (by positivity : 0 < 2^(2*n))
  have sub : (univ.filter (many P n)) ⊆ atLeast P (Fin (2*n)) n := by
    intro w hw
    exact mem_filter.mpr ⟨mem_univ _, (mem_filter.mp hw).2⟩
  exact le_trans (Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ (card_le_card sub))) e

theorem half_common (P : Ω → Prop)
    (high : 16*count (fun w => ¬P w) ≤ Fintype.card Ω) (n : ℕ) :
    2^(2*n) * count (fun w => ¬many P n w) ≤ Fintype.card (Fin (2*n) → Ω) := by
  refine le_trans (Nat.mul_le_mul_left _ (count_mono ?_)) (half_rare _ high n)
  intro w bad
  have total := card_filter_add_card_filter_not (s:=univ) (fun i => P (w i))
  rw [card_univ,Fintype.card_fin] at total
  unfold many at bad
  have lower : n ≤ #(univ.filter fun i => ¬P (w i)) := by omega
  unfold many
  convert! lower using 1
  congr 2


/-- A single public tape is good for every query, except for the union
of the bad-tape events. No independence between queries is needed. -/
theorem adaptive {Q : Type} [Fintype Q] (bad : Q → Ω → Prop)
    (n : ℕ) (queries : 16*Fintype.card Q ≤ 2^(2*n))
    (small : ∀ q, 2^(2*n) * count (bad q) ≤ Fintype.card Ω) :
    16*count (fun w => ∃ q, bad q w) ≤ Fintype.card Ω := by
  apply Nat.le_of_mul_le_mul_left _ (by positivity : 0 < 2^(2*n))
  have total := sum_le_sum (s:=univ) (fun q _ => small q)
  rw [← mul_sum,sum_const,card_univ,Nat.nsmul_eq_mul] at total
  rw [mul_left_comm]
  refine (Nat.mul_le_mul_left _ ((Nat.mul_le_mul_left _
    (count_union (fun w q => bad q w))).trans total)).trans ?_
  rw [← mul_assoc]
  exact Nat.mul_le_mul_right _ queries

end Knowing.PublicFilter
