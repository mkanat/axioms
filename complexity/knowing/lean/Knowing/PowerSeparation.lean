import Knowing.ShiftRows
import CslibFrontier.Foundations.Algebra.Polynomial.RootCount

/-!
# Separating any prescribed small collection of parity supports

A single field element avoids the roots of every difference of the
support polynomials. Its recurrence therefore assigns distinct binary
labels to all the supports. This is the powering argument of Alon,
Goldreich, Håstad and Peralta, used here for simultaneous injectivity.
-/

noncomputable section
namespace Knowing.Feedback
open Fast Batch Hash Finset Polynomial
open scoped Classical

variable {k m : ℕ} {F : Type} [Field F]

def poly (F : Type) [Field F] (s : Bits m) : F[X] := ∑ j ∈ s, X^j.val

theorem coeff (s : Bits m) (i : Fin m) :
    (poly F s).coeff i.val = if i ∈ s then 1 else 0 := by
  simp [poly,coeff_X_pow,Fin.val_inj]

theorem distinct (F : Type) [Field F] : Function.Injective (poly (m:=m) F) := by
  intro u v eq
  ext i
  have h := congrArg (fun p : F[X] => p.coeff i.val) eq
  simp only [coeff] at h
  by_cases hu : i ∈ u <;> by_cases hv : i ∈ v <;> simp_all

theorem degree_le (s : Bits m) : (poly F s).natDegree ≤ m := by
  apply natDegree_sum_le_of_forall_le
  exact fun i _ => by rw [natDegree_X_pow]; exact i.isLt.le

theorem separates [Fintype F] (A : Finset (Bits m))
    (room : A.card^2*m < Fintype.card F) :
    ∃ a : F, Set.InjOn (fun s : Bits m => ∑ j ∈ s, a^j.val) ↑A := by
  let g := fun p : Bits m × Bits m => poly F p.1 - poly F p.2
  let P := ∏ p ∈ A.offDiag, g p
  have ne : P ≠ 0 := prod_ne_zero_iff.mpr (fun p hp =>
    sub_ne_zero.mpr ((distinct F).ne (mem_offDiag.mp hp).2.2))
  have lim : P.natDegree ≤ A.card^2 * m := by
    refine (natDegree_prod_le A.offDiag g).trans ((sum_le_sum (g:=fun _ => m) ?_).trans ?_)
    · intro p _
      exact (natDegree_sub_le _ _).trans (max_le (degree_le _) (degree_le _))
    rw [sum_const,smul_eq_mul,offDiag_card,pow_two]
    exact Nat.mul_le_mul_right _ (Nat.sub_le ..)
  obtain ⟨a,_,good⟩ := exists_mem_eval_ne_zero_of_natDegree_lt (s:=univ) ne
    (lim.trans_lt (by simpa))
  refine ⟨a,fun s hs t ht same => ?_⟩
  by_contra bad
  apply good
  unfold P
  rw [eval_prod]
  apply prod_eq_zero (mem_offDiag.mpr ⟨hs,ht,bad⟩ : (s,t) ∈ A.offDiag)
  simpa [g,poly,eval_finsetSum,sub_eq_zero] using same

def labels (m : ℕ) (p : Masks k) := fun i : Fin m => row p i.val

theorem separates_labels (A : Finset (Bits m)) (hk : 0 < k) (room : A.card^2*m < 2^k) :
    ∃ p : Masks k, Set.InjOn (value (labels m p)) ↑A := by
  let F := GaloisField 2 k
  let _ : Fintype F := Fintype.ofFinite F
  have count : Fintype.card F = 2^k := by rw [← Nat.card_eq_fintype_card,GaloisField.card 2 k hk.ne']
  obtain ⟨a,inject⟩ := separates (F:=F) A (room.trans_eq count.symm)
  obtain ⟨p,good⟩ := exists_feedback a (GaloisField.finrank 2 hk.ne').le
  refine ⟨p,fun s hs t ht eq => inject hs ht ?_⟩
  have same := congrArg (evaluate a (k:=k)) eq
  simpa only [value,map_sum,labels,evaluate_row a p good hk] using same

end Knowing.Feedback
