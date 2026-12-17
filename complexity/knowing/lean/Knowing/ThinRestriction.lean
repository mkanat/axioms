import Knowing.Exposure

/-! # The cost of keeping every used equation and removing all wide clauses -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

open Advice
abbrev Choice (d : ℕ) := Bool ⊕ Fin d

variable {V : Type} [Fintype V] {d e q w : ℕ}

def pins (d : ℕ) : Finset (Choice d) := {.inl true,.inl false}

def fixed (f : V → Choice d) := univ.filter fun v => f v ∈ pins d

def value (f : V → Choice d) (v : V) := Sum.elim id (fun _ => false) (f v)

def rate (d : ℕ) : ℝ := 2/(d+2:ℝ)
def miss (d : ℕ) : ℝ := (d+1:ℝ)/(d+2:ℝ)

theorem taken (d : ℕ) : chance (fun i => i ∈ pins d) = rate d := by
  rw [chance,count_card]
  rw [filter_mem_eq_inter,univ_inter]
  simp [pins,Choice,Fintype.card_sum,rate,add_comm]

theorem unpaid (d : ℕ) (b : Bool) :
    chance (fun i : Choice d => i ≠ .inl b) = miss d := by
  rw [chance,count_card]
  have h : (univ.filter fun i : Choice d => i ≠ .inl b) = univ.erase (.inl b) := by
    ext i
    simp
  rw [h,card_erase_of_mem (mem_univ _),card_univ]
  simp [Choice,Fintype.card_sum,miss,add_comm]

theorem hit_clause (C : Clause V) (d : ℕ) (size : w ≤ C.vars.card) :
    chance (fun f : V → Choice d => ¬killed C (fixed f) (value f)) ≤ miss d ^ w := by
  have sub : ∀ f : V → Choice d, ¬killed C (fixed f) (value f) →
      ∀ v ∈ C.vars, f v ≠ .inl (!C.pattern v) := by
    intro f never v m eq
    apply never
    exact ⟨v,m,by simp [fixed,eq,pins],
      by simp [value,eq]⟩
  apply (chance_mono sub).trans
  rw [chance_on C.vars (fun v (i : Choice d) => i ≠ .inl (!C.pattern v))]
  simp_rw [unpaid,prod_const]
  exact pow_le_pow_of_le_one (by positivity)
    ((div_le_one (by positivity : 0 < (d:ℝ)+2)).mpr (by linarith)) size

theorem fix_row (S : Finset V) (d e : ℕ) (len : S.card ≤ q) :
    chance (fun f : V → Choice d => e ≤ (S ∩ fixed f).card) ≤ 2^q * rate d ^ e := by
  let test (T : Finset V) (f : V → Choice d) := ∀ v ∈ T, f v ∈ pins d
  have sub (f : V → Choice d) (bad : e ≤ (S ∩ fixed f).card) :
      ∃ T ∈ S.powersetCard e, test T f := by
    obtain ⟨T,m,eq⟩ := exists_subset_card_eq bad
    refine ⟨T,mem_powersetCard.mpr ⟨m.trans inter_subset_left,eq⟩,fun v h => ?_⟩
    exact (mem_filter.mp (mem_inter.mp (m h)).2).2
  have bound (T) (m : T ∈ S.powersetCard e) : chance (test T) ≤ rate d ^ e := by
    unfold test
    rw [chance_on T (fun _ (i : Choice d) => i ∈ pins d)]
    simp_rw [taken,prod_const,(mem_powersetCard.mp m).2]
    exact le_rfl
  apply (chance_mono sub).trans
  apply (chance_bound _ test bound).trans
  have n : (S.powersetCard e).card ≤ 2^q := by
    apply le_trans _ (Nat.pow_le_pow_right (by decide : 0 < 2) len)
    rw [← card_powerset]
    exact card_le_card fun T h => mem_powerset.mpr (mem_powersetCard.mp h).1
  apply mul_le_mul_of_nonneg_right _ (by unfold rate; positivity)
  exact_mod_cast n

end Knowing.RowSearch
