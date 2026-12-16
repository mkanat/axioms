import Mathlib.Data.Finset.Card
import Mathlib.Algebra.Order.BigOperators.Group.Finset

/-! # Count the inputs to a shared proof, including free lines from a prefix

A fact is an arbitrary predicate on valuations. The only operations are
reading an input and deriving any semantic consequence of two earlier facts.
In particular the bound applies when those rules are restricted to resolution.
-/

noncomputable section
namespace Knowing.BinaryProof
open Finset
open scoped Classical

variable {I V : Type} (F : I → V → Prop) (free : I → Prop)

/-- A supply of available lines. Facts can be reused an arbitrary number of times. -/
inductive Steps : ℕ → Finset (V → Prop) → Prop where
  | start : Steps 0 ∅
  | read {s A} (before : Steps s A) (i : I) :
      Steps (s + if free i then 0 else 1) (insert (F i) A)
  | infer {s A p q} (before : Steps s A) (hp : p ∈ A) (hq : q ∈ A)
      (r : V → Prop) (h : ∀ v, p v → q v → r v) :
      Steps (s+1) (insert r A)

def weight (i : I) : ℕ := if free i then 1 else 2

def Entails (U : Finset I) (D : Finset (V → Prop)) : Prop :=
  ∀ v, (∀ i ∈ U, F i v) → ∀ p ∈ D, p v

variable {F free}

private theorem drop {A D : Finset (V → Prop)} {p : V → Prop}
    (sub : D ⊆ insert p A) : D.erase p ⊆ A := by
  intro q hq
  obtain ⟨hne, hin⟩ := mem_erase.mp hq
  exact (mem_insert.mp (sub hin)).resolve_left hne

/-- Run the derivation backwards, demanding any set of its answers.
The argument charges distinct inputs and never unfolds a DAG into a tree. -/
theorem support {s : ℕ} {A : Finset (V → Prop)} (h : Steps F free s A) :
    ∀ D ⊆ A, ∃ U, (∑ i ∈ U, weight free i) ≤ s + D.card ∧ Entails F U D := by
  induction h with
  | start =>
    intro D sub
    have hd : D = ∅ := subset_empty.mp sub
    exact ⟨∅, by simp, by simp [hd, Entails]⟩
  | @read s A _ i ih =>
    intro D sub
    obtain ⟨U, cost, sound⟩ := ih _ (drop sub)
    by_cases hp : F i ∈ D
    · refine ⟨insert i U, ?_, ?_⟩
      · have eq := card_erase_add_one hp
        by_cases hi : i ∈ U
        · rw [insert_eq_of_mem hi]
          omega
        rw [sum_insert hi, weight]
        split <;> omega
      intro v hv p hx
      by_cases he : p = F i
      · exact he.symm ▸ hv i (mem_insert_self ..)
      exact sound v (fun j hj => hv _ (mem_insert_of_mem hj)) p (mem_erase.mpr ⟨he,hx⟩)
    rw [erase_eq_of_notMem hp] at sound cost
    exact ⟨U, by omega, sound⟩
  | @infer s A p q _ hp hq r h ih =>
    intro D sub
    by_cases hr : r ∈ D
    · let E := insert p (insert q (D.erase r))
      have hs : E ⊆ A := insert_subset hp (insert_subset hq (drop sub))
      obtain ⟨U,cost,sound⟩ := ih E hs
      refine ⟨U, ?_, ?_⟩
      · have eq := card_erase_add_one hr
        have h₁ := card_insert_le q (D.erase r)
        have h₂ := card_insert_le p (insert q (D.erase r))
        dsimp [E] at cost
        omega
      intro v hv b hb
      by_cases he : b = r
      · rw [he]
        exact h _ (sound v hv p (by simp [E])) (sound v hv q (by simp [E]))
      exact sound v hv b (by simp [E, he,hb])
    have old := drop sub
    rw [erase_eq_of_notMem hr] at old
    obtain ⟨U,cost,sound⟩ := ih D old
    exact ⟨U, by omega, sound⟩

def Inconsistent (F : I → V → Prop) (U : Finset I) :=
  ∀ v, (∀ i ∈ U, F i v) → False

def Refuted (F : I → V → Prop) (free : I → Prop) (b : ℕ) :=
  ∃ s ≤ b, ∃ A, Steps F free s A ∧ ∃ p ∈ A, ∀ v, ¬p v

theorem core {b : ℕ} (h : Refuted F free b) :
    ∃ U, (∑ i ∈ U, weight free i) ≤ b+1 ∧ Inconsistent F U := by
  obtain ⟨s,le,A,h,p,hp,no⟩ := h
  obtain ⟨U,cost,sound⟩ := support h _ (singleton_subset_iff.mpr hp)
  rw [card_singleton] at cost
  exact ⟨U, by omega, fun v hv => no v (sound v hv _ (mem_singleton_self _))⟩

private theorem assemble (F : I → V → Prop) (free : I → Prop)
    (U : Finset I) (h : U.Nonempty) :
    ∃ s A, Steps F free s A ∧ s + 1 = ∑ i ∈ U, weight free i ∧
      ∃ p ∈ A, ∀ v, p v → ∀ i ∈ U, F i v := by
  induction U using Finset.induction_on with
  | empty => simp at h
  | @insert i U hi ih =>
    rw [sum_insert hi]
    by_cases hn : U.Nonempty
    · obtain ⟨s,A,run,cost,p,hp,h⟩ := ih hn
      have step := (run.read i).infer (mem_insert_of_mem hp) (mem_insert_self ..)
        (fun v => p v ∧ F i v) (fun _ => And.intro)
      refine ⟨_,_,step,?_,_,mem_insert_self ..,?_⟩
      · unfold weight at *
        split <;> omega
      intro v hv j hj
      rcases mem_insert.mp hj with rfl | hj
      · exact hv.2
      · exact h _ hv.1 _ hj
    rw [not_nonempty_iff_eq_empty.mp hn, sum_empty]
    refine ⟨_,_,Steps.read (F := F) (free := free) .start i,?_,_,mem_insert_self ..,?_⟩
    · simp [weight]
      split <;> decide
    simp

/-- In the relaxed system, conjunction of the chosen inputs attains the bound. -/
theorem from_core {b : ℕ} {U : Finset I} (hn : U.Nonempty)
    (le : (∑ i ∈ U, weight free i) ≤ b+1) (h : Inconsistent F U) : Refuted F free b := by
  obtain ⟨s,A,run,cost,p,hp,all⟩ := assemble F free U hn
  exact ⟨s,by omega,A,run,p,hp,fun v hv => h v (all v hv)⟩

end Knowing.BinaryProof
