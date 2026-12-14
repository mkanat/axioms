import RelationalSpace.Comparison.Betweenness

namespace ObserverAxioms.Comparison

variable {P : Type*} (C : Comparison P)

/-- Space Proposition 2 for a supplied transport witness. No existence premise for other rays. -/
theorem order_transport {a b c d x : P} (length : C.Congruent (a,b) (c,x))
    (ray : C.Between c x d ∨ C.Between c d x) :
    C.lt (a,b) (c,d) ↔ C.Between c x d ∧ x ≠ d := by
  rw [C.lt_congr length (C.congruent_equivalence.refl (c,d))]
  constructor
  · intro h
    have ne : x ≠ d := fun e => C.order.irrefl (c,d) (e ▸ h)
    exact ⟨ray.resolve_right (fun hr => C.lt_asymm h (C.lt_of_between hr ne.symm)), ne⟩
  · rintro ⟨h, ne⟩
    exact C.lt_of_between h ne


end ObserverAxioms.Comparison

namespace RelationalSpace.Comparison
export ObserverAxioms.Comparison
  (order_transport)
end RelationalSpace.Comparison
