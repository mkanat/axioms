import Knowing.FiniteMaps
import Mathlib.Data.Finset.Powerset

/-! # Enumerating a power set only when the output fits -/

noncomputable section
open Computability
namespace Knowing.Fast
open Blocks Finset
open scoped Classical

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]
  {s : ∀ i, Finset (T i)} {n : I → ℕ}

theorem length_nat (n : ℕ) : (put n).length = n := length_unary _
theorem length_fin {n : ℕ} (x : Fin n) : (put x).length = x.val := length_unary _

theorem E.pow_two (h : E e n) (size : Sized e (fun i => 2^n i)) :
    E e (fun i => 2^n i) := by
  let z := fun (_ : I) j => (2:ℕ)^j
  apply run z h (fixed 1) _ size
  · intro i j hj
    rw [length_nat]
    exact Nat.pow_le_pow_right (by decide) hj
  exact ((state (indexed e n) (fun x => z x.1 x.2.val)).mul (fixed 2)).congr
    fun _ => (_root_.pow_succ _ _).symm

private def start {A : Type} (s : Finset A) [Code A] (j : ℕ) :=
  ((ordered s).take j).toFinset

private theorem start_sub {A : Type} [Code A] (s : Finset A) (j : ℕ) :
    start s j ⊆ s :=
  fun _ h => mem_ordered.mp (List.mem_of_mem_take (List.mem_toFinset.mp h))

theorem E.powerset (h : E e s) (size : Sized e (fun i => 2^(s i).card)) :
    E e (fun i => (s i).powerset) := by
  let n := fun i => (Fast.ordered (s i)).length
  let z := fun i j => (start (s i) j).powerset
  have init : E e (fun i => z i 0) := by
    simpa only [z,start,List.take_zero,List.toFinset_nil,powerset_empty] using
      (empty (T:=T) (e:=e)).one
  let m := fun i => (s i).card * (2*(put (s i)).length+2)
  have cap : E e m := h.card.mul (((fixed 2).mul h.write.length).add (fixed 2))
  have bound : Sized e (fun i => 2^(s i).card*(2*m i+2)) :=
    size.mul (((fixed 2).mul cap).add (fixed 2)).bound
  have cost (i : I) (j : ℕ) (_ : j ≤ n i) :
      (put (z i j)).length ≤ 2^(s i).card*(2*m i+2) := by
    have le : (z i j).card ≤ 2^(s i).card := by
      rw [← card_powerset (s i)]
      exact card_le_card (powerset_mono.mpr (start_sub _ _))
    refine (set_length (m:=m i) ?_).trans (Nat.mul_le_mul_right _ le)
    intro u hu
    have sub := (mem_powerset.mp hu).trans (start_sub _ _)
    exact (set_length (fun _ h => key_le (sub h))).trans
      (Nat.mul_le_mul_right _ (card_le_card sub))
  let d := indexed e n
  let prev := fun x : Σ i, Fin (n i) => z x.1 x.2.val
  have step : E (given d prev) (fun x => z x.1 (x.2.val+1)) := by
    have now := state d prev
    have a := h.ordered.entry.more prev
    have b := now.image (f:=fun x y => Insert.insert ((Fast.ordered (s x.1)).get x.2) y)
      ((item (given d prev) prev).insert (a.over prev))
    refine (now.union b).congr fun x => ?_
    have lt : x.2.val < (Fast.ordered (s x.1)).length := x.2.isLt
    simp only [prev,z,start,List.take_succ_eq_append_getElem lt,List.toFinset_append]
    simp [powerset_insert]
  have out := run z h.ordered.size init step bound cost
  exact out.congr fun i => by
    have eq : start (s i) (Fast.ordered (s i)).length = s i := by
      ext; simp only [start,List.take_length,List.mem_toFinset,mem_ordered]
    simp only [z,eq]

end Knowing.Fast
