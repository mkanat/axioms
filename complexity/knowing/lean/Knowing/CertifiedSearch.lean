import Knowing.CheckedStage
import Knowing.CheckedRestriction
import Knowing.ComparableClass

/-!
# From checked lists to a check of unsatisfiability

A successful run preserves existence in both directions at every
stage. Its final empty search is a certificate about the initial input.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset
open scoped Classical

variable {I : Type} {e : I → Word} {k r n d : I → ℕ} {v : I → Word → Bool} {cert : Bool}

theorem Point.checkedTransition (ev : Point e v) (comp : CertifiedLists cert)
    (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i)) (hn : E e n) (hd : E e d)
    (many : ∀ i, k i+1 ≤ d i) (room : ∀ i, (k i+1)*d i ≤ 2^r i)
    {w : I → ℕ} (eq : ∀ i, w i = k i+1) :
    Can cert (extra e (fun i => Status (w i) (r i) (n i))) (fun x => ¬solvable (v x.1) x.2)
      (A:=fun x => Status (k x.1) (r x.1) (n x.1+1))
      (fun x s => solvable (v x.1) s ↔ solvable (v x.1) x.2) := by
  rw [show w = fun i => k i+1 from funext eq]
  let D := fun i => Chain (k i+1) (r i) (n i)
  let B := fun i => Chain (k i) (r i) (n i+1)
  have step := (ev.up D).checkedShrink comp (inner e D) (hk.up D) (hr.up D)
    (hB.up D) (hn.up D) (hd.up D) (fun x => many x.1) (fun x => room x.1)
  exact Can.stage (A:=D) (B:=B) (p:=fun i => possible (v i)) (q:=fun i => possible (v i)) step

def Prove (cert : Bool) (e : I → Word) (p : I → Prop) :=
  Can cert e p (A:=fun _ => Bool) (fun i _ => p i)

theorem Prove.iff {p q : I → Prop} (h : Prove cert e p) (eq : ∀ i, p i ↔ q i) :
    Prove cert e q := Can.weaken h (fun i => (eq i).mpr) (fun i _ => (eq i).mp)

theorem Point.checkedSearch (ev : Point e v) (comp : CertifiedLists cert)
    (hd : E e d) (hr : E e r) (hB : E e (fun i => 2^r i))
    (room : ∀ i, d i ^ 2 ≤ 2^r i) :
    Prove cert e (fun i => ¬possible (v i) (Chain.blank (d i) (r i))) := by
  let T := fun i j => Status (d i-j) (r i) j
  let start := fun i => Stage.next (Chain.blank (d i) (r i))
  let goal := fun i => solvable (v i) (start i)
  let P := fun i j (x : T i j) => ¬solvable (v i) x
  let R := fun i j (x : T i j) => solvable (v i) x ↔ goal i
  have init : E e (fun i => Chain.blank (d i) (r i)) := by
    apply (fixed ([] : Word)).transport
    intro i
    change [] = pack (Chain.tapes _)
    simp [Chain.tapes,pack]
  have size := hd.bound.cells (hd.menuSize hr hB)
  have bound := (constSized (e:=e) 1).duo (size.add (constSized 1))
  have path : Can cert e (fun i => ¬goal i) (A:=fun i => T i (d i))
      (fun i => R i (d i)) := by
    refine Can.loop (T:=T) hd (start:=start) init.next bound
      (fun i j hj u => Stage.size u (fun a => a.size (by omega))) P R
      (fun _ => Iff.rfl) ?_
    have j := (atIndex e d).val
    let k := fun x : moment d => d x.1-(x.2.val+1)
    have few (x : moment d) : k x+1 ≤ d x.1 := by
      have := x.2.isLt
      unfold k
      omega
    have wide (x : moment d) : (k x+1)*d x.1 ≤ 2^r x.1 :=
      (Nat.mul_le_mul_right _ (few x)).trans ((pow_two _).symm.le.trans (room x.1))
    have work := (ev.ix d).checkedTransition comp ((hd.ix d).sub j.succ)
      (hr.ix d) (hB.ix d) j (hd.ix d) few wide (w:=fun x => d x.1 - x.2.val)
      (fun x => by have := x.2.isLt; omega)
    exact work.weaken (fun _ a => a) (fun _ _ same =>
      ⟨fun no => mt same.mp no,fun prev => same.trans prev⟩)
  exact Can.finish (goal:=goal) (p:=fun i x => solvable (v i) x) path
    (ev.terminal (k:=fun i => d i-d i) (fun _ => Nat.sub_self _) hr hB hd)

theorem Point.proveEmpty {f : ∀ i, Bits (d i) → Bool}
    (h : Point e f) (comp : CertifiedLists cert) (hd : E e d) :
    Prove cert e (fun i => ¬∃ a, f i a = true) := by
  obtain ⟨v,ev,ok⟩ := h.binary
  have t := ev.checkedSearch comp hd hd.sq.clog hd.sq.round
    (fun _ => Nat.le_pow_clog (by decide) _)
  refine t.iff fun i => not_congr ?_
  change (∃ a : Bits (d i), v i (put a) = true) ↔ _
  simp only [ok]

end Knowing.Fast
