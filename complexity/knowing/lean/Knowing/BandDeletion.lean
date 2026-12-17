import Knowing.BandCost

/-! # Paying for the whole sequence of address deletions -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Fast

variable {I : Type} {e : I → Word}
  {m b h k j t : I → ℕ} {v : ∀ i, Board (m i)} {r : ∀ i, Bits (m i)}
  {u : I → Finset Word} {l : I → Loads} {a : I → Word}
  {p : ∀ i, Pool (m i)}

theorem degree_time (hv : E e v) (hr : E e r) (ha : E e a) :
    E e (fun i => degree (v i) (r i) (a i)) :=
  (hr.filter (p:=fun i x => a i ∈ v i x)
    (((hv.over r).apply (item e r)).mem (ha.over r))).card

theorem discard_time (hv : E e v) (hp : E e p) (ha : E e a) :
    E e (fun i => discard (v i) (p i) (a i)) := by
  let r := fun i => (p i).1
  have rows := hp.fst.filter (p:=fun i x => a i ∉ v i x)
    (((hv.over r).apply (item e r)).mem (ha.over r)).not
  exact rows.pair (hp.snd.erase ha)

theorem prune_time (hv : E e v) (hp : E e p) :
    E e (fun i => prune (v i) (p i)) := by
  let ok := fun i => (p i).2.Nonempty
  apply hp.snd.nonempty.cases
  · let g := fun i : Subtype ok => (p i.val).2
    have pick := (hp.snd.on ok).argmin (fun i => i.property)
      (f:=fun i => degree (v i.val) (p i.val).1)
      (degree_time ((hv.on ok).over g) ((hp.fst.on ok).over g) (item _ g))
    exact (discard_time (hv.on ok) (hp.on ok) pick).congr fun i =>
      by rw [prune,dite_eq_left i.property]
  exact (hp.on _).congr fun i => by rw [prune,dite_eq_right i.property]

theorem thin_time (hm : E e m) (hv : E e v) (hp : E e p) (ht : E e t) :
    E e (fun i => thin (v i) (p i) (t i)) := by
  let n := fun i => (p i).2.card - 2*t i
  let z := fun i j => repeatPrune (v i) (p i) j
  let prev := fun x : Σ i, Fin (n i) => z x.1 x.2.val
  have clock : E e n := hp.snd.card.sub ((fixed 2).mul ht)
  have step := prune_time ((hv.ix n).more prev) (state (indexed e n) prev)
  refine run z clock hp step (hm.bound.bitsSize.duo
    (hp.snd.card.bound.cells hp.snd.length_bound)) ?_
  intro i j _
  have first := bits_le (z i j).1 le_rfl
  have inc : (z i j).2 ⊆ (p i).2 := (keeps _ _ _).1.2.1
  have last := (set_length (fun _ h => key_le (inc h))).trans
    (Nat.mul_le_mul_right _ (card_le_card inc))
  rw [← Prod.mk.eta (p:=z i j),pair_length]
  unfold duo cells
  omega

theorem reduced_time (hm : E e m) (hv : E e v) (hr : E e r) (hl : Point e l)
    (hb : E e b) (hh : E e h) (hj : E e j)
    (hs : E e (fun i => scale (b i) (h i))) (lt : ∀ i, j i < h i) :
    E e (fun i => reduced (v i) (r i) (l i) (b i) (h i) (j i)) := by
  have time := scale_time hb hj (hs.bound.le fun i => scale_mono (b i) (lt i).le)
  have pool := initial_time hm hv hr hl hb hh hj hs lt
  have result := thin_time hm hv pool time
  exact result.fst.pair ((top_time (sites_time hm hv) hl time).union result.snd)

end Knowing.SparseParity
