import ReasonProblem.Quantifiers.Both

/-! Name all countable rows of observable claims by the one finite
reader and table trial. The table itself can vary in this proof. -/
namespace ReasonProblem.Quantifiers
open Possibility Current Higher Higher.Loop
noncomputable section
open Classical

def Meets (t : Replies) (i : ℕ) (x : Replies) :=
  Accepts (bundle t x) (standard.symm i)

theorem meets_iff (t : Replies) (i : ℕ) (x : Replies) :
    Meets t i x ↔ ∃ n, t (standard (slot (standard.symm i) (state x n))) = true := by
  simp only [Meets,Accepts,Higher.checks]

theorem joint_meet {f g : Replies → Replies} (a : Continuous f) (b : Continuous g) (i : ℕ) :
    Open (fun x => Meets (f x) i (g x)) := by
  intro x k
  obtain ⟨n,t⟩ := (meets_iff _ _ _).mp k
  let j := standard (slot (standard.symm i) (state (g x) n))
  obtain ⟨l,u⟩ := a x (j+1)
  obtain ⟨m,v⟩ := b x n
  refine ⟨max l m,fun y e => (meets_iff _ _ _).mpr ⟨n,?_⟩⟩
  rw [← states.mpr ⟨rfl,v y (cut e (le_max_right ..))⟩]
  exact (u y (cut e (le_max_left ..)) j (by omega)).symm.trans t

def mark (O : ℕ → Replies → Prop) (a : Count) :=
  ∃ i u, slot (standard.symm i) u = a ∧
    ∀ p n, state p n = u → O i p

theorem at_row (O : ℕ → Replies → Prop) (i : ℕ) (u : Loop.State) :
    pattern (mark O) (standard (slot (standard.symm i) u)) = true ↔
      ∀ p n, state p n = u → O i p := by
  simp only [pattern,Equiv.symm_apply_apply,decide_eq_true_eq,mark]
  constructor
  · rintro ⟨j,w,e,t⟩
    obtain ⟨h,rfl⟩ := Loop.unique e
    cases standard.symm.injective h
    exact t
  exact fun t => ⟨i,u,rfl,t⟩

theorem listable {O : ℕ → Replies → Prop} (h : ∀ i, Open (O i)) :
    ∃ t, ∀ i x, Meets t i x ↔ O i x := by
  refine ⟨pattern (mark O),fun i x => ?_⟩
  rw [meets_iff]
  constructor
  · rintro ⟨n,k⟩
    exact (at_row O i _).mp k x n rfl
  intro k
  obtain ⟨n,e⟩ := h i x k
  refine ⟨n,(at_row O i _).mpr ?_⟩
  intro p j g
  exact e p (states.mp g.symm).2

end
end ReasonProblem.Quantifiers
