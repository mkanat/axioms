import Knowing.BinaryAdd

/-! # Shift and add in binary and conversion from unary -/

noncomputable section
namespace Knowing.Fast
open Blocks Binary

variable {I : Type} {e : I → Word} {a b : I → ℤ} {n : I → ℕ}

theorem E.zmul (h : E e a) (k : E e b) : E e (fun i => a i * b i) := by
  let n := fun i => Binary.width (a i)
  let z := fun i j => high (a i) (n i - j) * b i
  let prev := fun x : Σ i, Fin (n i) => z x.1 x.2.val
  have first : E e (fun i => z i 0) := by
    apply (h.side.test.choose k.zneg (fixed (0:ℤ))).congr
    intro i
    rw [show z i 0 = high (a i) (n i) * b i from rfl,high_top le_rfl]
    split <;> ring
  have now := state (indexed e n) prev
  have off := (h.width.ix n).sub (atIndex e n).val.succ
  have bit := ((h.ix n).digit off).more prev
  have step := (now.zadd now).zadd (bit.test.choose ((k.ix n).more prev) (fixed (0:ℤ)))
  have next : E (given (indexed e n) prev) (fun x => z x.1 (x.2.val+1)) := by
    apply step.congr
    intro x
    let t := n x.1 - (x.2.val+1)
    have eq : n x.1 - x.2.val = t+1 := by
      have := x.2.isLt
      unfold t; omega
    change z x.1 x.2.val + z x.1 x.2.val +
      (if Binary.digit (a x.1) t then b x.1 else 0) = high (a x.1) t * b x.1
    rw [← attach_high (a x.1) t]
    unfold z
    rw [eq,Binary.attach]
    split <;> ring
  have size := ((constSized 10).mul ((h.width.bound.add k.width.bound).add (constSized 3)))
  have time := run z h.width first next size (by
    intro i j _
    rw [int_length]
    unfold z
    have h₁ := high_width (a i) (n i - j)
    have h₂ := width_mul (high (a i) (n i - j)) (b i)
    omega)
  exact time.congr fun _ => by simp [z,n,high_zero]

theorem E.toInt (h : E e n) : E e (fun i => (n i : ℤ)) := by
  let z := fun (_ : I) (k : ℕ) => (k : ℤ)
  have now := state (indexed e n) (fun x => z x.1 x.2.val)
  refine run z h (fixed (0:ℤ)) ((now.zadd (fixed (1:ℤ))).congr fun x => ?_)
    ((constSized 7).add ((constSized 3).mul h.bound)) ?_
  · simp [z]
  intro i j le
  rw [int_length]
  have u : Binary.width (z i j) ≤ n i :=
    width_of_lt (by simpa [z] using le.trans_lt (Nat.lt_two_pow_self (n:=n i)))
  omega

end Knowing.Fast
