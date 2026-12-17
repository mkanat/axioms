import Knowing.ChargeRows
import Knowing.ExtendCircuit

/-! # Adding any padding graph with a certified capacity -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

open Blocks Fast Computability CliqueBits CircuitBanks

variable {T J A : Type} {r n p : ℕ}
def Pays (U : T → T → Prop) (P : T → J → Prop) (Y : Finset J) (r : ℕ) :=
  ∀ W G, compatible U W → (∀ t ∈ W, ∀ j ∈ G, P t j) → W.card + (G \ Y).card ≤ r

theorem Pays.limit {U : T → T → Prop} {P : T → J → Prop}
    {Y : Finset J} (ok : Pays U P Y r) : Capped U r := by
  intro W cl
  simpa using ok W ∅ cl (by simp)

def filled (q : J → Word) (n : ℕ) (H : A → A → Prop) :=
  joined (consistent (n:=n) q) H (fun _ _ => True)

def watch (q : J → Word) (n : ℕ) : Slip J n ⊕ A → J → Prop
  | .inl t => admits q t
  | .inr _ => fun _ => True

variable [Fintype J] {q : J → Word} {H : A → A → Prop}
abbrev slots (J : Type) [Fintype J] (n p : ℕ) := Fintype.card (Row J n) + p

theorem filled_cost (len : ∀ j, (q j).length ≤ n) (cap : Capped H p) :
    Pays (filled q n H) (watch q n) (truths q) (slots J n p) := by
  intro W G cl see
  rw [← W.toLeft_disjSum_toRight,filled,joined_iff] at cl
  have paid := losses len cl.1 G (fun _ ht => see _ (mem_toLeft.mp ht))
  have := cap _ cl.2.1
  unfold slots
  rw [← card_toLeft_add_card_toRight]
  omega

variable {X : Type} {a : Rooms X (Slip J n ⊕ A)} {E : X → X → Prop}

def Fits (a : Rooms X (Slip J n ⊕ A)) (E : X → X → Prop)
    (H : A → A → Prop) (p : ℕ) (b : Bool) (x y : X) :=
  (∀ t, neighbor a E x y b (.inl t)) ∧ ∃ V, compatible H V ∧ V.card = p ∧
    ∀ z ∈ V, neighbor a E x y b (.inr z)

theorem supply (q : J → Word) {b : Bool} {x y : X} (room : Fits a E H p b x y) :
    ∃ W, compatible (filled q n H) W ∧ W.card = slots J n p ∧
      (∀ t ∈ W, ∀ j ∈ truths q, watch q n t j) ∧
      ∀ t ∈ W, neighbor a E x y b t := by
  obtain ⟨all,V,cl,sz,right⟩ := room
  obtain ⟨S,ok,num,left⟩ := all_truths q n
  refine ⟨S.disjSum V,joined_iff.mpr ⟨ok,cl,by simp⟩,
    by rw [card_disjSum,num,sz],?_,?_⟩
  · rintro (t|_) ht i hi
    · exact left _ (inl_mem_disjSum.mp ht) _ hi
    trivial
  rintro (t|z) ht
  · exact all _
  exact right _ (inr_mem_disjSum.mp ht)

end Knowing.GuardProfile
