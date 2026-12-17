import Knowing.ScreenBanks
import Knowing.StockBank
import Knowing.BankQuery

/-! # Reading any designated edge after the deterministic tests -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

open Blocks Fast Computability
abbrev Capacity (I : Type) [Fintype I] (n m u b : ℕ) := Count I n m + b*u^2

variable {X I : Type} [Fintype X] [Fintype I] [Code (X ⊕ Key I Symbol)]
    {q : Jobs (I × Fin 5)} {n m s u b : ℕ}
    {a : Rooms X (Work I n m ⊕ Stock u b)} {E : X → X → Prop} {c : X → I → Symbol}

def largeQuery (a : Rooms X (Work I n m ⊕ Stock u b))
    (E : X → X → Prop) (c : X → I → Symbol) (q : Jobs (I × Fin 5)) :=
  query a E c (spread (relax (wired q) m) u b) (Capacity I n m u b)

structure Certified (a : Rooms X (Work I n m ⊕ Stock u b))
    (E : X → X → Prop) (c : X → I → Symbol) (q : Jobs (I × Fin 5)) (s : ℕ) : Prop where
  law : Local a E (stock (pad (checks q) m) u b)
  test : Screen a E s u
  pos : 0 < s
  room : 11*s+4 ≤ 4*Capacity I n m u b
  sep : separating c (4*u)
  many : 2*(4*u) ≤ Fintype.card I
  len : ∀ t, (q t).length ≤ n

theorem reveal (ok : Certified a E c q s)
    (yes : largeQuery a E c q ∈ cliqueLanguage) :
    ∃ x y, x ≠ y ∧ E x y ∧ E y x ∧ ∃ p,
      verifies (pad (checks q) m) (relax (wired (n:=n) q) m) (Count I n m) p ∧
      ∀ i, allowed (c x i) (p i) ∧ allowed (c y i) (p i) := by
  rw [largeQuery,query,accepts_iff] at yes
  have cap := stock_cap (bounded q n m) u b
  have total := screened_cap ok.law cap ok.test ok.pos ok.room
  obtain ⟨x,y,ne,e,e',p,valid,seen⟩ := extract_of_cap ok.law cap total ok.sep ok.many
    (P:=spread (relax (wired q) m) u b) yes
  exact ⟨x,y,ne,e,e',p,remove_stock (bounded q n m) valid,seen⟩

theorem large_blank [Nonempty I] (ok : Certified a E c q s)
    (empty : ∀ t, FormulaSAT.sat (q t) = false) :
    largeQuery a E c q ∉ cliqueLanguage := by
  intro yes
  obtain ⟨_,_,_,_,_,p,hp,_⟩ := reveal ok yes
  exact no_output ok.len m empty p hp

theorem large_answer {x y : X} (ok : Certified a E c q s)
    (ne : x ≠ y) (room : ∃ k, accessible a E x y k)
    (one : ∀ i j f, FormulaSAT.sat (q ((i,j),f)) = true ↔
       f = observe (words c x y i) j) :
    largeQuery a E c q ∈ cliqueLanguage ↔ E x y ∧ E y x := by
  have only := one_output ok.len m (words c x y) one
  constructor
  · intro yes
    obtain ⟨v,w,vw,e,e',p,found,both⟩ := reveal ok yes
    rw [(only p).mp found] at both
    rcases no_other ok.sep ne (z:=v) (fun i => (both i).1) with rfl|rfl <;>
      rcases no_other ok.sep ne (z:=w) (fun i => (both i).2) with rfl|rfl
    · contradiction
    · exact ⟨e,e'⟩
    · exact ⟨e',e⟩
    contradiction
  rintro ⟨e,e'⟩
  obtain ⟨k,hk⟩ := room
  rw [largeQuery,query,accepts_iff]
  exact add_stock ok.law ne e e' hk ((only _).mpr rfl)

end Knowing.CircuitBanks
