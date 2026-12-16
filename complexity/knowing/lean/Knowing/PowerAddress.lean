import Knowing.ShiftRows

/-!
# Short addresses for positions in a binary recurrence

An address has the same number of bits as the label. To compute a
power of a matrix we scan from high bits to low bits. Only the matrix,
never the unary expansion of the address, need be written.
-/

noncomputable section
namespace Knowing.Feedback
open Fast Batch
open scoped Classical

variable {r k : ℕ}

def addr (r n : ℕ) : Masks r := fun i => n.testBit i.val

def partialAddress (z : Masks r) : ℕ → ℕ
  | 0 => 0
  | j+1 => 2*partialAddress z j + if h : j < r then
      (if z ⟨r-(j+1),by omega⟩ then 1 else 0) else 0

def index (z : Masks r) := partialAddress z r

theorem index_addr {n : ℕ} (h : n < 2^r) : index (addr r n) = n := by
  have high (j : ℕ) (hj : j ≤ r) : partialAddress (addr r n) j = n / 2^(r-j) := by
    induction j with
    | zero => simp [partialAddress,Nat.div_eq_of_lt h]
    | succ j ih =>
      rw [partialAddress,dite_eq_left (show j < r from hj),ih (by omega),
        show r-j = r-(j+1)+1 by omega,pow_succ,← Nat.div_div_eq_div_mul,addr,
        Nat.testBit_eq_decide_div_mod_eq]
      simp
      split <;> omega
  simpa [index] using high r le_rfl

def left (y : Masks r) (i : Fin (r/2)) := y ⟨i.val,by omega⟩

def right (y : Masks r) (i : Fin (r/2)) := y ⟨r/2+i.val,by omega⟩

def bit : Patterns := fun _ a => row (left a.2) (index a.1) ⬝ᵥ right a.2

theorem allPairs {r k : ℕ} (len : r/2 = k) (p y : Masks k) :
    ∃ a : Masks r, ∀ z : Masks r, bit r (z,a) = row p (index z) ⬝ᵥ y := by
  subst k
  let a := fun i : Fin r => if h : i.val < r/2 then p ⟨i.val,h⟩
    else if t : i.val-r/2 < r/2 then y ⟨i.val-r/2,t⟩ else false
  have l : left a = p := by funext i; simp [left,a,i.isLt]
  have u : right a = y := by
    funext i
    simp [right,a,i.isLt]
  exact ⟨a,fun z => by simp only [bit,l,u]⟩

end Knowing.Feedback

namespace Knowing.Fast
open Blocks Batch Feedback
open scoped Classical

variable {I : Type} {e : I → Word} {r n : I → ℕ} {y : ∀ i, Masks (r i)}

theorem E.addr (h : E e r) (a : E e n) : E e (fun i => Feedback.addr (r i) (n i)) := by
  have d := (a.toInt.ix r).digit (atIndex _ _).val
  apply functions h
  apply d.congr
  intro x
  simp [Feedback.addr,Binary.digit,Binary.mag,Binary.side]

theorem E.keyHalves (h : E e r) (a : E e y) :
    E e (fun i => (Feedback.left (y i),Feedback.right (y i))) := by
  let n := fun i => r i/2
  have t := h.div (fixed 2)
  have low : E (indexed e n) (fun x => (⟨x.2.val,by have := x.2.isLt; unfold n at *; omega⟩ :
      Fin (r x.1))) := (atIndex e n).val
  have high : E (indexed e n) (fun x => (⟨n x.1+x.2.val,by have := x.2.isLt; unfold n at *; omega⟩ :
      Fin (r x.1))) := (t.ix n).add (atIndex e n).val
  exact (functions t ((a.ix n).apply low)).pair (functions t ((a.ix n).apply high))

end Knowing.Fast
