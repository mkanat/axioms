import Knowing.ProofBlock
import Mathlib.Data.Fintype.Option

/-! # Joining all the local steps into an ordered tree with no repeated input -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

variable {V : Type} [DecidableEq V] {n : ℕ} {ρ : V → ℕ}
    {z : Bool → ℕ → Lit V} {d : Edge n → Fin 3 → Lit V}

def arc (z : Bool → ℕ → Lit V) (e : Edge n) : Line V :=
  {flip (z e.1 e.2.val),z e.1 (e.2.val+1)}

def raw (z : Bool → ℕ → Lit V) (d : Edge n → Fin 3 → Lit V) (r : Entry n) : Line V :=
  match r.2 with
  | none => {d r.1 0,d r.1 1,d r.1 2}
  | some j => insert (flip (d r.1 j)) (arc z r.1)

/-- The data come before the signals. Each arm has its internal
signals in path order. The two endpoints share the final pivot. -/
structure Order (ρ : V → ℕ) (z : Bool → ℕ → Lit V) (d : Edge n → Fin 3 → Lit V) : Prop where
  start : z true 0 = flip (z false 0)
  stop : ∀ b, z b n = flip (z b 0)
  first : ∀ e, ρ (d e 0).1 < ρ (d e 1).1
  second : ∀ e, ρ (d e 1).1 < ρ (d e 2).1
  last : ∀ e, Earlier ρ (d e 2) (arc z e)
  along : ∀ b i, 0 < i → i < n →
    ρ (z b i).1 < ρ (z b 0).1 ∧ ρ (z b i).1 < ρ (z b (i+1)).1

def chunk (e : Edge n) : List (Entry n) :=
  [(e,none),(e,some 0),(e,some 1),(e,some 2)]

theorem part_in (e : Edge n) (j : Option (Fin 3)) : (e,j) ∈ chunk e := by
  cases j with
  | none => simp [chunk]
  | some i => fin_cases i <;> simp [chunk]

theorem two (a b : Lit V) : ({a,b} : Line V).card ≤ 4 := by
  have h := card_insert_le a ({b} : Line V)
  rw [card_singleton] at h
  omega

theorem Order.unit (o : Order ρ z d) (e : Edge n) :
    Tree ρ (raw z d) (chunk e) (arc z e) := by
  have bound : (arc z e).card ≤ 2 := by
    unfold arc
    exact (card_insert_le ..).trans (by simp)
  exact block bound (o.first e) (o.second e) (o.last e) rfl rfl rfl rfl

theorem Order.arm (o : Order ρ z d) (b : Bool) (t : ℕ) (pos : 0 < t) (bound : t ≤ n) :
    ∃ s, Tree ρ (raw z d) s {z b t,flip (z b 0)} ∧ s.length = 4*t ∧
      ∀ i : Fin n, i.val < t → ∀ j, ((b,i),j) ∈ s := by
  induction t with
  | zero => omega
  | succ t ih =>
    by_cases h : t = 0
    · subst t
      let i : Fin n := ⟨0,bound⟩
      refine ⟨chunk (b,i),?_,rfl,?_⟩
      · simpa [arc,i,pair_comm] using o.unit (b,i)
      intro j h j'
      have eq : j = i := Fin.ext (Nat.eq_zero_of_le_zero (Nat.le_of_lt_succ h))
      exact eq ▸ part_in (b,j) j'
    obtain ⟨s,left,len,all⟩ := ih (by omega) (by omega)
    let i : Fin n := ⟨t,bound⟩
    have right : Tree ρ (raw z d) (chunk (b,i)) {flip (z b t),z b (t+1)} := o.unit _
    obtain ⟨front,back⟩ := o.along b t (by omega) bound
    have a : Earlier ρ (z b t) {flip (z b 0)} := by simpa [Earlier,flip] using front
    have c : Earlier ρ (z b t) {z b (t+1)} := by simpa [Earlier] using back
    have sz : (({flip (z b 0)} : Line V) ∪ {z b (t+1)}).card ≤ 4 := by
      simpa using two (flip (z b 0)) (z b (t+1))
    refine ⟨s ++ chunk (b,i),?_,by simp [chunk,len,Nat.mul_succ],?_⟩
    · simpa [pair_comm] using Tree.step (z b t) left right a c sz
    intro j h' j'
    rcases lt_or_eq_of_le (Nat.le_of_lt_succ h') with h''|h''
    · exact List.mem_append_left _ (all j h'' j')
    have eq : j = i := Fin.ext h''
    subst j
    exact List.mem_append_right _ (part_in _ _)

theorem Order.read_once (o : Order ρ z d) (pos : 0 < n) :
    ∃ s, Tree ρ (raw z d) s ∅ ∧ s.Nodup ∧ (∀ r, r ∈ s) ∧ s.length = 8*n := by
  obtain ⟨s,p,u,left⟩ := o.arm false n pos le_rfl
  obtain ⟨t,q,v,right⟩ := o.arm true n pos le_rfl
  rw [o.stop,insert_eq_of_mem (mem_singleton_self _)] at p q
  rw [o.start] at q
  have h : ∀ r : Entry n, r ∈ s ++ t := by
    rintro ⟨⟨b,i⟩,j⟩
    cases b
    · exact List.mem_append_left _ (left i i.isLt j)
    exact List.mem_append_right _ (right i i.isLt j)
  have len : (s ++ t).length = 8*n := by rw [List.length_append,u,v]; omega
  refine ⟨s ++ t,?_,?_,h,len⟩
  · have endStep := Tree.step (A:=∅) (B:=∅) (ρ:=ρ) (F:=raw z d)
      (s:=s) (t:=t) (flip (z false 0)) (by simpa using p) (by simpa using q)
      (by simp [Earlier]) (by simp [Earlier]) (by simp)
    simpa using endStep
  · have full : (s ++ t).toFinset = univ := by
      ext r
      exact iff_of_true (List.mem_toFinset.mpr (h r)) (mem_univ _)
    apply (Multiset.toFinset_card_eq_card_iff_nodup (m:=⟦s ++ t⟧)).mp
    change (s ++ t).toFinset.card = (s ++ t).length
    rw [full,len,card_univ]
    simp [Entry,Edge,Fintype.card_prod,Fintype.card_option]
    omega

end Knowing.ProofCut
