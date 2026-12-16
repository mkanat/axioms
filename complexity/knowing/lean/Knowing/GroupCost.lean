import Knowing.ProjectCost
import Knowing.Collapse

/-!
# Polynomial access to levels and groups of proposals

The test s ⊆ t.powerset checks each explicit row of s against t.
It does not build the power set of the prefix positions.
-/

noncomputable section
namespace Knowing.Shrink
open Hash Finset
open scoped Classical

theorem suffixes {k : ℕ} (l : List (Fin k)) :
    chain l = (range l.length).image (fun j => (l.drop j).toFinset) := by
  induction l with
  | nil => simp [chain]
  | cons a l ih =>
    ext x
    simp only [chain,ih,mem_insert,mem_image,mem_range,List.length_cons]
    constructor
    · rintro (rfl|⟨j,hj,rfl⟩)
      · exact ⟨0,Nat.zero_lt_succ _,by simp⟩
      exact ⟨j+1,Nat.succ_lt_succ hj,rfl⟩
    rintro ⟨_|j,hj,rfl⟩
    · simp
    exact .inr ⟨j,Nat.lt_of_succ_lt_succ hj,rfl⟩

end Knowing.Shrink

namespace Knowing.Fast
open Blocks Hash Finset Knowing.Shrink
open scoped Classical

variable {I : Type} {e : I → Word} {k r B : I → ℕ} {t : ∀ i, Bits (k i)}
  {s : ∀ i, Prefixes (k i)} {L : ∀ i, Lists (k i)}

theorem E.levels (h : E e k) : E e (fun i => Shrink.levels (k i)) := by
  have l := h.finset.ordered
  have z := l.size.range.image (f:=fun i j => ((Fast.ordered (univ : Bits (k i))).drop j).toFinset)
    (((l.over _).drop (item _ _)).set)
  exact z.congr fun _ => (suffixes _).symm

theorem E.cut (h : E e B) (hs : E e s) : E e (fun i => Shrink.cut (B i) (s i)) :=
  (hs.ordered.take h).set

theorem E.inPowerset (hs : E e s) (ht : E e t) :
    Test e (fun i => s i ⊆ (t i).powerset) := by
  have h := hs.forall_mem (p:=fun i v => v ⊆ t i)
    ((item _ _).subset (ht.over s))
  exact h.iff fun i => ⟨fun a _ b => mem_powerset.mpr (a _ b),
    fun a _ b => mem_powerset.mp (a b)⟩

theorem allProposals (p : Point e (fun i => lookup (L i))) (h : E e B) (ht : E e t) :
    E e (fun i => proposals (L i) (B i) (t i)) := by
  let u := fun i => range (2*B i+1)
  have a := ((fixed 2).mul h).succ.range
  exact a.biUnion (f:=fun i => L i (t i))
    ((p.over u).eval ((ht.over u).pair (item _ _)))

theorem groupsCost (p : Point e (fun i => lookup (L i)))
    (h : E e (fun i => 2^r i)) (ht : E e t) :
    E e (fun i => groups (L i) (r i) (t i)) := by
  have a := allProposals p h ht
  let u := fun i => proposals (L i) (2^r i) (t i)
  have b := item e u
  have good := a.filter (p:=fun i s => 2^r i ≤ s.card ∧ s ⊆ (t i).powerset)
    (((h.over u).le b.card).and (b.inPowerset (ht.over u)))
  exact good.image (f:=fun i => cut (2^r i)) ((h.over _).cut (item _ _))

theorem trialsCost (p : Point e (fun i => lookup (L i)))
    (h : E e (fun i => 2^(r i+1))) (hk : E e k) :
    E e (fun i => trials (L i) (r i)) :=
  (allProposals p h hk.finset).biUnion (f:=fun _ => id) (item _ _)

end Knowing.Fast
