import Knowing.RowReserve
import Mathlib.Data.Finset.Max
import Mathlib.Data.Nat.Find

/-! # No active request is starved by jumps that look ahead -/

noncomputable section
namespace Knowing.MarkedOracle
open Finset
open scoped Classical

namespace Priority

variable {active : ℕ → ℕ → Prop} {s i n : ℕ} {done : Finset ℕ}

/-- Request i is an instance of the task being tested. Each task occurs
at infinitely many request indices. -/
def wants (active : ℕ → ℕ → Prop) (done : Finset ℕ) (s i n : ℕ) :=
  s < n ∧ i ≤ n ∧ i ∉ done ∧ active i n

/-- The scan can switch to a more urgent request anywhere in the
uncommitted interval, including a size before the previous choice. -/
theorem scan (D : ℕ → ℕ) (h : wants active done s i n) :
    ∃ j ≤ i, ∃ m, wants active done s j m ∧
      ∀ k t, wants active done s k t → t ≤ D m → j ≤ k := by
  induction i using Nat.strong_induction_on generalizing n with
  | ind i ih =>
    by_cases ok : ∀ k t, wants active done s k t → t ≤ D n → i ≤ k
    · exact ⟨i,le_rfl,n,h,ok⟩
    push Not at ok
    obtain ⟨k,t,p,_,lt⟩ := ok
    obtain ⟨j,le,z⟩ := ih k lt p
    exact ⟨j,le.trans lt.le,z⟩

/-- Each crossed opportunity must pay for a new request no larger
than the one crossed. This also covers a step of size one. -/
structure Run (active : ℕ → ℕ → Prop) where
  cut : ℕ → ℕ
  paid : ℕ → Finset ℕ
  grows : StrictMono cut
  keep : Monotone paid
  charge : ∀ t i n, wants active (paid t) (cut t) i n → n ≤ cut (t+1) →
    ∃ j ≤ i, j ∉ paid t ∧ j ∈ paid (t+1)

namespace Run

theorem stable (r : Run active) (i : ℕ) :
    ∃ t, ∀ u ≥ t, ∀ j ≤ i, j ∈ r.paid (u+1) → j ∈ r.paid u := by
  have once (j : ℕ) : ∃ t, ∀ u ≥ t, j ∈ r.paid (u+1) → j ∈ r.paid u := by
    by_cases ex : ∃ k, j ∈ r.paid k
    · obtain ⟨k,h⟩ := ex
      exact ⟨k,fun _ le _ => r.keep le h⟩
    exact ⟨0, fun u _ h => (ex ⟨u+1,h⟩).elim⟩
  choose t ht using once
  refine ⟨(range (i+1)).sup t, fun u hu j hj => ht j u ?_⟩
  exact (le_sup (f:=t) (mem_range.mpr (Nat.lt_succ_of_le hj))).trans hu

theorem fair (r : Run active) (often : ∀ k, ∃ n ≥ k, active i n) :
    ∃ t, i ∈ r.paid t := by
  obtain ⟨s,after⟩ := r.stable i
  obtain ⟨n,hn,e⟩ := often (r.cut s + i + 1)
  have ex : ∃ t, n ≤ r.cut t := ⟨n,r.grows.id_le n⟩
  obtain ⟨t,gt,le⟩ : ∃ t ≥ s, r.cut t < n ∧ n ≤ r.cut (t+1) := by
    have l := Nat.find_spec ex
    have p : s < Nat.find ex := r.grows.lt_iff_lt.mp (by omega)
    refine ⟨Nat.find ex - 1,by omega,?_,?_⟩
    · exact lt_of_not_ge (Nat.find_min ex (by omega))
    · rwa [Nat.sub_add_cancel (by omega : 1 ≤ Nat.find ex)]
  by_cases yes : i ∈ r.paid t
  · exact ⟨t,yes⟩
  obtain ⟨j,hj,miss,gets⟩ := r.charge t i n ⟨le.1,by omega,yes,e⟩ le.2
  exact (miss (after t gt j hj gets)).elim

end Run

end Priority

/-- Infinitely many distinct copies of a task force witnesses at
unbounded sizes. The relation proof is supplied when a request is paid. -/
theorem Priority.Run.unbounded {active : ℕ → ℕ → Prop} (r : Priority.Run active)
    (task : ℕ → Prop) (success : ℕ → ℕ → Prop)
    (repeatTask : ∀ k, ∃ i ≥ k, task i)
    (often : ∀ i, task i → ∀ k, ∃ n ≥ k, active i n)
    (settled : ∀ i t, i ∈ r.paid t → ∃ n ≥ i, active i n ∧ success i n) :
    ∀ k, ∃ i ≥ k, ∃ n ≥ k, task i ∧ active i n ∧ success i n := by
  intro k
  obtain ⟨i,hi,p⟩ := repeatTask k
  obtain ⟨t,ht⟩ := r.fair (often i p)
  obtain ⟨n,hn,a,h⟩ := settled i t ht
  exact ⟨i,hi,n,hi.trans hn,p,a,h⟩

end Knowing.MarkedOracle
