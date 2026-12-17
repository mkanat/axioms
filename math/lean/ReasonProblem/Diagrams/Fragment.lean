import ReasonProblem.Diagrams.SetDefinitions

/-! Hypotheses on the proposed interpretation, used only in the negative
argument. Separation takes a formula of the pure language and a parameter
assignment. It cannot take an arbitrary external predicate. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

open FiniteProof
variable {U : Universe}

abbrev TrueIn (U : Universe) (p : Formula Empty) :=
  Holds (@Equal U) Mem p Empty.elim

class Fragment (U : Universe) : Prop where
  empty : TrueIn U SetLanguage.emptySet
  pair : TrueIn U SetLanguage.pairing
  union : TrueIn U SetLanguage.union
  power : TrueIn U SetLanguage.powerSet
  infinity : TrueIn U SetLanguage.infinity
  separate : ∀ {V : Type} (q : Formula (Option V)) (ρ : V → Obj U),
    Holds Equal Mem (SetLanguage.separation q) ρ

theorem extensional (U : Universe) : TrueIn U SetLanguage.extensionality :=
  fun _ _ h => ext (fun t => ⟨(h t).1,(h t).2⟩)

variable [Fragment U]

theorem realizeEmpty : Realized (U := U) (fun _ => False) := by
  obtain ⟨e,k⟩ := Fragment.empty (U := U)
  exact ⟨e,fun t => ⟨k t,False.elim⟩⟩

theorem realizePair (x y : Obj U) : Realized (fun t => t ≈ᵛ x ∨ t ≈ᵛ y) := by
  obtain ⟨u,k⟩ := Fragment.pair (U := U) x y
  exact ⟨u,fun t => ⟨(k t).1,(k t).2⟩⟩

theorem realizeUnion (x : Obj U) : Realized (fun t => ∃ z, z ∈ᵛ x ∧ t ∈ᵛ z) := by
  obtain ⟨u,k⟩ := Fragment.union (U := U) x
  exact ⟨u,fun t => ⟨(k t).1,(k t).2⟩⟩

theorem realizePower (x : Obj U) : Realized (fun t => t ⊆ᵛ x) := by
  obtain ⟨u,k⟩ := Fragment.power (U := U) x
  exact ⟨u,fun t => ⟨(k t).1,(k t).2⟩⟩

theorem realizeSubset (x : Obj U) {p : Obj U → Prop} (h : FormulaFor p) :
    Realized (fun t => t ∈ᵛ x ∧ p t) := by
  obtain ⟨q,k⟩ := h
  obtain ⟨u,l⟩ := Fragment.separate q ((base U).env ()) x
  refine ⟨u,fun t => ?_⟩
  have m := l t
  apply (Iff.intro m.1 m.2).trans
  apply and_congr Iff.rfl
  apply Iff.trans _ (k ((),t))
  apply Coding.renamed
  rintro (_|i) <;> rfl

def empty : Obj U := make _ realizeEmpty
def pair (x y : Obj U) := make _ (realizePair x y)
def union (x : Obj U) := make _ (realizeUnion x)
def power (x : Obj U) := make _ (realizePower x)
def cut (x : Obj U) (p : Obj U → Prop) (h : FormulaFor p) := make _ (realizeSubset x h)

variable {x y t : Obj U} {p : Obj U → Prop}

theorem nothing : ¬t ∈ᵛ empty := fun h => made.mp h
theorem pairAt : t ∈ᵛ pair x y ↔ t ≈ᵛ x ∨ t ≈ᵛ y := made
theorem unionAt : t ∈ᵛ union x ↔ ∃ z, z ∈ᵛ x ∧ t ∈ᵛ z := made
theorem powerAt : t ∈ᵛ power x ↔ t ⊆ᵛ x := made
theorem cutAt {h : FormulaFor p} : t ∈ᵛ cut x p h ↔ t ∈ᵛ x ∧ p t := made

end Target

end ReasonProblem.Diagrams.Reflection
