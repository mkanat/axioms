import Knowing.Pointwise
import Mathlib.Combinatorics.SetFamily.Shatter

/-! # Enumerating small subsets to check the constraints on answer sheets -/

noncomputable section
namespace Knowing.Patterns
open Finset
open scoped Classical

variable {T : Type}

def small (s : Finset T) : ℕ → Finset (Finset T)
  | 0 => {∅}
  | h+1 => small s h ∪ (small s h).biUnion (fun z => s.image (fun j => insert j z))

theorem mem_small {s a : Finset T} {h : ℕ} :
    a ∈ small s h ↔ a ⊆ s ∧ a.card ≤ h := by
  induction h generalizing a with
  | zero => simp [small]; grind
  | succ h ih =>
    rw [small,mem_union]
    constructor
    · rintro (u|u)
      · obtain ⟨sub,le⟩ := ih.mp u
        exact ⟨sub,Nat.le_succ_of_le le⟩
      obtain ⟨z,hz,v⟩ := mem_biUnion.mp u
      obtain ⟨j,hj,rfl⟩ := mem_image.mp v
      obtain ⟨sub,le⟩ := ih.mp hz
      exact ⟨insert_subset hj sub,(card_insert_le ..).trans (Nat.succ_le_succ le)⟩
    rintro ⟨sub,le⟩
    by_cases sz : a.card ≤ h
    · exact .inl (ih.mpr ⟨sub,sz⟩)
    obtain ⟨j,hj⟩ := card_pos.mp (show 0 < a.card by omega)
    exact .inr (mem_biUnion.mpr ⟨a.erase j,ih.mpr ⟨(erase_subset ..).trans sub,
      by rw [card_erase_of_mem hj]; omega⟩,mem_image.mpr ⟨j,sub hj,insert_erase hj⟩⟩)


abbrev Rules (T : Type) := Finset (Finset T × Finset T)

def Covers (R : Rules T) (h : ℕ) := ∀ u : Finset T, u.card = h → ∃ a ⊆ u, (u,a) ∈ R

def Allowed (R : Rules T) (t a : Finset T) := ∀ p ∈ R, p.1 ⊆ t → p.1 ∩ a ≠ p.2

def answers (R : Rules T) (t : Finset T) := t.powerset.filter (Allowed R t)

theorem width [Fintype T] {R : Rules T} {h : ℕ} (ok : Covers R h) (t : Finset T) :
    (answers R t).card ≤ (small (univ : Finset T) h).card := by
  apply (card_le_card_shatterer _).trans
  apply card_le_card
  intro s hs
  refine mem_small.mpr ⟨subset_univ _,?_⟩
  have sh := mem_shatterer.mp hs
  obtain ⟨a,ha,sub⟩ := sh.exists_superset
  have st := sub.trans (mem_powerset.mp (mem_filter.mp ha).1)
  by_contra! big
  obtain ⟨u,us,sz⟩ := exists_subset_card_eq big.le
  obtain ⟨b,bu,r⟩ := ok u sz
  obtain ⟨z,hz,eq⟩ := (sh.mono_right us) bu
  exact (mem_filter.mp hz).2 _ r (us.trans st) eq

theorem empty_answers (R : Rules T) :
    answers R ∅ = ({∅} : Finset (Finset T)).filter (Allowed R ∅) := by
  simp only [answers,powerset_empty]

def grow (i : T) (C : Finset (Finset T)) := C ∪ C.image (insert i)

theorem new_answers (R : Rules T) (t : Finset T) (i : T) :
    answers R (insert i t) = (grow i (answers R t)).filter (Allowed R (insert i t)) := by
  ext a
  simp only [answers,mem_filter,mem_powerset,grow,mem_union,mem_image]
  constructor
  · rintro ⟨sub,ok⟩
    have prev : Allowed R t (a ∩ t) := by
      intro p m st
      rw [← inter_assoc,inter_right_comm,inter_eq_left.mpr st]
      exact ok _ m (st.trans (subset_insert _ _))
    refine ⟨?_,ok⟩
    by_cases hi : i ∈ a
    · exact .inr ⟨a ∩ t,⟨inter_subset_right,prev⟩,by
        ext j
        have m : j ∈ a → j = i ∨ j ∈ t := fun hj => mem_insert.mp (sub hj)
        simp only [mem_insert,mem_inter]
        grind⟩
    have st : a ⊆ t := fun j hj => (mem_insert.mp (sub hj)).resolve_left (by
      rintro rfl
      contradiction)
    exact .inl ⟨st,by rwa [inter_eq_left.mpr st] at prev⟩
  rintro ⟨(⟨sub,_⟩|⟨z,⟨sub,_⟩,rfl⟩),ok⟩
  · exact ⟨sub.trans (subset_insert _ _),ok⟩
  exact ⟨insert_subset_insert i sub,ok⟩

end Knowing.Patterns
