import Knowing.Stages
import Mathlib.Tactic.Ring

/-!
# Amplifying a small advantage with a list of monotone voters

All weights and costs in this argument are natural numbers. The pair (x,y)
wants x to collect strictly more votes than y. A correct vote decreases
its relative weight, an incorrect vote increases it.
-/

noncomputable section
namespace Knowing.Inversions.Votes
open Finset Matching
open scoped Classical

variable {X I : Type} {K q : ℕ}

def votes (l : List (Signal X)) (x : X) := (l.map (fun f => bit (f x))).sum

@[simp] theorem empty (x : X) : votes [] x = 0 := rfl
@[simp] theorem add (f : Signal X) (l : List (Signal X)) (x : X) :
    votes (f::l) x = bit (f x) + votes l x := rfl

theorem limit (l : List (Signal X)) (x : X) : votes l x ≤ l.length := by
  induction l with
  | nil => simp
  | cons f l ih =>
    simp only [add,List.length_cons]
    have := bit_le (f x)
    omega

def scale (q : ℕ) := q * (q+1)
def factor (q : ℕ) (x y : Prop) := (q + bit (¬x)) * (q + bit y)

def cost (q : ℕ) (x y : X) : List (Signal X) → ℕ
  | [] => 1
  | f :: l => factor q (f x) (f y) * cost q x y l

private theorem balance (x y : X) (l : List (Signal X)) :
    (q+1)^votes l x * q^votes l y * cost q x y l =
    scale q ^ l.length * ((q+1)^votes l y * q^votes l x) := by
  induction l with
  | nil => simp [cost]
  | cons f l ih =>
    simp only [cost,add,List.length_cons,pow_add,pow_one]
    rw [show ∀ a b c d e h : ℕ, a*b*(c*d)*(e*h) = (a*c*e)*(b*d*h) from
      by intros; ring,ih]
    by_cases a : f x <;> by_cases b : f y <;> simp [factor,bit,a,b,scale] <;> ring

theorem win {x y : X} {l : List (Signal X)} (pos : 0 < q)
    (small : cost q x y l < scale q ^ l.length) : votes l y < votes l x := by
  by_contra! lose
  have le : (q+1)^votes l x * q^votes l y ≤ (q+1)^votes l y * q^votes l x := by
    obtain ⟨d,e⟩ := Nat.exists_eq_add_of_le lose
    rw [e,pow_add,pow_add,← mul_assoc,mul_right_comm (_ ^ votes l x) (_ ^ d)]
    exact Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (by omega) _)
  have p : 0 < (q+1)^votes l x * q^votes l y :=
    Nat.mul_pos (Nat.pow_pos (by omega)) (Nat.pow_pos pos)
  have lt := Nat.mul_lt_mul_of_pos_left small p
  rw [balance,mul_comm (_ * _ : ℕ) (scale q ^ l.length)] at lt
  exact lt.not_ge (Nat.mul_le_mul_left _ le)

/-- Each useful comparison earns q, while a reversed one costs q+1. -/
theorem local_bound (q : ℕ) (x y : Prop) :
    factor q x y + (q+1) * bit x ≤ scale q + 1 + (q+1) * bit y := by
  by_cases a : x <;> by_cases b : y <;> simp [factor,scale,bit,a,b] <;>
    simp only [mul_add,add_mul,mul_one,one_mul] <;> omega

variable [Fintype I]

def score (f : I → Signal X) (x : X) := ∑ i, bit (f i x)

theorem average {x y : X} {f : I → Signal X}
    (h : K * score f y + Fintype.card I < K * score f x) :
    ∑ i, factor (2*K) (f i x) (f i y) ≤ (scale (2*K)-1) * Fintype.card I := by
  have pos : 0 < K := by by_contra! le; simp [Nat.eq_zero_of_le_zero le] at h
  have a := sum_le_sum (s:=univ) (fun i _ => local_bound (2*K) (f i x) (f i y))
  rw [sum_add_distrib,sum_add_distrib,← mul_sum,← mul_sum,sum_const,card_univ,
    nsmul_eq_mul,Nat.cast_id,mul_comm (Fintype.card I)] at a
  change (∑ i, factor (2*K) (f i x) (f i y)) + (2*K+1)*score f x ≤
    (scale (2*K)+1)*Fintype.card I + (2*K+1)*score f y at a
  have lt : score f y < score f x := by
    by_contra! le
    have := Nat.mul_le_mul_left K le
    omega
  have b : 1 ≤ scale (2*K) := Nat.mul_pos (by omega) (by omega)
  rw [add_mul,add_mul,add_mul,one_mul,one_mul,one_mul,mul_assoc,mul_assoc (2:ℕ) K] at a
  rw [Nat.sub_mul,one_mul]
  omega

end Knowing.Inversions.Votes
