import ReasonProblem.Quantifiers.Row
import ReasonProblem.Quantifiers.Evidence
import ReasonProblem.Higher.Expand

/-! Each row has one execution on a supplied three-individual
system. This gives neither the input nor a simultaneous test of all rows. -/
namespace ReasonProblem.Quantifiers
open Possibility Current Higher Decision Completions StabilitySearch
noncomputable section
namespace Execution
open Row

variable {s : World} {i : Count} {b : Bool}

theorem step (n : ℕ)
    (h : Returns look run s (if Higher.test s i n then .finish else .extend i (reached s n)) b) :
    Returns look run s (.consult i (reached s n)) b :=
  .query rfl h

theorem halts (a : Accepts s i) : Returns look run s (begin i) true := by
  obtain ⟨n,h,m⟩ := Higher.first a
  suffices ∀ j k, j+k = n → Returns look run s (.consult i (reached s j)) true from
    this 0 n (zero_add _)
  intro j k
  induction k generalizing j with
  | zero =>
    intro e
    obtain rfl : j = n := by omega
    apply step
    rw [h]
    exact .done rfl
  | succ k ih =>
    intro e
    apply step
    rw [m j (by omega)]
    exact .query rfl (ih (j+1) (by omega))

def Trace (s : World) (i : Count) : Action → Prop
  | .consult j a => i = j ∧ ∃ n, a = reached s n
  | .extend j a => i = j ∧ ∃ n, a = reached s n
  | .finish => Accepts s i

theorem preserved {x : Action} (a : Trace s i x) {q : Count} {k : Bool → Action}
    (e : run x = .inr (q,k)) : Trace s i (k (look s q)) := by
  cases x with
  | finish => contradiction
  | consult j u =>
    obtain ⟨rfl,n,rfl⟩ := a
    rw [run] at e
    cases Sum.inr.inj e
    change Trace s i (if Higher.test s i n then .finish else .extend i (reached s n))
    cases h : Higher.test s i n with
    | true => exact ⟨n,h⟩
    | false => exact ⟨rfl,n,rfl⟩
  | extend j u =>
    obtain ⟨rfl,n,rfl⟩ := a
    rw [run] at e
    cases Sum.inr.inj e
    exact ⟨rfl,n+1,rfl⟩

theorem positive {x : Action} (h : Returns look run s x b) (a : Trace s i x) :
    b = true ∧ Accepts s i := by
  induction h with
  | @done u b e =>
    cases u with
    | finish => exact ⟨(Sum.inl.inj e).symm,a⟩
    | _ => contradiction
  | query e _ ih => exact ih (preserved a e)

def program := Expand.expand run
def start (i : Count) := Expand.Box.base (begin i)

theorem execution (t p : Replies) (i : ℕ) (b : Bool) :
    Returns answer program (bundle t p) (start (standard.symm i)) b ↔
      b = true ∧ Meets t i p := by
  refine ⟨fun h => positive (Expand.exact_run.mp h) ⟨rfl,0,rfl⟩,?_⟩
  rintro ⟨rfl,h⟩
  exact Expand.exact_run.mpr (halts h)

end Execution
end
end ReasonProblem.Quantifiers
