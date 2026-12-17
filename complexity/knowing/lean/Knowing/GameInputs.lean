import Knowing.GameThreshold

/-! # Checking the pointer and split clauses against an active row -/

noncomputable section
namespace Knowing.WidthGame
open Finset Knowing.PrefixProof
open scoped Classical

variable {S X : Type} {k : ℕ} {G : Game S} {g : X → Finset X} {root : X}
    {start : S} {u : Place X} {a : Signal S X k → Bool}

def ActiveCase (G : Game S) (g : X → Finset X) (root : X) (start : S)
    (u : Place X) (d : View S X k) :=
  allowed G d.data ∧ (u.1 = root → d.data = some (start,0)) ∧
    ∀ b, (d.dest b).1 ∈ g u.1

/-- In particular, row-local gates evaluated at an active view satisfy their
truth tables and every set of choices can select its designated child. -/
theorem gate (ok : Admissible G g root start u a) (enabled : a (.active u) = true)
    (fn : View S X k → Bool) (flip : Bool)
    (valid : ∀ d, ActiveCase G g root start u d → fn d = true) :
    a (.bit u fn flip) = true := by
  cases ok with
  | off _ _ h _ => simp [h] at enabled
  | on d _ bits safe initial choices _ _ =>
    exact (bits fn flip).trans (valid d ⟨safe,initial,choices⟩)

theorem start_enabled (ok : Admissible G g root start (root,false) a) :
    a (.active (root,false)) = true := by
  cases ok with
  | off _ ne => exact (ne rfl).elim
  | on _ h => exact h

def arrow (u : Place X) (b : Bool) (v : Place X) : Signal S X k :=
  .bit u (fun d => decide (d.dest b = v)) false

def send (G : Game S) (u : Place X) (b : Bool) (fn : Mark S k → Bool) : Signal S X k :=
  .bit u (fun d => fn (step G b (d.response b) d.data)) false

/-- The enabling clause and both conditional equalities hold for every bit
of the selected successor, including its live flag and clock. -/
theorem transfer (ok : Admissible G g root start u a) (enabled : a (.active u) = true)
    {b : Bool} {v : Place X} (hit : a (arrow u b v) = true) :
    a (.active v) = true ∧ ∀ fn : Mark S k → Bool,
      a (.bit v (fun d => fn d.data) false) = a (send G u b fn) := by
  cases ok with
  | off _ _ h _ => simp [h] at enabled
  | on d _ bits _ _ _ active edge =>
    simp only [arrow,bits,decide_eq_true_eq] at hit
    subst v
    exact ⟨active b,fun fn => (edge b fn).trans (bits (fun v => fn (step G b (v.response b) v.data)) false).symm⟩

/-- Encode ¬P ∨ A ∨ B ∨ C with a new wire z. On active rows choose z = B ∨ C.
On disabled rows z copies the truth of B. This also works for negative B. -/
theorem split_guard (p a b c z : Bool)
    (on : p = true → (a || b || c) = true ∧ z = (b || c))
    (off : p = false → z = b) :
    (!p || a || z) = true ∧ (!z || b || c) = true := by
  revert p a b c z
  decide

/-- When the guard is true the two halves imply the original triple. -/
theorem recover_guard (a b c z : Bool) (head : (a || z) = true)
    (tail : (!z || b || c) = true) : (a || b || c) = true := by
  revert a b c z
  decide

/-- A local split variable with either polarity can track its second literal
when the row is inactive. This includes conditional equality to a child. -/
theorem split_row (ok : Admissible G g root start u a)
    (ext : Bool) (b c : View S X k → Bool) (pos last : Bool)
    (valid : a (.active u) = true →
      (ext || (a (.bit u b false) == pos) || (a (.bit u c false) == last)) = true) :
    let z := a (.bit u (fun d => (b d == pos) || (c d == last)) (!pos))
    (!a (.active u) || ext || z) = true ∧
      (!z || (a (.bit u b false) == pos) || (a (.bit u c false) == last)) = true := by
  apply split_guard
  · intro on
    refine ⟨valid on,?_⟩
    cases ok with
    | off _ _ h => simp [h] at on
    | on _ _ bits => simp only [bits]
  · intro off
    cases ok with
    | off _ _ _ bits => cases pos <;> simp [bits,shade]
    | on _ h => simp [h] at off

end Knowing.WidthGame
