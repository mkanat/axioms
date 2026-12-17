import Knowing.ExtendCircuit

/-! # A single labeled edge decides membership in the official CLIQUE language -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

variable {X T I S : Type} {r h : ℕ}
    {a : Rooms X T} {E : X → X → Prop} {U : T → T → Prop}
    {c : X → I → S} {P : T → I → S × S → Prop}
variable [Fintype I]

theorem selects {x y : X} (law : Local a E U) (cap : Capped U r)
    (small : Small a E h) (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (ne : x ≠ y) (room : ∃ b, covered a E x y b)
    (only : ∀ p, verifies U P r p ↔ p = words c x y) :
    reaches a E c P r ↔ E x y ∧ E y x := by
  constructor
  · intro yes
    obtain ⟨v,w,vw,e,e',p,ok,both⟩ := extract law cap small sep many yes
    rw [(only p).mp ok] at both
    rcases no_other sep ne (z:=v) (fun i => (both i).1) with rfl|rfl <;>
      rcases no_other sep ne (z:=w) (fun i => (both i).2) with rfl|rfl
    · contradiction
    · exact ⟨e,e'⟩
    · exact ⟨e',e⟩
    contradiction
  rintro ⟨e,e'⟩
  obtain ⟨b,hb⟩ := room
  exact extend law ne e e' hb ((only _).mpr rfl)

open Blocks Fast Computability

variable [Fintype X] [Fintype S] [Code (X ⊕ Key I S)]

def query (a : Rooms X T) (E : X → X → Prop) (c : X → I → S)
    (P : T → I → S × S → Prop) (r : ℕ) :=
  instanceOf (panel a E c P) (r+Fintype.card I+2)

theorem negative (law : Local a E U) (cap : Capped U r)
    (small : Small a E h) (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (none : ∀ p, ¬ verifies U P r p) :
    query a E c P r ∉ cliqueLanguage := by
  rw [query,accepts_iff]
  intro yes
  obtain ⟨_,_,_,_,_,p,hp,_⟩ := extract law cap small sep many (P:=P) yes
  exact none p hp

theorem reads {x y : X} (law : Local a E U) (cap : Capped U r)
    (small : Small a E h) (sep : separating c h) (many : 2*h ≤ Fintype.card I)
    (ne : x ≠ y) (room : ∃ b, covered a E x y b)
    (only : ∀ p, verifies U P r p ↔ p = words c x y) :
    query a E c P r ∈ cliqueLanguage ↔ E x y ∧ E y x := by
  rw [query,accepts_iff]
  exact selects law cap small sep many ne room only

end Knowing.CircuitBanks
