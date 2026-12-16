import Knowing.GreedyCost
import Knowing.Pointwise

/-!
# The cost of eliminating one label at a time

An answer may be arbitrary. The time bound uses only the number of
starting candidates and the fact that subsequent rounds delete entries.
-/

noncomputable section
namespace Knowing.Hash
open Finset
open scoped Classical

variable {I G : Type} [AddCommGroup G] [Fintype G] [Fintype I]
  [Fast.Code G] [Fast.Code I] (R : Reply I G) (t : Finset I)

def deleteRound (C : Finset (Finset I)) :=
  if Fintype.card G ^ 2 ≤ C.card then
    let c : I → G := single C
    C.filter (fun b => R (limit t c) ≠ value c b)
  else C

theorem iter_prune (n : ℕ) (C : Finset (Finset I)) :
    (deleteRound R t)^[n] C = prune R t n C := by
  induction n generalizing C with
  | zero => rfl
  | succ n ih =>
    rw [Function.iterate_succ_apply,ih,prune,deleteRound]
    split
    · rfl
    next small =>
      suffices stable : (deleteRound R t)^[n] C = C by rw [← ih]; exact stable
      exact Function.iterate_fixed (show deleteRound R t C = C by simp [deleteRound,small]) _

theorem never_grows (n : ℕ) (C : Finset (Finset I)) :
    ((deleteRound R t)^[n] C).card ≤ C.card := by
  induction n with
  | zero => exact le_rfl
  | succ n ih =>
    rw [Function.iterate_succ_apply',deleteRound]
    split
    · exact (card_filter_le ..).trans ih
    exact ih

end Knowing.Hash

namespace Knowing.Fast
open Blocks Batch Hash Finset
open scoped Classical

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
  {r : I → ℕ} {R : ∀ i, Reply (T i) (Masks (r i))} {t : ∀ i, Finset (T i)}
  {C : ∀ i, Finset (Finset (T i))}

theorem Point.deleteRound (p : Point e R) (d : Small e T) (h : E e r)
    (hr : Small e (fun i => Masks (r i))) (ht : E e t) (hc : E e C) :
    E e (fun i => Hash.deleteRound (R i) (t i) (C i)) := by
  have c := d.singleHash h hr hc
  have ans := p.eval (d.limit h ht c)
  have bad := (ans.over C).eq ((h.over C).label (c.over C) (item _ _))
  have keep := hc.filter (p:=fun i a => R i (limit (t i) (single (C i))) ≠
    value (single (G:=Masks (r i)) (C i)) a) bad.not
  apply ((hr.card.sq.le hc.card).choose keep hc).congr
  intro i
  unfold Hash.deleteRound
  split
  · ext
    simp
  rfl

theorem Point.prune (p : Point e R) (d : Small e T) (h : E e r)
    (hr : Small e (fun i => Masks (r i))) (ht : E e t) (hc : E e C)
    {n : I → ℕ} (steps : E e n) :
    E e (fun i => Hash.prune (R i) (t i) (n i) (C i)) := by
  let U := fun i => Finset (Finset (T i))
  have one : Point e (fun i => Hash.deleteRound (R i) (t i)) :=
    (p.up U).deleteRound (d.sets.up U) (h.up U) (hr.sets.up U) (ht.up U) (inner _ _)
  obtain ⟨_,size,le⟩ := d.listSize hc.card.bound
  have done := fixed_step steps hc one size (fun i j _ => le _ _ (never_grows (R i) (t i) j _))
  exact done.congr fun _ => iter_prune ..

end Knowing.Fast
