import Knowing.CoverLoop
import Knowing.HitCost
import Knowing.MenuSize

/-! # Cost of covering many printed groups by a short list of maps -/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Batch Finset Knowing.Shrink
open scoped Classical

variable {I : Type} {e : I → Word} {k r d : I → ℕ} {t : ∀ i, Bits (k i)}
  {Q : ∀ i, Groups (k i)} {u : ∀ i, Record (t i) (r i)}

theorem E.advance (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i))
    (ht : E e t) (hu : E e u) :
    E e (fun i => Hash.advance (t i) (u i)) := by
  let ne := fun i => (u i).1.val.Nonempty
  have qs := hu.fst.getVal
  apply qs.nonempty.cases
  · let ok := fun i : Subtype ne => (u i.val).1.property
    have b := (hk.on ne).pick (hr.on ne) (hB.on ne) (ht.on ne)
      (qs.on ne) (fun i => i.property) ok
    have next := (hk.on ne).rest (hr.on ne) (hB.on ne) (ht.on ne)
      (qs.on ne) (fun i => i.property) ok
    have log := (hu.snd.on ne).insert b
    apply (next.pair log).transport
    intro i
    rw [Hash.advance,dite_eq_left i.property]
    rfl
  exact (hu.on (fun i => ¬ ne i)).congr (fun i => by rw [Hash.advance,dite_eq_right i.property])

theorem E.cover (hk : E e k) (hr : E e r) (hB : E e (fun i => 2^r i))
    (ht : E e t) (hq : E e Q) (hd : E e d)
    (ok : ∀ i, Valid (r i) (t i) (Q i)) :
    E e (fun i => Hash.cover (t i) (d i) (Q i) (ok i)) := by
  let U := fun i => Record (t i) (r i)
  let init := fun i => ((⟨Q i,ok i⟩,∅) : U i)
  have start : E e init := (hq.onSet (p:=fun i => Valid (r i) (t i)) ok).pair empty
  have step : Point e (fun i => Hash.advance (r:=r i) (t i)) :=
    (hk.up U).advance (hr.up U) (hB.up U) (ht.up U) (inner _ _)
  have bound := (hq.card.bound.cells hq.length_bound).duo
    (hd.bound.cells (hk.bound.fiberSize hr.bound))
  have done := fixed_step hd start step bound (by
    intro i j le
    let v := (Hash.advance (t i))^[j] (init i)
    obtain ⟨sub,out⟩ := sweep (t i) j (init i)
    have size : (put v.1.val).length ≤ cells (Q i).card (put (Q i)).length :=
      (set_length (fun _ h => key_le (sub h))).trans (Nat.mul_le_mul_right _ (card_le_card sub))
    have count : v.2.card ≤ d i := by
      dsimp only [v]
      rw [out]
      simp only [init,empty_union]
      exact (budget _ _ _ _).trans le
    have logs : (put v.2).length ≤ cells (d i) (fiberSize (k i) (r i)) :=
      (set_length (fun _ _ => fiber_le _ le_rfl)).trans (Nat.mul_le_mul_right _ count)
    change (put (v.1.val,v.2)).length ≤ _
    rw [pair_length]
    unfold duo
    omega)
  exact done.snd.congr fun i => (sweep (t i) (d i) (init i)).2.trans (empty_union _)

end Knowing.Fast
