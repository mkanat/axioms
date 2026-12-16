import Knowing.Auxiliary
import Mathlib.Data.Fintype.Sigma

/-! # A finite game of errors on tests -/

noncomputable section
namespace Knowing.Advice
open Finset
open scoped Classical

variable {U J I : Type} [Fintype J] [Fintype I] {n K : ℕ}

def count (P : I → Prop) := ∑ i, if P i then 1 else 0

theorem count_card (P : I → Prop) [DecidablePred P] :
    count P = (univ.filter P).card := by
  rw [card_filter]
  exact sum_congr rfl fun i _ => by simp

theorem count_cap (P : I → Prop) : count P ≤ Fintype.card I := by
  rw [count_card, ← card_univ]
  exact card_filter_le ..

theorem count_mono {P Q : I → Prop} (h : ∀ i, P i → Q i) :
    count P ≤ count Q := by
  rw [count_card,count_card]
  exact card_le_card (monotone_filter_right _ (fun i _ => h i))

theorem count_swap (P : I → J → Prop) :
    (∑ i, count (P i)) = ∑ j, count (fun i => P i j) := by
  unfold count
  exact sum_comm

theorem count_union (P : I → J → Prop) :
    count (fun i => ∃ j, P i j) ≤ ∑ j, count (fun i => P i j) := by
  simp_rw [count_card]
  apply le_trans _ (card_biUnion_le (s:=univ) (t:=fun j => univ.filter fun i => P i j))
  apply card_le_card
  intro i hi
  obtain ⟨m,j,p⟩ := mem_filter.mp hi
  exact mem_biUnion.mpr ⟨j,mem_univ _,mem_filter.mpr ⟨m,p⟩⟩

def Learn (K : ℕ) (loss : U → J → Prop) :=
  ∀ (A : Type) [Fintype A] [Nonempty A] (draw : A → J),
    ∃ u, 4*K*count (fun i => loss u (draw i)) ≤ Fintype.card A

private theorem step [Nonempty J] {loss : U → J → Prop} (h : Learn K loss)
    (w : J → ℕ) (pos : ∀ j, 0 < w j) :
    ∃ u, 4*K*(∑ j, if loss u j then w j else 0) ≤ ∑ j, w j := by
  let A := Σ j, Fin (w j)
  let j := Classical.arbitrary J
  let _ : Nonempty A := ⟨⟨j,0,pos j⟩⟩
  obtain ⟨u,good⟩ := h A Sigma.fst
  refine ⟨u,?_⟩
  have e : count (fun i : A => loss u i.1) = ∑ j, if loss u j then w j else 0 := by
    unfold count A
    rw [Fintype.sum_sigma]
    refine sum_congr rfl fun j _ => ?_
    by_cases h : loss u j <;> simp [h]
  rw [e] at good
  simpa [A,Fintype.card_sigma] using good

private theorem pool [Nonempty J] {loss : U → J → Prop} (h : Learn K loss)
    (t : ℕ) :
    ∃ l : Fin t → U, (4*K)^t * (∑ j, 2^count (fun i => loss (l i) j)) ≤
      (4*K+1)^t * Fintype.card J := by
  induction t with
  | zero => exact ⟨Fin.elim0,by simp [count]⟩
  | succ t ih =>
    obtain ⟨l,ok⟩ := ih
    let w := fun j => 2^count (fun i => loss (l i) j)
    obtain ⟨u,good⟩ := step h w (fun _ => by unfold w; positivity)
    refine ⟨Fin.cons u l,?_⟩
    have e (j : J) : 2^count (fun i => loss ((Fin.cons u l : Fin (t+1) → U) i) j) =
        w j + (if loss u j then w j else 0) := by
      unfold w count
      rw [Fin.sum_univ_succ]
      simp only [Fin.cons_zero,Fin.cons_succ]
      by_cases y : loss u j <;> simp [y,pow_add,two_mul]
    simp_rw [e]
    have b : 4*K*((∑ j, w j)+(∑ j, if loss u j then w j else 0)) ≤
        (4*K+1)*∑ j, w j := by
      rw [mul_add,add_mul,one_mul]
      exact Nat.add_le_add_left good _
    rw [sum_add_distrib,pow_succ,pow_succ',mul_assoc]
    refine (Nat.mul_le_mul_left _ b).trans ?_
    rw [mul_left_comm, mul_assoc (4*K+1)]
    exact Nat.mul_le_mul_left _ ok

/-- Pass from a good response to every empirical distribution to one
multiset which rarely fails any particular test. -/
theorem minimax [Nonempty J] {loss : U → J → Prop} (h : Learn K loss)
    (p : 0 < K) :
    ∃ t : ℕ, 0 < t ∧ ∃ l : Fin t → U,
      ∀ j, K * count (fun i => loss (l i) j) < t := by
  let d := Fintype.card J
  have pd : 0 < d := Fintype.card_pos
  have size : Fintype.card J < 2^d := Nat.lt_two_pow_self
  obtain ⟨l,ok⟩ := pool h (2*K*d)
  refine ⟨_,by positivity,l,fun j => ?_⟩
  have scale := Auxiliary.twice (H:=4*K) (m:=2*K) (by omega) (by omega)
  have bound : (4*K+1)^(2*K*d) * Fintype.card J < (4*K)^(2*K*d)*2^(2*d) := by
    rw [pow_mul _ (2*K) d,pow_mul _ (2*K) d,pow_mul 2 2 d]
    refine lt_of_le_of_lt (Nat.mul_le_mul_right (Fintype.card J) (Nat.pow_le_pow_left scale d))
      (lt_of_lt_of_eq (Nat.mul_lt_mul_of_pos_left size (by positivity)) ?_)
    rw [mul_pow 2 _ d,show (2:ℕ)^2 = 2*2 by decide,mul_pow 2 2 d]
    rw [mul_right_comm, mul_comm]
  have single := single_le_sum (f:=fun j => 2^count (fun i => loss (l i) j))
    (fun _ _ => Nat.zero_le _) (mem_univ j)
  have v := lt_of_le_of_lt ((Nat.mul_le_mul_left _ single).trans ok) bound
  have z := Nat.lt_of_mul_lt_mul_left v
  have fewer : count (fun i => loss (l i) j) < 2*d := by
    by_contra! bad
    exact z.not_ge (Nat.pow_le_pow_right (by decide) bad)
  exact (Nat.mul_lt_mul_of_pos_left fewer p).trans_eq (by ring)

end Knowing.Advice
