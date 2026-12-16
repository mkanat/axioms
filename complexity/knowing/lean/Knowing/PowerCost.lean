import Knowing.BitMatrices

/-! # Computing one bit by repeated squaring -/

noncomputable section
namespace Knowing.Fast
open Blocks Batch Feedback
open scoped Classical

variable {I : Type} {e : I → Word} {k r : I → ℕ} {A : ∀ i, Square (k i)}
  {z : ∀ i, Masks (r i)}

theorem E.bitPower (h : E e k) (clk : E e r) (m : E e A) (data : E e z) :
    E e (fun i => A i ^ Feedback.index (z i)) := by
  let t := fun i j => A i ^ partialAddress (z i) j
  let prev := fun x : Σ i, Fin (r i) => t x.1 x.2.val
  have top := (clk.ix r).sub (atIndex _ _).val.succ
  have idx := top.fin (n:=fun x => r x.1) (fun x => by have := x.2.isLt; omega)
  have digit := ((data.ix r).apply idx).more prev
  have now := state (indexed e r) prev
  have size := (h.ix r).more prev
  have double := size.bitMatMul now now
  have next := digit.test.choose (size.bitMatMul double ((m.ix r).more prev)) double
  have init : E e (fun i => t i 0) := h.bitIdentity.congr fun i => by
    simp [t,partialAddress]
  have bound := h.bound.cells (h.bound.duo h.bound.maskSize)
  refine run t clk init (next.congr fun x => ?_) bound (fun _ _ _ => Feedback.bound _)
  dsimp only [t,prev]
  rw [partialAddress,dite_eq_left x.2.isLt,two_mul,pow_add,pow_add]
  split <;> simp_all only [pow_zero,pow_one,mul_one]

theorem bit_cost : Point unary Feedback.bit := by
  let S := fun r => Masks r × Masks r
  have n : E unary (fun i => i) := input unary
  have r := n.up S
  have k := r.div (fixed 2)
  have x := inner unary S
  have key := r.keyHalves x.snd
  have powers := k.bitPower r (k.bitShift key.fst) x.fst
  exact k.dot (k.applyRow powers k.bitInitial) key.snd

end Knowing.Fast
