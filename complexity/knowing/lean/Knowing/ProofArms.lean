import Mathlib.Data.Fintype.Prod
import Mathlib.Data.Fintype.Card
import Mathlib.Data.Finset.Image

/-! # A contradiction with one independently breakable link per input -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

abbrev Edge (n : ℕ) := Bool × Fin n
abbrev Entry (n : ℕ) := Edge n × Option (Fin 3)

variable {n : ℕ}

structure Signals (n : ℕ) where
  bit : Bool
  atStep : Bool → ℕ → Bool
  initial : ∀ b, atStep b 0 = true ↔ bit = b
  finalStep : ∀ b, atStep b n = true ↔ bit ≠ b

def Link (s : Signals n) (e : Edge n) : Prop :=
  s.atStep e.1 e.2.val = true → s.atStep e.1 (e.2.val + 1) = true

theorem no_cycle (s : Signals n) (h : ∀ e, Link s e) : False := by
  have path (i : ℕ) (le : i ≤ n) : s.atStep s.bit i = true := by
    induction i with
    | zero => exact (s.initial _).mpr rfl
    | succ i ih => exact h (s.bit,⟨i,le⟩) (ih (by omega))
  exact (s.finalStep _).mp (path n le_rfl) rfl

def broken (e : Edge n) : Signals n where
  bit := e.1
  atStep b i := if b = e.1 then decide (i ≤ e.2.val) else decide (n ≤ i)
  initial b := by
    have pos := e.2.isLt
    by_cases h : b = e.1
    · simp [h]
    simp [h,Ne.symm h,show ¬ n ≤ 0 by omega]
  finalStep b := by
    by_cases h : b = e.1
    · simp [h,not_le.mpr e.2.isLt]
    simp [h,Ne.symm h]

theorem break_only (e f : Edge n) : Link (broken e) f ↔ f ≠ e := by
  by_cases h : f.1 = e.1
  · rw [Ne,Prod.ext_iff]
    simp only [Link,broken,h,ite_true,decide_eq_true_eq,true_and,Fin.ext_iff]
    omega
  simp only [Link,broken,ite_eq_right h,decide_eq_true_eq]
  exact iff_of_true (by omega) (fun eq => h (congrArg Prod.fst eq))

variable {A : Type} (D : A → Edge n → Fin 3 → Prop)

def Data (a : A) (e : Edge n) := ∃ i, D a e i

def Holds (a : A) (s : Signals n) (r : Entry n) :=
  match r.2 with
  | none => Data D a r.1
  | some i => D a r.1 i → Link s r.1

theorem full (a : A) (s : Signals n) (ok : ∀ j, Holds D a s j) : False := by
  apply no_cycle s
  intro e
  obtain ⟨i,h⟩ := (show Data D a e from ok (e,none))
  exact ok (e,some i) h

def dataRows (J : Finset (Entry n)) :=
  (J.filter fun r => r.2 = none).image Prod.fst

theorem dataRows_size (J : Finset (Entry n)) : (dataRows J).card ≤ J.card :=
  card_image_le.trans (card_filter_le ..)

theorem dataRows_mem (e : Edge n) (J : Finset (Entry n)) :
    e ∈ dataRows J ↔ (e,none) ∈ J := by
  constructor
  · intro h
    obtain ⟨⟨f,q⟩,r,eq⟩ := mem_image.mp h
    obtain ⟨inJ,he⟩ := mem_filter.mp r
    change q = none at he
    change f = e at eq
    rwa [← eq,← he]
  exact fun h => mem_image.mpr ⟨(e,none),mem_filter.mpr ⟨h,rfl⟩,rfl⟩

theorem missing_edge {J : Finset (Entry n)} (few : J.card < 2*n) :
    ∃ e, ∀ r ∈ J, r.1 ≠ e := by
  by_contra! all
  have cover : (univ : Finset (Edge n)) ⊆ J.image Prod.fst := by
    intro e _
    exact mem_image.mpr (all e)
  have c := (card_le_card cover).trans card_image_le
  simp [Edge,Fintype.card_prod] at c
  omega

theorem lift_model {J : Finset (Entry n)} (few : J.card < 2*n)
    {a : A} (ok : ∀ e ∈ dataRows J, Data D a e) :
    ∃ s, ∀ r ∈ J, Holds D a s r := by
  obtain ⟨e,miss⟩ := missing_edge few
  refine ⟨broken e,?_⟩
  rintro ⟨f, _|i⟩ h
  · exact ok f ((dataRows_mem ..).mpr h)
  exact fun _ => (break_only e f).mpr (miss _ h)

theorem project_core {J : Finset (Entry n)} (few : J.card < 2*n)
    (bad : ∀ a s, ¬ ∀ r ∈ J, Holds D a s r) :
    (dataRows J).card ≤ J.card ∧ ∀ a, ¬ ∀ e ∈ dataRows J, Data D a e := by
  refine ⟨dataRows_size J,fun a ok => ?_⟩
  obtain ⟨s,h⟩ := lift_model D few ok
  exact bad a s h

end Knowing.ProofCut
