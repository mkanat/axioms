import Knowing.GroupCost
import Knowing.MenuCost

/-! # Selecting a restriction that hits more than half of the printed groups -/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Batch Finset
open scoped Classical

variable {I : Type} {e : I → Word} {k r : I → ℕ} {t : ∀ i, Bits (k i)}
  {Q : ∀ i, Groups (k i)} {b : ∀ i, Fiber (k i) (r i)}

theorem E.remaining (hq : E e Q) (hr : E e r) (hb : E e b)
    (ok : ∀ i, Valid (r i) (t i) (Q i))
    (eq : ∀ i, (b i).matrix = limit (t i) (code id (Q i))) :
    E e (fun i => Hash.remaining (t i) (Q i) (b i)) := by
  let s := fun x : Σ i, ↥(Q i) => x.2.val
  have hit := (item e Q).exists_mem (p:=fun x a => value (b x.1).matrix a = (b x.1).target)
    ((((hr.over Q).over s).label ((hb.matrix.over Q).over s) (item _ _)).eq
      ((hb.target.over Q).over s))
  exact hq.filter (p:=fun i s => ¬ Hits (t i) (b i) s)
    (hit.iff fun x => (hit_iff _ _ (ok x.1) _ (eq x.1) x.2.property).symm).not

theorem E.assemble (h : E e (fun i => (b i).matrix))
    (z : E e (fun i => (b i).target)) : E e b := h.pair z

theorem E.chosenMatrix (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i))
    (ht : E e t) (hq : E e Q) :
    E e (fun i => limit (t i) (code (G:=Masks (r i)) id (Q i))) := by
  have d : Small e (fun i => Fin (k i)) := hk.finset
  have labels := hr.masks hB.bound
  have c := d.hashCode hr labels (A:=fun _ => id) hq (item e Q)
  exact d.limit hr ht c

theorem E.candidate {z : ∀ i, Masks (r i)}
    (m : E e (fun i => limit (t i) (code (G:=Masks (r i)) id (Q i)))) (hz : E e z)
    (ne : ∀ i, (Q i).Nonempty) (ok : ∀ i, Valid (r i) (t i) (Q i)) :
    E e (fun i => Hash.candidate (t i) (Q i) (ne i) (ok i) (z i)) := by
  apply E.assemble
  · exact m.congr fun _ => rfl
  exact hz.congr fun _ => rfl

theorem E.leftovers {z : ∀ i, Masks (r i)} (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i))
    (ht : E e t) (hq : E e Q) (hz : E e z)
    (ne : ∀ i, (Q i).Nonempty) (ok : ∀ i, Valid (r i) (t i) (Q i)) :
    E e (fun i => Hash.remaining (t i) (Q i) (Hash.candidate (t i) (Q i) (ne i) (ok i) (z i))) := by
  have c := E.candidate (hk.chosenMatrix hr hB ht hq) hz ne ok
  exact hq.remaining hr c ok (fun _ => rfl)

theorem E.useful (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i))
    (ht : E e t) (hq : E e Q) (ne : ∀ i, (Q i).Nonempty)
    (ok : ∀ i, Valid (r i) (t i) (Q i)) :
    E e (fun i => Hash.useful (t i) (Q i) (ne i) (ok i)) := by
  have labels := hr.masks hB.bound
  let Z := fun i => (univ : Finset (Masks (r i)))
  have left := (hk.over Z).leftovers (hr.over Z) (hB.over Z) (ht.over Z) (hq.over Z)
    (item e Z) (fun x => ne x.1) (fun x => ok x.1)
  have good := labels.sets.filter (p:=fun i z =>
      2*(Hash.remaining (t i) (Q i) (Hash.candidate (t i) (Q i) (ne i) (ok i) z)).card < (Q i).card)
      (((fixed 2).mul left.card).lt (hq.card.over Z))
  exact good.congr fun i => rfl

theorem E.pick (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i))
    (ht : E e t) (hq : E e Q) (ne : ∀ i, (Q i).Nonempty)
    (ok : ∀ i, Valid (r i) (t i) (Q i)) :
    E e (fun i => Hash.pick (t i) (Q i) (ne i) (ok i)) := by
  have m := hk.chosenMatrix hr hB ht hq
  have good := hk.useful hr hB ht hq ne ok
  have z := good.first (fun i => useful_ne _ _ (ne i) (ok i))
  exact E.assemble (m.congr fun _ => rfl) (z.congr fun _ => rfl)


theorem E.rest (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i))
    (ht : E e t) (hq : E e Q) (ne : ∀ i, (Q i).Nonempty)
    (ok : ∀ i, Valid (r i) (t i) (Q i)) :
    E e (fun i => Hash.remaining (t i) (Q i) (Hash.pick (t i) (Q i) (ne i) (ok i))) := by
  have z := (hk.useful hr hB ht hq ne ok).first (fun i => useful_ne _ _ (ne i) (ok i))
  exact hk.leftovers hr hB ht hq z ne ok

end Knowing.Fast
