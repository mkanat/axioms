import Knowing.ParallelTable
import Knowing.Prune

/-! # All parity questions can fit where arbitrary predicates cannot -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

abbrev Message (q b : ℕ) := Fin q × Fin b → Bool
abbrev MaskKey (q b : ℕ) := Fin q × (Fin b → Bool)

variable {q b : ℕ}

def maskBank (x : Message q b) : Finset (MaskKey q b) :=
  univ.filter fun p => (∑ j, p.2 j * x (p.1,j)) = true

def parities (q : ℕ) (S : Finset (Fin q)) := ∑ i : Fin q, decide (i ∈ S)

theorem block_parity (q b : ℕ) :
    Fintype.card (Message q b) = 2^(q*b) ∧
    (∀ x : Message q b, (maskBank x).card ≤ q * 2^b) ∧
    ∀ a : Message q b, ∃ u : Fin q → Option (MaskKey q b), Clean u ∧
      ∀ x, parities q (view univ u (maskBank x)) = ∑ p, a p * x p := by
  refine ⟨by simp [Message],fun x => (card_le_univ _).trans_eq (by simp [MaskKey]),?_⟩
  intro a
  let u := fun i : Fin q => some (i,fun j : Fin b => a (i,j))
  refine ⟨u,fun i j _ h m => congrArg Prod.fst (Option.some.inj (h.trans m.symm)),?_⟩
  intro x
  rw [parities,Fintype.sum_prod_type]
  exact sum_congr rfl fun i _ => by simp [view,yes,u,maskBank]

theorem too_many {k : ℕ}
    (more : 2 + 28*(2^q * bits k) < 2^(q*b)) :
    ¬ Attain q k (Fintype.card (Message q b)) := by
  rintro ⟨A,I,_,M,e,size,all⟩
  have h := upper_general size all
  rw [e,(block_parity q b).1] at h
  have p := price_upper q k
  omega

end Knowing.Capacity
