import Knowing.ShiftStocks
import Knowing.ExtendCircuit

/-! # A full verification on a surviving set of padding tickets -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

variable {X T I S : Type} {r h u b : ℕ}
    {U : T → T → Prop} {P : T → I → S × S → Prop}

def stock (U : T → T → Prop) (u b : ℕ) :=
  joined U (shifts (u:=u) (b:=b)) (fun _ _ => True)

def spread (P : T → I → S × S → Prop) (u b : ℕ) :
    T ⊕ Stock u b → I → S × S → Prop
  | .inl t => P t
  | .inr _ => fun _ _ => True

theorem stock_cap (cap : Capped U r) (u b : ℕ) : Capped (stock U u b) (r+b*u^2) := by
  intro W cl
  rw [← W.toLeft_disjSum_toRight,stock,joined_iff] at cl
  rw [← card_toLeft_add_card_toRight]
  exact Nat.add_le_add (cap _ cl.1) (shifts_cap _ _ _ cl.2.1)

theorem remove_stock (cap : Capped U r) {p : I → S × S}
    (ok : verifies (stock U u b) (spread P u b) (r+b*u^2) p) :
    verifies U P r p := by
  obtain ⟨W,cl,size,all⟩ := ok
  rw [← W.toLeft_disjSum_toRight,stock,joined_iff] at cl
  have := cap _ cl.1
  have := shifts_cap _ _ _ cl.2.1
  have : W.toLeft.card + W.toRight.card = W.card := card_toLeft_add_card_toRight
  exact ⟨W.toLeft,cl.1,by omega,fun _ ht i => all _ (mem_toLeft.mp ht) i⟩

variable {a : Rooms X (T ⊕ Stock u b)} {E : X → X → Prop}
    {c : X → I → S} {x y : X} {mode : Bool}

def accessible (a : Rooms X (T ⊕ Stock u b)) (E : X → X → Prop)
    (x y : X) (mode : Bool) :=
  a.role x ≠ some mode ∧ a.role y ≠ some mode ∧
    (∀ t, neighbor a E x y mode (.inl t)) ∧
    ∀ i, (lostArcs (fun z => neighbor a E x y mode (.inr z)) i).card ≤ u

variable [Fintype I]

theorem add_stock (law : Local a E (stock U u b))
    (ne : x ≠ y) (xy : E x y) (yx : E y x)
    (room : accessible a E x y mode) (ok : verifies U P r (words c x y)) :
    reaches a E c (spread P u b) (r+b*u^2) := by
  obtain ⟨W,cl,size,all⟩ := ok
  obtain ⟨offx,offy,left,right⟩ := room
  obtain ⟨D,good,num,ready⟩ := shifts_full _ right
  refine extend_some law ne xy yx offx offy (W:=W.disjSum D)
    (joined_iff.mpr ⟨cl,good,by simp⟩) (by rw [card_disjSum,size,num]) ?_ ?_
  · rintro (t|_) ht i
    · exact all _ (inl_mem_disjSum.mp ht) i
    trivial
  rintro (t|z) ht
  · exact left _
  exact ready _ (inr_mem_disjSum.mp ht)

end Knowing.CircuitBanks
