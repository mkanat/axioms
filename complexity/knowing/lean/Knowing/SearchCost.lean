import Knowing.SearchStep

/-!
# From logarithmic comparability to unrestricted existential search

Fix the number of iterations and the selector width at the start.
The state is either the answer or a chain of previously chosen menus.
The iteration bound is uniform over all histories, including ones for
which no witness exists.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset
open scoped Classical

variable {I : Type} {e : I → Word} {r d : I → ℕ} {v : I → Word → Bool}

theorem Point.search (ev : Point e v) (comp : ListsOutputs)
    (hd : E e d) (hr : E e r) (hB : E e (fun i => 2^r i))
    (room : ∀ i, d i ^ 2 ≤ 2^r i) :
    Test e (fun i => possible (v i) (Chain.blank (d i) (r i))) := by
  let T := fun i j => Status (d i-j) (r i) j
  let goal := fun i j (x : T i j) => solvable (v i) x
  let size := hd.bound.cells (hd.menuSize hr hB)
  have init : E e (fun i => Chain.blank (d i) (r i)) := by
    apply (fixed ([] : Word)).transport
    intro i
    change [] = pack (Chain.tapes _)
    simp [Chain.tapes,pack]
  let start := fun i => Stage.next (Chain.blank (d i) (r i))
  have bound := (constSized (e:=e) 1).duo (size.add (constSized 1))
  refine decide_loop (T:=T) hd (init:=start) init.next goal ?_ ?_ bound ?_
  · have j := (atIndex e d).val
    let k := fun x : Σ i, Fin (d i) => d x.1-(x.2.val+1)
    have few (x : Σ i, Fin (d i)) : k x+1 ≤ d x.1 := by
      have := x.2.isLt
      unfold k
      omega
    have wide (x : Σ i, Fin (d i)) : (k x+1)*d x.1 ≤ 2^r x.1 :=
      (Nat.mul_le_mul_right _ (few x)).trans ((pow_two _).symm.le.trans (room x.1))
    exact (ev.ix d).transition comp ((hd.ix d).sub j.succ) (hr.ix d) (hB.ix d) j (hd.ix d)
      few wide (w:=fun x => d x.1 - x.2.val) (fun x => by have := x.2.isLt; omega)
  · exact ev.terminal (k:=fun i => d i-d i) (fun _ => Nat.sub_self _) hr hB hd
  intro i j hj u
  exact Stage.size u (fun a => a.size (by omega))

/-- A single total polynomial-time test for a varying family of
arbitrary Boolean witness predicates. No uniqueness is needed here. -/
theorem Point.exists_bits {f : ∀ i, Bits (d i) → Bool}
    (h : Point e f) (comp : ListsOutputs) (hd : E e d) :
    Test e (fun i => ∃ a, f i a = true) := by
  obtain ⟨v,ev,ok⟩ := h.binary
  have answer := ev.search comp hd hd.sq.clog hd.sq.round (fun _ => Nat.le_pow_clog (by decide) _)
  apply answer.iff
  intro i
  change (∃ a : Bits (d i), v i (put a) = true) ↔ _
  simp only [ok]

end Knowing.Fast
