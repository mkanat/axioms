import ReasonProblem.Interpreter.Step

/-! The two properties needed of a bounded evaluation. It can never
issue a wrong answer, and at all sufficient depths it issues the answer. -/
namespace ReasonProblem.Simulate
open Current Arithmetic Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Returns (f : Count → Count) (y : Count) : Prop where
  safe : ∀ n, f n = zero ∨ f n = next y
  ready : ∃ m, ∀ n, m ≤ₙ n → f n = next y

namespace Returns
variable {f g : Count → Count} {x y : Count}

theorem output (x : Count) : Returns (fun _ => next x) x :=
  ⟨fun _ => .inr rfl,⟨zero,fun _ _ => rfl⟩⟩

theorem change (h : Returns f x) (e : ∀ i, g i = f i) : Returns g x := by
  obtain ⟨m,k⟩ := h.ready
  exact ⟨fun i => (e i).symm ▸ h.safe i,⟨m,fun i u => (e i).trans (k i u)⟩⟩

theorem after (h : Returns f x) (k : Engine) (a : Returns (fun i => k i x) y) :
    Returns (fun i => waitFor (f i) (k i)) y := by
  constructor
  · intro i
    rcases h.safe i with e|e
    · exact .inl ((congrArg (fun j => waitFor j (k i)) e).trans (waits _))
    rw [e,got]
    exact a.safe _
  obtain ⟨m,r⟩ := h.ready
  obtain ⟨n,t⟩ := a.ready
  refine ⟨plus m n,?_⟩
  intro i e
  rw [r i ((le_sum _ _).chain e),got]
  exact t _ ((le_sum_right _ _).chain e)

theorem delay (e : f zero = zero) (h : Returns (fun n => f (next n)) y) : Returns f y := by
  constructor
  · intro n
    rcases split n with rfl|⟨i,rfl⟩
    · exact .inl e
    exact h.safe _
  obtain ⟨m,r⟩ := h.ready
  refine ⟨next m,?_⟩
  intro n b
  rcases split n with rfl|⟨i,rfl⟩
  · exact (not_lt_zero _ b).elim
  exact r _ b.lower

theorem unique (h : Returns f x) (a : Returns f y) : x = y := by
  obtain ⟨m,r⟩ := h.ready
  obtain ⟨n,t⟩ := a.ready
  exact cancel ((r _ (le_sum m n)).symm.trans (t _ (le_sum_right m n)))

end Returns
end ReasonProblem.Simulate
