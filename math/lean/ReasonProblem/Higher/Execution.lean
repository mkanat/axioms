import ReasonProblem.Higher.Control
import ReasonProblem.Higher.Tables
import ReasonProblem.Higher.Expand

/-! Relate the two-row comparison strategy to the two searches. -/
namespace ReasonProblem.Higher
open Current StabilitySearch Completions Evidence Possibility Selection Loop Decision
noncomputable section

theorem unique_answer {W S Q Y : Type} {read : W → Q → Y} {f : Strategy S Q Y}
    {s : W} {z : S} {a b : Bool} (h : Returns read f s z a) (k : Returns read f s z b) :
    a = b := by
  induction h with
  | done e =>
    cases k with
    | done t => exact Sum.inl.inj (e.symm.trans t)
    | query t _ => rw [e] at t; contradiction
  | query e _ ih =>
    cases k with
    | done t => rw [e] at t; contradiction
    | query t g =>
      rw [e] at t
      cases Sum.inr.inj t
      exact ih g

def program := Expand.expand Loop.run
def start (i : Count) := Expand.Box.base (Loop.begin i)

variable {s : World} {i : Count} {b : Bool}

theorem step (n : ℕ) (z : Bool)
    (h : Returns look Loop.run s (answered i (reached s n) z (test s (front z i) n)) b) :
    Returns look Loop.run s (.ask i (reached s n) z) b :=
  .query rfl h

theorem wins (a : Accepts s (front b i)) (no : ¬Accepts s (front (!b) i)) :
    Returns answer program s (start i) b := by
  apply Expand.exact_run.mpr
  obtain ⟨n,h,m⟩ := first a
  have r (k : ℕ) : test s (front (!b) i) k = false :=
    Bool.eq_false_iff.mpr fun e => no ⟨k,e⟩
  suffices ∀ j k, j+k = n → Returns look Loop.run s (.ask i (reached s j) true) b from
    this 0 n (zero_add _)
  intro j k
  induction k generalizing j with
  | zero =>
    intro e
    obtain rfl : j = n := by omega
    apply step
    cases b
    · rw [show test s (front true i) j = false from r j]
      apply step (z := false)
      rw [h]
      exact .done rfl
    rw [h]
    exact .done rfl
  | succ k ih =>
    intro e
    have blank (d : Bool) : test s (front d i) j = false := by
      have l := m j (by omega)
      have t := r j
      cases b <;> cases d <;> assumption
    apply step
    rw [blank]
    apply step (z := false)
    rw [blank]
    exact .query rfl (ih (j+1) (by omega))

def InRun (s : World) (i : Count) : Action → Prop
  | .ask j a _ => i = j ∧ ∃ n, a = reached s n
  | .extend j a => i = j ∧ ∃ n, a = reached s n
  | .finish d => Accepts s (front d i)

theorem preserved {x : Action} (a : InRun s i x) {q : Count} {k : Bool → Action}
    (e : Loop.run x = .inr (q,k)) : InRun s i (k (look s q)) := by
  cases x with
  | finish => contradiction
  | ask j u d =>
    obtain ⟨rfl,n,rfl⟩ := a
    rw [Loop.run] at e
    cases Sum.inr.inj e
    change InRun s i (answered i _ d (test s (front d i) n))
    cases h : test s (front d i) n with
    | true => exact ⟨n,h⟩
    | false => cases d <;> exact ⟨rfl,n,rfl⟩
  | extend j u =>
    obtain ⟨rfl,n,rfl⟩ := a
    rw [Loop.run] at e
    cases Sum.inr.inj e
    exact ⟨rfl,n+1,rfl⟩

theorem sound (h : Returns answer program s (start i) b) : Accepts s (front b i) := by
  have general {x : Action} (e : Returns look Loop.run s x b) (a : InRun s i x) :
      Accepts s (front b i) := by
    clear h
    induction e with
    | @done u _ r =>
      cases u with
      | finish d =>
        rw [Loop.run] at r
        cases Sum.inl.inj r
        exact a
      | _ => contradiction
    | query r _ ih => exact ih (preserved a r)
  exact general (Expand.exact_run.mp h) ⟨rfl,0,rfl⟩

end
end ReasonProblem.Higher
