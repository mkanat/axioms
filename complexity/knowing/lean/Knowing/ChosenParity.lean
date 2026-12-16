import Knowing.SingleYes

/-!
# Learning one parity equation on a polynomial batch

The subset may be chosen after seeing all questions. Its size need not
be bounded by a constant. The only restrictions are that it be nonempty
and that the announced parity be right.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Batch Finset
open scoped Classical

def ChosenParity (D : Word → Bool) :=
  ∃ m : ℕ → ℕ, E unary m ∧
    ∃ R : ∀ n, Requests (m n) → Finset (Fin (m n)) × Bool, Point unary R ∧
      ∀ n q, (∀ i, (q i).length ≤ n) →
        (R n q).1.Nonempty ∧ parity (R n q).1 (D ∘ q) = (R n q).2

namespace ChosenParity

variable {D : Word → Bool} {m : ℕ}

def mark (s : Finset (Fin m)) : Fin (m+1) :=
  if h : s.Nonempty then (first s h).succ else 0

def veto (a : Finset (Fin m) × Bool) := if a.2 then 0 else mark a.1

theorem mismatch {y : Fin m → Bool} {a : Finset (Fin m) × Bool}
    (h : a.1.Nonempty) (ok : parity a.1 y = a.2) :
    ∃ i, y i ≠ decide (i.succ = veto a) := by
  by_contra! all
  cases b : a.2 with
  | true =>
    have zero : y = fun _ => false := funext fun i => by simpa [veto,b] using all i
    simp [zero,parity,b,Bool.mul_eq_and] at ok
  | false =>
    have eq : y = unitMask (first a.1 h) := by
      funext i
      rw [all,unitMask,Bool.eq_iff_iff]
      simp [veto,b,mark,h]
    have yes := (unit_parity (first a.1 h) a.1).mpr (picked a.1 h)
    rw [eq,yes,b] at ok
    contradiction

theorem mark_time {I : Type} {e : I → Word} {m : I → ℕ} {s : ∀ i, Finset (Fin (m i))}
    (h : E e s) : E e (fun i => mark (s i)) := by
  let p := fun i => (s i).Nonempty
  apply h.nonempty.cases
  · have f := (h.on p).first fun i => i.property
    apply f.val.succ.transport
    intro i
    rw [mark,dite_eq_left i.property]
    rfl
  apply (fixed 0).transport
  intro i
  rw [mark,dite_eq_right i.property]
  rfl

theorem single (h : ChosenParity D) : SingleYes D := by
  obtain ⟨m,a,R,t,ok⟩ := h
  refine ⟨m,a,fun n q => veto (R n q),?_,fun n q le => ?_⟩
  · have b := mark_time (E.fst t)
    have z : E (extra unary (fun n => Requests (m n))) (fun x => (0 : Fin (m x.1+1))) :=
      (fixed 0).transport fun _ => rfl
    exact (E.snd t).test.choose z b
  obtain ⟨pos,truth⟩ := ok n q le
  exact mismatch pos truth

theorem easy (h : D ∈ P) : ChosenParity D := by
  let Q := fun _ : ℕ => Requests 1
  have ans := ((inner unary Q).apply (fixed 0)).runBool h
  refine ⟨_,fixed 1,fun _ q => ({0},D (q 0)),(fixed {0}).pair ans,fun n q _ => ?_⟩
  simp [parity]

end ChosenParity

theorem parity_iff : ChosenParity Book.counter ↔ P = NP :=
  ⟨fun h => single_yes_iff.mp h.single,fun h => ChosenParity.easy (Book.search_iff.mp h)⟩

end Knowing
