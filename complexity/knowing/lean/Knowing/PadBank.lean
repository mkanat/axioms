import Knowing.ReadBothBanks

/-! # Padding the number of independent rows to an exact threshold -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

variable {X T I S : Type} {r h : ℕ}
    {a : Rooms X T} {E : X → X → Prop} {U : T → T → Prop}
    {c : X → I → S} {P : T → I → S × S → Prop}

def pad (U : T → T → Prop) (m : ℕ) : (T ⊕ Fin m) → (T ⊕ Fin m) → Prop :=
  joined U (fun _ _ => True) (fun _ _ => True)

def relax (P : T → I → S × S → Prop) (m : ℕ) : (T ⊕ Fin m) → I → S × S → Prop
  | .inl t => P t
  | .inr _ => fun _ _ => True

theorem pad_cap (cap : Capped U r) (m : ℕ) : Capped (pad U m) (r+m) := by
  intro W cl
  rw [← W.toLeft_disjSum_toRight,pad,joined_iff] at cl
  rw [← card_toLeft_add_card_toRight]
  exact Nat.add_le_add (cap _ cl.1) (by simpa using card_le_univ W.toRight)

theorem pad_iff (cap : Capped U r) (m : ℕ) (p : I → S × S) :
    verifies (pad U m) (relax P m) (r+m) p ↔ verifies U P r p := by
  constructor
  · rintro ⟨W,cl,size,ok⟩
    rw [← W.toLeft_disjSum_toRight,pad,joined_iff] at cl
    have l := cap _ cl.1
    have u : W.toRight.card ≤ m := by simpa using card_le_univ W.toRight
    have : W.toLeft.card + W.toRight.card = W.card := card_toLeft_add_card_toRight
    exact ⟨W.toLeft,cl.1,by omega,fun _ ht i => ok _ (mem_toLeft.mp ht) i⟩
  rintro ⟨W,cl,size,ok⟩
  refine ⟨W.disjSum univ,joined_iff.mpr ⟨cl,fun _ _ _ _ _ => trivial,by simp⟩,?_,?_⟩
  · simp [size]
  rintro (t|_) ht i
  · exact ok _ (inl_mem_disjSum.mp ht) i
  trivial

end Knowing.CircuitBanks
