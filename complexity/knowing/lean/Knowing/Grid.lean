import Knowing.Broadcast

/-! # A dense family of positive binary clauses -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical

variable {V F G : Type} [Fintype V] [DecidableEq V] [Field F] [Fintype G] [DecidableEq G]

omit [Fintype G] [DecidableEq V] in
private theorem crosses (u v : V → G) (site : V → V → G)
    (cap : ∀ g, 2*(fiber v g).card ≤ Fintype.card V) :
    Fintype.card V * Fintype.card V ≤
      2*((∑ j, (moving u (fun i => site i j)).card) + ∑ i, (moving v (site i)).card) := by
  have row (i : V) : Fintype.card V ≤ 2*((∑ j, if site i j ≠ u i then 1 else 0) +
      (moving v (site i)).card) := by
    have pt (j : V) : 1 ≤ (if v j = u i then 1 else 0) +
        ((if site i j ≠ u i then 1 else 0) + (if site i j ≠ v j then 1 else 0)) := by
      split_ifs <;> grind
    have h := sum_le_sum (s:=univ) fun j _ => pt j
    simp only [sum_add_distrib, sum_boole, Nat.cast_id, sum_const,card_univ,smul_eq_mul,mul_one] at h
    have c := cap (u i)
    unfold fiber at c
    simp only [sum_boole, Nat.cast_id, moving]
    omega
  have h := sum_le_sum (s:=univ) fun i _ => row i
  rw [sum_const,card_univ,smul_eq_mul,← mul_sum,sum_add_distrib,sum_comm] at h
  simpa only [moving,sum_boole,Nat.cast_id] using h

/-- The anchor is the truth table of each clause, on all inputs. For the
bound we only need locality when all bits on one side have been set to zero.
Even the common message on these restrictions can depend on which row or
column of the grid we intend to read. -/
theorem grid (P : Finset V → Finset V → V → V → F[X])
    (anchor : ∀ x y i j, (P x y i j).eval 0 = if i ∈ x ∨ j ∈ y then 1 else 0)
    {R L : ℕ} (deg : ∀ x y i j, (P x y i j).natDegree ≤ R)
    (width : Fintype.card V + 1 ≤ 2^L)
    (T : Finset F) (u v : F → V → G) (site : F → V → V → G) (r : F → ℕ)
    (A : ℕ) (pos : 0 < A)
    (cap : ∀ t ∈ T, ∀ g, 2*(fiber (u t) g).card ≤ A^2 ∧
      2*(fiber (v t) g).card ≤ A^2 ∧ 2*(fiber (v t) g).card ≤ Fintype.card V)
    (left : ∀ t ∈ T, ∀ j, Local (fun x i => P x ∅ i j) t (u t) (fun i => site t i j) (r t))
    (right : ∀ t ∈ T, ∀ i, Local (fun y j => P ∅ y i j) t (v t) (site t i) (r t)) :
    T.card * Fintype.card V ≤ 32*A*((∑ t ∈ T, r t) + 2*L*(Fintype.card V*R)) := by
  have col (j : V) := displacement (fun x i => P x ∅ i j) (by
      intro x i; simp [anchor]) (fun x i => deg x ∅ i j) width T u (fun t i => site t i j)
      r A pos (fun t ht g => (cap t ht g).1) (fun t ht => left t ht j)
  have row (i : V) := displacement (fun y j => P ∅ y i j) (by
      intro y j; simp [anchor]) (fun y j => deg ∅ y i j) width T v (fun t => site t i)
      r A pos (fun t ht g => (cap t ht g).2.1) (fun t ht => right t ht i)
  have c := sum_le_sum (s:=univ) fun j _ => col j
  have a := sum_le_sum (s:=univ) fun i _ => row i
  rw [sum_comm,sum_const,card_univ,smul_eq_mul] at c a
  have h := sum_le_sum fun t ht => crosses (u t) (v t) (site t) (fun g => (cap t ht g).2.2)
  rw [sum_const,smul_eq_mul,← mul_sum,sum_add_distrib] at h
  by_cases p : Fintype.card V = 0
  · simp [p]
  apply Nat.le_of_mul_le_mul_left _ (Nat.pos_of_ne_zero p)
  linarith

end Knowing.Deform
