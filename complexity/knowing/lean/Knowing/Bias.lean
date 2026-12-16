import Knowing.AllPatterns

/-!
# All recurrences contain a distribution with small bias on every parity

The same multiset works for every nonempty subset of positions. It can
be chosen before we know the batch. Only the inclusion of its support
in the accepted answer sheets will require a hypothesis about P and NP.
-/

noncomputable section
namespace Knowing.Feedback
open Batch Hash Finset Pairs Polynomial
open scoped Classical

variable {m k : ℕ}

def BiasedAtMost (b : ℕ) {J : Type} [Fintype J] (x : J → Masks m) :=
  ∀ s : Bits m, s.Nonempty →
    (b:ℤ) * |∑ j, sign (parity s (x j))| ≤ (Fintype.card J:ℤ)

theorem balance (p : Masks k) (s : Bits m) :
    ∑ y : Masks k, sign (parity s (sequence p y)) =
      if value (labels m p) s = 0 then (Fintype.card (Masks k):ℤ) else 0 := by
  simpa only [sequence_parity,zero_dotProduct,
    show sign 0 = 1 from rfl,mul_one] using products (value (labels m p) s) 0

theorem fewZeros {F : Type} [Field F] [Fintype F] [Algebra (ZMod 2) F]
    (p : F → Masks k) (good : ∀ a, evaluate a (p a) = a^k)
    (hk : 0 < k) (s : Bits m) (ne : s.Nonempty) :
    (univ.filter (fun a => value (labels m (p a)) s = 0)).card ≤ m := by
  have nonzero : poly F s ≠ 0 := by
    intro eq
    exact ne.ne_empty (distinct F (by simpa [poly] using eq : poly F s = poly F ∅))
  apply le_trans _ (degree_le (F:=F) s)
  apply card_le_natDegree_of_forall_eval_eq_zero nonzero
  intro a ha
  have u := congrArg (evaluate (k:=k) a) (mem_filter.mp ha).2
  simpa only [poly,eval_finsetSum,eval_pow,eval_X,value,map_sum,labels,
    evaluate_row a _ (good a) hk,map_zero] using u

theorem bias_of_family {F : Type} [Field F] [Fintype F] [Algebra (ZMod 2) F]
    (b : ℕ) (hk : 0 < k) (room : b*m ≤ Fintype.card F)
    (p : F → Masks k) (good : ∀ a, evaluate a (p a) = a^k) :
    BiasedAtMost b (m:=m) (fun j : F × Masks k => sequence (p j.1) j.2) := by
  let J := F × Masks k
  let x := fun j : J => sequence (m:=m) (p j.1) j.2
  intro s ne
  let A := univ.filter (fun a : F => value (labels m (p a)) s = 0)
  have small : b*A.card ≤ Fintype.card F :=
    (Nat.mul_le_mul_left b (fewZeros p good hk s ne)).trans room
  have eq : (∑ j : J, sign (parity s (x j))) = (A.card:ℤ)*Fintype.card (Masks k) := by
    rw [Fintype.sum_prod_type]
    simp only [x,balance,← sum_filter,sum_const,nsmul_eq_mul]
    rfl
  change (b:ℤ) * |∑ j : J, sign (parity s (x j))| ≤ (Fintype.card J:ℤ)
  rw [eq,abs_of_nonneg (by positivity),← mul_assoc,Fintype.card_prod]
  exact_mod_cast Nat.mul_le_mul_right (Fintype.card (Masks k)) small

end Knowing.Feedback
