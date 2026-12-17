import Knowing.CheckSchedule
import Knowing.FormulaSAT

/-! # Keeping one input length after a polynomial-time reduction -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Fast Blocks Batch Hash

variable {m p n : ℕ}

def bucket (q : Requests m) (j : ℕ) : Bits m :=
  univ.filter fun i => (q i).length = j

theorem bin_pos (n : ℕ) : (range (n+1)).Nonempty := ⟨0,mem_range.mpr (by omega)⟩

def busiest (q : Requests m) (n : ℕ) :=
  argmin _ (bin_pos n) fun j => m - (bucket q j).card

theorem large_bucket {q : Requests m} (bound : ∀ i, (q i).length ≤ n) (many : (n+1)*p ≤ m) :
    busiest q n ≤ n ∧ p ≤ (bucket q (busiest q n)).card := by
  let f := fun j => m - (bucket q j).card
  refine ⟨Nat.le_of_lt_succ (mem_range.mp (mem_filter.mp (picked _ (has_minima (bin_pos n) f))).1),?_⟩
  have total : m = ∑ j ∈ range (n+1), (bucket q j).card := by
    refine (show m = (univ : Bits m).card by simp).trans
      (card_eq_sum_card_fiberwise (f:=fun i => (q i).length)
        (fun i _ => mem_range.mpr (Nat.lt_succ_of_le (bound i))))
  have max (j) (hj : j ∈ range (n+1)) :
      (bucket q j).card ≤ (bucket q (busiest q n)).card := by
    have le : m - (bucket q (busiest q n)).card ≤ m - (bucket q j).card :=
      least _ (bin_pos n) f j hj
    have lim : (bucket q j).card ≤ m := by simpa using card_le_univ (bucket q j)
    omega
  apply Nat.le_of_mul_le_mul_left _ (Nat.succ_pos n)
  refine many.trans (total.trans_le ((sum_le_sum max).trans_eq ?_))
  rw [sum_const,card_range,smul_eq_mul]

variable {I : Type} {e : I → Word} {m j n : I → ℕ} {q : ∀ i, Requests (m i)}

theorem bucket_time (hm : E e m) (hq : E e q) (hj : E e j) :
    E e (fun i => bucket (q i) (j i)) := by
  let U := fun i => (univ : Bits (m i))
  exact hm.finset.filter (p:=fun i x => (q i x).length = j i)
    (((hq.over U).apply (item _ _)).length.eq (hj.over U))

theorem busiest_time (hm : E e m) (hq : E e q) (hn : E e n) :
    E e (fun i => busiest (q i) (n i)) := by
  let U := fun i => range (n i+1)
  exact hn.succ.range.argmin (fun i => bin_pos (n i)) (f:=fun i j => m i - (bucket (q i) j).card)
    ((hm.over U).sub (bucket_time (hm.over U) (hq.over U) (item e U)).card)

theorem translate_time {x y : ∀ i, Masks (m i)} (hm : E e m) (hx : E e x) (hy : E e y) :
    E e (fun i => x i + y i) := by
  have X := (hx.ix m).apply (atIndex e m)
  have Y := (hy.ix m).apply (atIndex e m)
  refine functions hm ((X.test.choose Y.neg Y).congr fun z => ?_)
  simp only [Pi.add_apply]
  cases (x z.1 z.2) <;> cases (y z.1 z.2) <;> rfl

end Knowing.SparseParity
