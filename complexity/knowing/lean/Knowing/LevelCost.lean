import Knowing.CoverCost

/-!
# Computing the restrictions for all prefix levels

Compare a printed size to an exponential bound using a ceiling logarithm.
If some list is too large the whole input cube is already affordable.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset Knowing.Shrink
open scoped Classical

variable {I : Type} {e : I → Word} {k r d : I → ℕ} {L : ∀ i, Lists (k i)}

theorem E.ltPow {n : I → ℕ} (h : E e n) (hd : E e d) :
    Test e (fun i => n i < 2^d i) :=
  (h.succ.clog.le hd).iff fun _ => (Nat.clog_le_iff_le_pow (by decide : 1<2))

theorem E.nextPower (h : E e (fun i => 2^r i)) : E e (fun i => 2^(r i+1)) :=
  (h.mul (fixed 2)).congr fun _ => (pow_succ ..).symm

theorem byLevel (p : Point e (fun i => lookup (L i)))
    (h : E e (fun i => 2^r i)) :
    E (inside e (fun i => levels (k i))) (fun x => groups (L x.1) (r x.1 + 1) x.2.val) := by
  let a := fun i => levels (k i)
  exact groupsCost (e:=inside e a) (k:=fun x => k x.1) (t:=fun x => x.2.val)
    (L:=fun x => L x.1) (r:=fun x => r x.1 + 1)
    (p.over a) (h.nextPower.over a) (item e a)

theorem fitsCost (p : Point e (fun i => lookup (L i)))
    (hk : E e k) (h : E e (fun i => 2^r i)) (hd : E e d) :
    Test e (fun i => Fits (L i) (r i) (d i)) :=
  hk.levels.forall_mem (p:=fun i t => (groups (L i) (r i+1) t).card < 2^(d i))
    ((byLevel p h).card.ltPow (hd.over _))

theorem mapsCost (p : Point e (fun i => lookup (L i)))
    (hk : E e k) (hr : E e r) (h : E e (fun i => 2^r i)) (hd : E e d) :
    E e (fun i => maps (L i) (r i) (d i)) := by
  let a := fun i => levels (k i)
  exact hk.levels.biUnion
    (f:=fun i t => cover t (d i) (groups (L i) (r i+1) t) (well _ _ _))
    ((hk.over a).cover (hr.succ.over a) (h.nextPower.over a) (item e a) (byLevel p h)
      (hd.over a) (fun _ => well _ _ _))

theorem fallback (p : Point e (fun i => lookup (L i)))
    (hk : E e k) (h : E e (fun i => 2^r i))
    (big : ∀ i, ¬ Fits (L i) (r i) (d i)) (le : ∀ i, k i ≤ d i) :
    Small e (fun i => Bits (k i)) := by
  have all := hk.levels.biUnion (f:=fun i t => groups (L i) (r i+1) t) (byLevel p h)
  apply hk.allBits
  refine all.card.bound.le ?_
  intro i
  obtain ⟨t,ht,n⟩ := overflow _ _ _ (big i) (le i)
  rw [← strings]
  exact n.trans (card_le_card (fun _ hv => mem_biUnion.mpr ⟨t,ht,hv⟩))

end Knowing.Fast
