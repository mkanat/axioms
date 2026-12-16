import Mathlib.Data.Int.Basic

/-! The role of finite generation in induction. This file has no assumption
that the domain consists only of reachable elements. -/
namespace ReasonProblem.Generation
universe u
variable {X : Type u}

inductive Reached (z : X) (step : X → X) : X → Prop where
  | start : Reached z step z
  | more {x : X} : Reached z step x → Reached z step (step x)

theorem induction_iff (z : X) (step : X → X) :
    (∀ P : X → Prop, P z → (∀ x, P x → P (step x)) → ∀ x, P x) ↔
      ∀ x, Reached z step x := by
  refine ⟨fun all => all _ .start (fun _ h => .more h), ?_⟩
  intro all P base next x
  induction all x with
  | start => exact base
  | more _ ih => exact next _ ih

/-- A disjoint copy of the integers satisfies the local successor rules.
Its presence is explicitly excluded by finite generation from the start. -/
def shift : ℕ ⊕ ℤ → ℕ ⊕ ℤ
  | .inl n => .inl (n+1)
  | .inr i => .inr (i+1)

theorem extra_chain :
    Function.Injective shift ∧
    (∀ x, shift x ≠ .inl 0) ∧
    (∀ x, x ≠ .inl 0 → ∃ y, shift y = x) ∧
    ¬Reached (.inl 0) shift (.inr 0) := by
  refine ⟨?_, ?_, ?_, ?_⟩
  · rintro (x|x) (y|y) <;> simp [shift]
  · rintro (x|x) <;> simp [shift]
  · rintro (_|i) h
    · rename_i n
      cases n with
      | zero => exact (h rfl).elim
      | succ n => exact ⟨.inl n,rfl⟩
    exact ⟨.inr (i-1),by simp [shift]⟩
  have left (x) (h : Reached (.inl 0) shift x) : ∃ n, x = .inl n := by
    induction h with
    | start => exact ⟨0,rfl⟩
    | more _ ih =>
      obtain ⟨n,rfl⟩ := ih
      exact ⟨n+1,rfl⟩
  intro h
  obtain ⟨_,eq⟩ := left _ h
  cases eq

end ReasonProblem.Generation
