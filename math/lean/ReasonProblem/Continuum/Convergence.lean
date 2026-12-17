import ReasonProblem.Continuum.Suprema

/-! No modulus or program is supplied to the convergence proof. -/
namespace ReasonProblem.Continuum
open Continuum.Order

def Settles (u : ℕ → Number) :=
  ∀ e : Number, 0 < e → ∃ i, ∀ j ≥ i, ∀ k ≥ i, |u j - u k| < e

def Converges (u : ℕ → Number) (l : Number) :=
  ∀ e : Number, 0 < e → ∃ i, ∀ j ≥ i, |u j - l| < e

def tails (u : ℕ → Number) : Set Number := {x | ∃ i, ∀ j ≥ i, x ≤ u j}

theorem squeeze {u : ℕ → Number} {e : Number} {i : ℕ}
    (h : ∀ j ≥ i, ∀ k ≥ i, |u j - u k| < e) :
    u i - e ∈ tails u ∧ u i + e ∈ upperBounds (tails u) := by
  constructor
  · exact ⟨i,fun j t => by linarith [(abs_lt.mp (h j t i le_rfl)).1]⟩
  rintro x ⟨j,t⟩
  have r := (abs_lt.mp (h (max i j) (le_max_left ..) i le_rfl)).2
  linarith [t (max i j) (le_max_right ..)]

theorem converges {u : ℕ → Number} (h : Settles u) :
    Converges u (sSup (tails u)) := by
  intro e he
  obtain ⟨i,t⟩ := h (e/2) (half_pos he)
  obtain ⟨a,b⟩ := squeeze t
  have s := le_csSup (s := tails u) ⟨_,b⟩ a
  have r := csSup_le (s := tails u) ⟨_,a⟩ b
  refine ⟨i,fun j hj => abs_lt.mpr ?_⟩
  have g := abs_lt.mp (t j hj i le_rfl)
  constructor <;> linarith

theorem increasing {u : ℕ → Number} (inc : Monotone u) (bd : BddAbove (Set.range u)) :
    Converges u (sSup (Set.range u)) := by
  intro e he
  obtain ⟨_,⟨i,rfl⟩,t⟩ := exists_lt_of_lt_csSup (Set.range_nonempty u)
    (sub_lt_self (sSup (Set.range u)) he)
  refine ⟨i,fun j hj => abs_lt.mpr ?_⟩
  constructor <;> linarith [inc hj,le_csSup bd (Set.mem_range_self j)]

theorem on_systems (s : ℕ → Line) (h : Settles (number ∘ s)) :
    ∃ t : Line, Converges (number ∘ s) (number t) :=
  ⟨give _,by rw [recovers]; exact converges h⟩

end ReasonProblem.Continuum
