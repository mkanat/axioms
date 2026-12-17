import Knowing.PackingModel

/-! # All three-element supports can vary independently -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Fast Blocks Batch Cslib.BitString

variable {d : ℕ}

def triples (d : ℕ) : Finset (Finset (Data d)) := univ.powersetCard 3

theorem size (d : ℕ) : (triples d).card = (d^2).choose 3 := by
  simp [triples,Data,pow_two]

def support (p : Triple (Data d)) : Finset (Data d) := {p.1,p.2.1,p.2.2}

def marking (B : Finset (Finset (Data d))) : Bits d :=
  fun p => decide (support p ∈ B)

theorem realizes {s : Finset (Data d)} (h : s.card = 3) :
    ∃ c : Choice d, picks c = s := by
  obtain ⟨x,y,z,_,_,_,rfl⟩ := card_eq_three.mp h
  let v : Fin 3 → Data d := ![x,y,z]
  let c : Choice d := fun p => if p.2 then (v p.1).2 else (v p.1).1
  have h : address c = v := by funext i; simp [address,c]
  refine ⟨c,?_⟩
  rw [picks,h,show (univ : Finset (Fin 3)) = {0,1,2} by decide]
  simp [v]

variable {B : Finset (Finset (Data d))} {c : Choice d}

theorem free (hB : B ⊆ triples d) (hc : (picks c).card = 3) :
    allowed (marking B) c ↔ picks c ∉ B := by
  constructor
  · intro h bad
    obtain ⟨x,y,z,_,_,_,eq⟩ := card_eq_three.mp hc
    have ok : marking B (x,y,z) = true := decide_eq_true (by rw [eq] at bad; exact bad)
    exact h (x,y,z) ok (by simp [eq]) (by simp [eq]) (by simp [eq])
  intro h p hp a b t
  have mark : support p ∈ B := of_decide_eq_true hp
  have sub : support p ⊆ picks c := by simp [support,Finset.insert_subset_iff,a,b,t]
  have count := (mem_powersetCard.mp (hB mark)).2
  have eq := eq_of_subset_of_card_le sub (hc.trans count.symm).le
  exact h (eq ▸ mark)

def capacity (d : ℕ) := (d^2).choose 3

theorem different (g : Bits d → Word) (short : ∀ x, (g x).length < capacity d) :
    ∃ x y : Bits d, ∃ c : Choice d, g x = g y ∧ allowed x c ∧ ¬allowed y c := by
  by_contra! none
  have subset {B C : Finset (Finset (Data d))} (hB : B ⊆ triples d)
      (hC : C ⊆ triples d) (e : g (marking B) = g (marking C)) : C ⊆ B := by
    intro s hs
    have count := (mem_powersetCard.mp (hC hs)).2
    obtain ⟨a,ha⟩ := realizes count
    rw [← ha] at count hs ⊢
    by_contra bad
    exact (free hC count).mp (none _ _ a e ((free hB count).mpr bad)) hs
  have witness := short (fun _ => false)
  let n := capacity d - 1
  have eq : capacity d = n+1 := by unfold n; omega
  have small : (shortWords n).card < (triples d).powerset.card := by
    rw [card_powerset,size,← show capacity d = (d^2).choose 3 from rfl,eq]
    exact card_shortWords_lt _
  have maps : Set.MapsTo (fun B => g (marking B)) (triples d).powerset (shortWords n) := by
    intro B _
    exact mem_shortWords.mpr (Nat.le_of_lt_succ ((short (marking B)).trans_eq eq))
  obtain ⟨B,hB,C,hC,ne,e⟩ := exists_ne_map_eq_of_card_lt_of_maps_to small maps
  exact ne (Subset.antisymm (subset (mem_powerset.mp hC) (mem_powerset.mp hB) e.symm)
    (subset (mem_powerset.mp hB) (mem_powerset.mp hC) e))

end Knowing.SATBits
