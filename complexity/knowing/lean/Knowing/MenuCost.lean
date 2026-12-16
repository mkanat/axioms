import Knowing.PivotCost

/-!
# Computing a menu of affine restrictions

The first r bits select one of the printed maps. Unused indices reuse
the first map. The remaining bits fill the free positions. Only the
selector space is enumerated.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset
open scoped Classical

variable {I : Type} {e : I → Word} {k r : I → ℕ}
  {x : ∀ i, Bits (k i)} {s : ∀ i, Bits (r i)}
  {m : ∀ i, Menu (k i) (r i)}

theorem E.allBits (h : E e r) (size : Sized e (fun i => 2^r i)) :
    Small e (fun i => Bits (r i)) := by
  have u := h.finset.powerset (by simpa)
  exact u.congr fun i => by ext; simp

theorem Small.indexOf {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
    {a : ∀ i, T i} (d : Small e T) (ha : E e a) :
    E e (fun i => (orderAll (T i)).symm (a i)) :=
  d.sets.rank (fun _ => card_univ)
    (a:=fun i => ⟨a i,mem_univ _⟩) (ha.onSet (fun _ => mem_univ _))

theorem E.split (hx : E e x) (hk : E e k) (hr : E e r) (le : ∀ i, r i ≤ k i) :
    E e (fun i => Hash.split (le i) (x i)) := by
  let n := fun i => k i + 1 - (r i+1)
  let a := fun i => (univ : Bits (r i))
  let z := fun i => (univ : Bits (n i))
  have left := hr.finset.filter (p:=fun i j => (⟨j.val,j.isLt.trans_le (le i)⟩ : Fin (k i)) ∈ x i)
    ((hx.over a).mem ((item e a).val.fin (fun y => y.2.val.isLt.trans_le (le _))))
  have right := (hk.succ.sub hr.succ).finset.filter
    (p:=fun i j => (⟨r i+j.val,by have := j.isLt; omega⟩ : Fin (k i)) ∈ x i)
    ((hx.over z).mem (((hr.over z).add (item e z).val).fin (fun y => by
      have := y.2.val.isLt
      dsimp [n] at *
      omega)))
  apply (left.pair right).congr
  intro i
  apply Prod.ext
  · ext; simp [split_left]
  ext; simp [split_right]

theorem E.choices (hm : E e m) : E e (fun i => (m i).choices) := hm

theorem E.read (hm : E e m) (hs : E e s) (hr : E e r) (hB : E e (fun i => 2^r i)) :
    E e (fun i => ((m i).read (s i)).val) := by
  have z := (hr.allBits hB.bound).indexOf hs
  let p := fun i => ((orderAll (Bits (r i))).symm (s i)).val < (m i).choices.card
  apply (z.val.lt hm.choices.card).cases
  · have b := (z.val.on p).fin (n:=fun i => (m i.val).choices.card) (fun i => i.property)
    exact ((hm.choices.on p).number (fun _ => rfl) b).congr fun i => by
      dsimp only [Menu.read]
      split
      · rfl
      next ne => exact (ne i.property).elim
  exact ((hm.choices.on (fun i => ¬ p i)).first (fun i => (m i.val).some)).congr
    fun i => by
      dsimp only [Menu.read]
      split
      next h => exact (i.property h).elim
      rfl

theorem E.generate (hm : E e m) (hx : E e x) (hk : E e k) (hr : E e r)
    (hB : E e (fun i => 2^r i)) :
    E e (fun i => (m i).generate (x i)) := by
  have parts := hx.split hk hr (fun i => (m i).room)
  have selected := hm.read parts.fst hr hB
  have count : E e (fun i => 2^(r i+1)) := (hB.mul (fixed 2)).congr fun _ => (pow_succ ..).symm
  exact selected.output parts.snd hk.succ hr.succ count

end Knowing.Fast
