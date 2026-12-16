import ReasonSpace.Foundations.Shares

namespace ReasonSpace.Paper
variable {I : Type*}

/-- Formation with *distinct* children. Equal subtrees can be discarded. -/
inductive Formed : W I → Prop
  | single (i : I) : Formed (atom i)
  | group {x y : W I} : Formed x → Formed y → x ≠ y → Formed (pair x y)

theorem formed_iff [Fintype I] {x : W I} : Formed x ↔ Valid x := by
  constructor
  · intro g
    induction g with
    | single i => exact atom_valid i
    | group _ _ _ a b => exact a.pairing b
  intro h
  obtain ⟨t,rfl⟩ := h.finite
  clear h
  induction t with
  | point i => exact Formed.single i
  | joint a b g k =>
    change Formed (pair (weights a) (weights b))
    by_cases eq : weights a = weights b
    · rwa [eq,pair_self]
    exact .group g k eq

end ReasonSpace.Paper
