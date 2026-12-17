import Knowing.VisibleEvents
import Mathlib.Data.Finset.Max
import Mathlib.Data.Nat.Find

/-! # Keeping an input size active up to the first mistake -/

noncomputable section
namespace Knowing.Provability
open Finset
open scoped Classical

/-- Each successful search opens a new interval of lengths for a
clocked SAT solver. Evidence of a failure takes time to obtain. -/
structure Schedule where
  start : ℕ → ℕ → Prop
  later : ∀ i s t, s ≤ t → start i s → start i t
  fails : ℕ → ℕ → Prop
  known : ℕ → ℕ → ℕ → Prop
  sound : ∀ i m n, known i m n → fails i m
  learns : ∀ i m, fails i m → ∃ s, ∀ n ≥ s, known i m n

namespace Schedule
variable (S : Schedule)

def active (n : ℕ) := ∃ i ≤ n, S.start i n ∧
  ¬∃ m < n, i ≤ m ∧ S.start i m ∧ S.known i m n

def lateErrors := ∀ i lo, ∃ m ≥ lo, S.fails i m

/-- Even instantly verified errors cannot close the interval until the
next size. In particular this works without a clock for finding errors. -/
theorem hit (bad : S.lateErrors) {i : ℕ} (began : ∃ s, S.start i s) :
    ∃ m, S.active m ∧ S.fails i m := by
  have ex : ∃ m, i ≤ m ∧ S.start i m ∧ S.fails i m := by
    obtain ⟨s,h⟩ := began
    obtain ⟨m,hm,f⟩ := bad i (s+i)
    exact ⟨m,by omega,S.later i s m (by omega) h,f⟩
  let m := Nat.find ex
  obtain ⟨le,st,err⟩ := Nat.find_spec ex
  refine ⟨m,⟨i,le,st,?_⟩,err⟩
  rintro ⟨n,lt,b,s,h⟩
  exact Nat.find_min ex lt ⟨b,s,S.sound i n m h⟩

theorem closed (bad : S.lateErrors) (i : ℕ) :
    ∃ t, ∀ n ≥ t, S.start i n →
      ∃ m < n, i ≤ m ∧ S.start i m ∧ S.known i m n := by
  by_cases ex : ∃ s, S.start i s
  · obtain ⟨s,h⟩ := ex
    obtain ⟨m,hm,f⟩ := bad i (s+i)
    obtain ⟨u,done⟩ := S.learns i m f
    exact ⟨m+u+1,fun n hn _ =>
      ⟨m,by omega,by omega,S.later i s m (by omega) h,done n (by omega)⟩⟩
  exact ⟨0, fun n _ st => (ex ⟨n,st⟩).elim⟩

/-- If the stream opens only finitely many intervals, there are only
finitely many active sizes, irrespective of the delay before each close. -/
theorem ends (bad : S.lateErrors) {k : ℕ}
    (few : ∀ i n, S.start i n → i < k) :
    ∃ t, ∀ n ≥ t, ¬S.active n := by
  choose t ht using S.closed bad
  refine ⟨(range k).sup t, ?_⟩
  rintro n hn ⟨i,_,openAt,clear⟩
  have h : t i ≤ (range k).sup t := le_sup (mem_range.mpr (few i n openAt))
  exact clear (ht i n (h.trans hn) openAt)

/-- A solver works on every length selected by the schedule. -/
def solves := ∃ i, ∀ m, S.active m → ¬S.fails i m

theorem selected (bad : S.lateErrors)
    (patch : ∀ t, ∃ i, ∀ m < t, ¬S.fails i m)
    (order : ∀ i j n, i ≤ j → S.start j n → S.start i n) :
    S.solves ↔ ¬∀ i, ∃ s, S.start i s := by
  constructor
  · rintro ⟨i,ok⟩ all
    obtain ⟨m,on,f⟩ := S.hit bad (all i)
    exact ok m on f
  intro stop
  push Not at stop
  obtain ⟨k,h⟩ := stop
  obtain ⟨t,done⟩ := S.ends (k := k) bad fun i n st =>
    lt_of_not_ge fun le => h n (order k i n le st)
  obtain ⟨i,ok⟩ := patch t
  exact ⟨i, fun m on => ok m (lt_of_not_ge fun le => done m le on)⟩

end Schedule

end Knowing.Provability
