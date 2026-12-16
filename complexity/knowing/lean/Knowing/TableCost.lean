import Knowing.DeleteCost
import Knowing.VectorList

/-!
# The missing character can be computed in polynomial time

The number of positions is cubic in the supplied dimension. Each test
includes the cost of the signed integer entries and their determinants.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Finset Table Batch
open scoped Classical

variable {I : Type} {e : I → Word} {r d : I → ℕ}

theorem E.boolMul {a b : I → Bool} (u : E e a) (v : E e b) :
    E e (fun i => a i * b i) :=
  u.byBit (fun i t => t * b i) ((fixed false).congr fun i => by cases b i <;> rfl)
    (v.congr fun i => by cases b i <;> rfl)

theorem E.dot {a b : ∀ i, Masks (r i)} (h : E e r) (u : E e a) (v : E e b) :
    E e (fun i => a i ⬝ᵥ b i) := by
  let f := fun i => (univ : Finset (Fin (r i)))
  have j := item e f
  exact h.finset.parity (f:=fun i j => a i j * b i j)
    (((u.over f).apply j).boolMul ((v.over f).apply j))

theorem E.arity (h : E e d) : E e (fun i => Table.arity (d i)) :=
  (fixed 3).mul ((h.add (fixed 2)).clog.add (fixed 1))

theorem E.positions (h : E e d) : Small e (fun i => Position (d i)) := by
  apply h.arity.masks
  have t := ((h.add (fixed 2)).round.mul (fixed 2)).bound.pow 3
  apply t.le
  intro i
  rw [Table.arity,mul_comm 3,pow_mul,pow_succ 2 (Nat.clog 2 (d i+2))]

theorem E.slot (h : E e d) {a : ∀ i, Fin (d i)} (k : E e a) :
    E e (fun i => Table.slot (a i)) :=
  h.positions.atNumber (k.val.fin (n:=fun i => Fintype.card (Position (d i)))
    fun i => (a i).isLt.trans (space _))

theorem E.reserved (h : E e d) : E e (fun i => Table.reserved (d i)) := by
  let t := fun i => (univ : Finset (Fin (d i)))
  exact h.finset.image (f:=fun _ => Table.slot) ((h.over t).slot (item _ _))

variable {U : ∀ i, Features (d i)}

theorem E.featureRows (h : E e d) (u : E e U) :
    E e (fun i => Table.rows (U i)) := by
  let T := fun i => Position (d i)
  let n := fun x : Sigma T => d x.1
  apply h.positions.tabulate
  apply functions (h.up T)
  have x := (inner e T).ix n
  have y := atIndex (extra e T) n
  have marked := ((h.reserved.up T).ix n).mem x
  have here := x.eq (((h.up T).ix n).slot y)
  have v := (((u.up T).ix n).apply x).apply y
  exact marked.choose (here.choose (fixed (1:ℤ)) (fixed (0:ℤ)))
    (v.test.choose (fixed (1:ℤ)) (fixed (0:ℤ)))

variable {s : ∀ i, Finset (Masks (r i))} {y : ∀ i, Masks (r i)}
  {V : ∀ i, Masks (r i) → Fin (d i) → ℤ}

theorem E.combined (hd : E e d) (hr : E e r) (v : E e V) (a : E e s) (b : E e y) :
    E e (fun i => combine (V i) (s i) (signs (y i))) := by
  apply functions hd
  let t := fun x : Σ i, Fin (d i) => s x.1
  have j := item (indexed e d) t
  have p := ((hr.ix d).over t).dot j ((b.ix d).over t)
  have sign := p.test.choose (fixed (-1:ℤ)) (fixed (1:ℤ))
  have z := (((v.ix d).over t).apply j).apply ((atIndex e d).over t)
  exact (a.ix d).zsum (f:=fun x i => signs (y x.1) i * V x.1 i x.2) (sign.zmul z)

theorem E.augmented (hd : E e d) (hr : E e r) (v : E e V) (a : E e s) (b : E e y) :
    E e (fun i => Table.augmented (V i) (s i) (y i)) := by
  have z := hd.combined hr v a b
  have m := hd.moment v a
  let n := fun x : Σ i, Fin (d i) => d x.1
  have x := (atIndex e d).ix n
  have j := atIndex (indexed e d) n
  have both := (z.ix d).ix n
  apply writeMatrix hd
  exact (((m.ix d).ix n).cell x j).zadd ((both.apply x).zmul (both.apply j))

theorem E.reject (hd : E e d) (hr : E e r) (v : E e V) (a : E e s) (b : E e y) :
    Test e (fun i => Reject (V i) (s i) (y i)) := by
  have left := hd.det (hd.augmented hr v a b)
  have right := (hd.toInt.zadd (fixed 1)).zmul (hd.volume v a)
  apply (left.zle right).iff
  intro i
  rw [Reject,Fintype.card_fin]
  congr! 2

theorem E.missing (h : E e d) (u : E e U) : E e (fun i => Table.missing (U i)) := by
  let T := fun i => Position (d i)
  have v := h.featureRows u
  have s := h.positions.rest h v h.reserved
  have b := h.positions.select (p:=fun i => Reject (rows (U i)) (retained (U i)))
    ((h.up T).reject (h.arity.up T) (v.up T) (s.up T) (inner e T))
  exact b.first (fun _ => has_rejection (ends _).1)

end Knowing.Fast
