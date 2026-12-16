import Knowing.Bird
import Knowing.BinarySum

/-!
# Bit growth in the division-free determinant algorithm

A step sums at most twice the dimension in products. One factor is
always an entry of the original matrix. Bit widths therefore grow at
most linearly in the number of steps.
-/

noncomputable section
namespace Knowing.BinaryMatrix
open BirdDet.Spec Fast Binary Finset

abbrev Square (n : ℕ) := Matrix (Fin n) (Fin n) ℤ
variable {n : ℕ}

instance : Code (Square n) where
  put A := put (fun i j => A i j)
  inj := by
    intro A B eq
    have h : (fun i j => A i j) = (fun i j => B i j) := Code.inj eq
    exact Matrix.ext fun i j => congrFun (congrFun h i) j

def bounded (A : Square n) (a : ℕ) := ∀ i j, (A i j).natAbs ≤ 2^a

theorem fits_table {S T : Type} [Code S] [Fintype S] [Code T] (f : S → T) (i : S) :
    (put (f i)).length ≤ (put f).length := by
  have b := key_le (s:=graph f) (a:=(i,f i)) (mem_graph.mpr rfl)
  rw [pair_length] at b
  change _ ≤ (put (graph f)).length
  omega

theorem initial (A : Square n) : bounded A (put A).length := by
  intro i j
  have a := (fits_table (A i) j).trans (fits_table (fun i j => A i j) i)
  rw [int_length] at a
  apply (fit_width _).trans
  exact Nat.pow_le_pow_right (by decide) (Nat.le_trans (by omega) a)

theorem sum_le {f : Fin n → ℤ} (s : Finset (Fin n)) (m : ℕ) (h : ∀ j, (f j).natAbs ≤ m) :
    (∑ j ∈ s, f j).natAbs ≤ 2^n * m := by
  have c := card_le_univ s
  rw [Fintype.card_fin] at c
  refine (Int.natAbs_sum_le ..).trans ((sum_le_sum (g:=fun _ => m) (fun j _ => h j)).trans ?_)
  rw [sum_const,smul_eq_mul]
  exact Nat.mul_le_mul_right _ (c.trans (Nat.lt_two_pow_self (n:=n)).le)

theorem grows {A F : Square n} {a b : ℕ} (h : bounded A a) (k : bounded F b) :
    bounded (stepEntry A F) (b+(a+n+1)) := by
  intro i j
  rw [stepEntry_eq,Matrix.of_apply]
  apply (Int.natAbs_add_le ..).trans
  rw [Int.natAbs_mul,Int.natAbs_neg]
  have left := Nat.mul_le_mul (sum_le (Ioi i) (2^b) (fun j => k j j)) (h i j)
  have right := sum_le (f:=fun q => F i q * A q j) (Ioi i) (2^b * 2^a)
    (fun q => by rw [Int.natAbs_mul]; exact Nat.mul_le_mul (k i q) (h q j))
  refine (Nat.add_le_add left right).trans ?_
  simp only [pow_add,pow_one]
  exact le_of_eq (by ring)

theorem during (A : Square n) {a j : ℕ} (h : bounded A a) (le : j ≤ n) :
    bounded ((stepEntry A)^[j] A) (a+n*(a+n+1)) := by
  have each (i : ℕ) : bounded ((stepEntry A)^[i] A) (a+i*(a+n+1)) := by
    induction i with
    | zero => simpa
    | succ i ih =>
      rw [Function.iterate_succ_apply',Nat.succ_mul,← Nat.add_assoc]
      exact grows h ih
  exact fun i k => (each j i k).trans (Nat.pow_le_pow_right (by decide)
    (Nat.add_le_add_left (Nat.mul_le_mul_right _ le) _))

theorem length_bound {A : Square n} {a : ℕ} (h : bounded A a) :
    (put A).length ≤ cells n (duo n (cells n (duo n (7+3*(a+1))))) := by
  have keys (j : Fin n) : (put j).length ≤ n := by
    change (unary j.val).length ≤ _
    rw [length_unary]
    exact j.isLt.le
  have values (i j : Fin n) : (put (A i j)).length ≤ 7+3*(a+1) := by
    have le : width (A i j) ≤ a+1 := by
      apply width_of_lt
      rw [pow_succ]
      have := h i j
      have : 0 < 2^a := by positivity
      omega
    rw [int_length]
    omega
  have ht := table_size (f:=fun i j => A i j) keys (fun i => table_size (f:=A i) keys (values i))
  rw [Fintype.card_fin] at ht
  exact ht

end Knowing.BinaryMatrix
