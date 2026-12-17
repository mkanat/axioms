import Knowing.BandRelation

/-! # Polynomial-time selection by ranks, without computing exponential weights -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Fast

variable {I : Type} {e : I → Word}
  {m b h k j t : I → ℕ} {v : ∀ i, Board (m i)} {r : ∀ i, Bits (m i)}
  {u : I → Finset Word} {l : I → Loads} {a : I → Word}

theorem sites_time (hm : E e m) (hv : E e v) :
    E e (fun i => sites (v i)) :=
  hm.finset.biUnion (f:=v) ((hv.over _).apply (item _ _))

theorem order_time (hu : E e u) (hl : Point e l) (ha : E e a) :
    E e (fun i => orderCount (u i) (l i) (a i)) :=
  (hu.filter (p:=fun i c => l i (a i) ≤ l i c)
    (((hl.eval ha).over u).le ((hl.over u).eval (item e u)))).card

theorem top_time (hu : E e u) (hl : Point e l) (ht : E e t) :
    E e (fun i => top (u i) (l i) (t i)) :=
  hu.filter (p:=fun i c => orderCount (u i) (l i) c ≤ t i)
    ((order_time (hu.over u) (hl.over u) (item e u)).le (ht.over u))

theorem scale_time (hb : E e b) (hj : E e j)
    (price : Sized e (fun i => scale (b i) (j i))) :
    E e (fun i => scale (b i) (j i)) :=
  (hb.mul hj.succ).pow_two price

theorem band_time (hu : E e u) (hl : Point e l) (hb : E e b) (hj : E e j)
    (hs : E e (fun i => scale (b i) (h i))) (lt : ∀ i, j i < h i) :
    E e (fun i => band (u i) (l i) (b i) (j i)) := by
  have hi := scale_time hb hj.succ (hs.bound.le fun i => scale_mono (b i) (lt i))
  have lo := scale_time hb hj (hs.bound.le fun i => scale_mono (b i) (lt i).le)
  exact (top_time hu hl hi).diff (top_time hu hl lo)

theorem light_time (hv : E e v) (hr : E e r) (hu : E e u) (hh : E e h) :
    E e (fun i => light (v i) (r i) (u i) (h i)) := by
  have A := ((hv.over r).apply (item e r)).inter (hu.over r)
  exact hr.filter (p:=fun i x => (v i x ∩ u i).card ≤ h i) (A.card.le (hh.over r))

theorem initial_time (hm : E e m) (hv : E e v) (hr : E e r) (hl : Point e l)
    (hb : E e b) (hh : E e h) (hj : E e j)
    (hs : E e (fun i => scale (b i) (h i))) (lt : ∀ i, j i < h i) :
    E e (fun i => initial (v i) (r i) (l i) (b i) (h i) (j i)) := by
  have band := band_time (sites_time hm hv) hl hb hj hs lt
  exact (light_time hv hr band hh).pair band

theorem winners_time (hm : E e m) (hv : E e v) (hr : E e r) (hl : Point e l)
    (hb : E e b) (hh : E e h) (hs : E e (fun i => scale (b i) (h i))) :
    E e (fun i => winners (v i) (r i) (l i) (b i) (h i)) := by
  let J := fun i => range (h i)
  have pool := initial_time (hm.over J) (hv.over J) (hr.over J) (hl.over J)
    (hb.over J) (hh.over J) (item e J) (hs.over J) (fun x => mem_range.mp x.2.property)
  exact hh.range.filter (p:=fun i j => 4*scale (b i) (h i)^2 ≤
    (initial (v i) (r i) (l i) (b i) (h i) j).1.card)
      ((((fixed 4).mul hs.sq).over J).le pool.fst.card)

end Knowing.SparseParity
