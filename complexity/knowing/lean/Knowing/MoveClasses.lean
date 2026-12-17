import Knowing.MovedPairs
import Mathlib.Algebra.BigOperators.Ring.Finset

/-! # Partition the fixed graph sum by permutation support size -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open Equiv MulAction

variable {V : Type} [Fintype V] {a : ℕ}

def batch (V : Type) [Fintype V] (a : ℕ) :=
  (univ : Finset (Perm V)).filter fun p => (moved p).card = a

def listMoved (p : ↥(batch V a)) : Fin a ≃ ↥(moved p.val) :=
  Fintype.equivOfCardEq (by simpa using (mem_filter.mp p.property).2.symm)

def names (p : ↥(batch V a)) (i : Fin a) : V × V :=
  ((listMoved p i).val,p.val (listMoved p i).val)

theorem from_names {p q : ↥(batch V a)} (h : names p = names q) {x : V}
    (hx : p.val x ≠ x) : p.val x = q.val x := by
  let t : ↥(moved p.val) := ⟨x,mem_filter.mpr ⟨mem_univ _,hx⟩⟩
  obtain ⟨i,hi⟩ := (listMoved p).surjective t
  have e := congrFun h i
  have first : x = (listMoved q i).val := by
    simpa only [names,hi,t] using congrArg Prod.fst e
  have second : p.val x = q.val (listMoved q i).val := by
    simpa only [names,hi,t] using congrArg Prod.snd e
  exact second.trans (congrArg q.val first.symm)

theorem few_names (V : Type) [Fintype V] (a : ℕ) :
    (batch V a).card ≤ (Fintype.card V ^ 2)^a := by
  have inj : Function.Injective (names (V:=V) (a:=a)) := by
    intro p q h
    apply Subtype.ext
    ext x
    by_cases hp : p.val x = x
    · by_cases hq : q.val x = x
      · exact hp.trans hq.symm
      exact (from_names h.symm hq).symm
    exact from_names h hp
  simpa [Fintype.card_fun,sq] using Fintype.card_le_of_injective _ inj

def mass (V : Type) [Fintype V] (a : ℕ) :=
  ∑ p ∈ batch V a, Fintype.card (fixedBy (Graph V) p)

theorem one_batch (V : Type) [Fintype V] (a b : ℕ)
    (room : 4*b+2 ≤ Fintype.card V) :
    mass V a * (2^b)^a ≤ (Fintype.card V^2)^a * Fintype.card (Graph V) := by
  unfold mass
  rw [sum_mul,← pow_mul]
  have le := sum_le_sum (s := batch V a) (fun p hp =>
    show Fintype.card (fixedBy (Graph V) p) * 2^(b*a) ≤ Fintype.card (Graph V) by
      rw [← (mem_filter.mp hp).2]
      exact fewer p room)
  rw [sum_const,Nat.nsmul_eq_mul] at le
  exact le.trans (Nat.mul_le_mul_right _ (few_names V a))

end Knowing.Unnamed
