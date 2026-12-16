import Knowing.MenuCost

/-!
# Explicit space for any menu

The bound depends only on the original number of positions and the
number of selector bits. In particular it is independent of the
exponent in the assumed polynomial-time comparator.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Batch Finset

def bitsSize (k : ℕ) := cells k k
def maskSize (r : ℕ) := cells r (duo r 1)
def fiberSize (k r : ℕ) := duo (cells k (duo k (maskSize r))) (maskSize r)
def menuSize (k r : ℕ) := cells (2^r) (fiberSize (k+1) (r+1))

section
variable {k r n : ℕ}

theorem bits_le (x : Bits k) (h : k ≤ n) : (put x).length ≤ bitsSize n := by
  refine le_trans (set_length (m:=n) (fun a _ => ?_)) (Nat.mul_le_mul_right _ ?_)
  · rw [length_fin]; exact a.isLt.le.trans h
  exact (card_le_univ _).trans (by simpa)

theorem mask_le (x : Masks r) : (put x).length ≤ maskSize r := by
  have b := table_size (f:=x) (m:=r) (n:=1)
    (fun a => by rw [length_fin]; exact a.isLt.le) (fun _ => le_rfl)
  rw [Fintype.card_fin] at b
  exact b

theorem fiber_le (b : Fiber k r) (h : k ≤ n) : (put b).length ≤ fiberSize n r := by
  have c := table_size (f:=b.matrix) (m:=n) (n:=maskSize r)
    (fun a => by rw [length_fin]; exact a.isLt.le.trans h) (fun _ => mask_le _)
  rw [Fintype.card_fin] at c
  have a : (put b.matrix).length ≤ cells n (duo n (maskSize r)) :=
    c.trans (Nat.mul_le_mul_right _ h)
  change (put (b.matrix,b.target)).length ≤ _
  rw [pair_length]
  have := mask_le b.target
  unfold fiberSize duo
  unfold duo at a
  omega

theorem menu_le (b : Menu k r) (h : k ≤ n) : (put b).length ≤ menuSize n r :=
  (set_length (s:=b.choices) (fun f _ => fiber_le f (Nat.succ_le_succ h))).trans
    (Nat.mul_le_mul_right _ b.few)

end

variable {I : Type} {e : I → Word} {k r : I → ℕ}

theorem Sized.bitsSize (h : Sized e k) : Sized e (fun i => Fast.bitsSize (k i)) :=
  h.cells h

theorem Sized.maskSize (h : Sized e r) : Sized e (fun i => Fast.maskSize (r i)) :=
  h.cells (h.duo (constSized 1))

theorem Sized.fiberSize (h : Sized e k) (t : Sized e r) :
    Sized e (fun i => Fast.fiberSize (k i) (r i)) :=
  (h.cells (h.duo t.maskSize)).duo t.maskSize

theorem E.menuSize (h : E e k) (t : E e r) (B : E e (fun i => 2^r i)) :
    Sized e (fun i => Fast.menuSize (k i) (r i)) :=
  B.bound.cells (h.succ.bound.fiberSize t.succ.bound)

end Knowing.Fast
