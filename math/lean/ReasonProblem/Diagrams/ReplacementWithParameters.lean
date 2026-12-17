import ReasonProblem.Diagrams.ReadingReplacement

/-! The closed instances suffice for every expressible binary relation.
Rename just the finitely many parameters appearing in the formula. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

open Coding
variable {U : Universe} {V : Type} {r : Obj U → Obj U → Prop}

def assignPair (ρ : V → Obj U) (u : Obj U × Obj U) := place (place ρ u.1) u.2

theorem twoPlaces (d : Obj U) (p : Formula (Option (Option V))) (ρ : V → Obj U) :
    ∃ (W : Type) (_ : Slots W) (q : Formula (Option (Option W))) (σ : W → Obj U),
      ∀ x y, binary Equal Mem p ρ x y ↔ binary Equal Mem q σ x y := by
  obtain ⟨W,k,σ,f⟩ := SetProof.positions d p (place (place ρ d) d)
  have u : ∀ i, Occurs p i → Provide (assignPair ρ) (assignPair σ) i := by
    rintro (_|(_|i)) h
    · exact ⟨none,fun _ => .refl _⟩
    · exact ⟨some none,fun _ => .refl _⟩
    obtain ⟨j,e⟩ := f (some (some i)) h
    change ρ i = σ j at e
    exact ⟨some (some j),fun _ => (congrArg (fun t => ρ i ≈ᵛ t) e) ▸ Equal.refl _⟩
  obtain ⟨q,e⟩ := relabel p _ _ u
  exact ⟨W,k,q,σ,fun x y => e (x,y)⟩

theorem Replaces.change {D : Type} {e m p q : D → D → Prop} (h : Replaces e m p)
    (g : ∀ x y, p x y ↔ q x y) : Replaces e m q := by
  intro a k
  have t : TotalSingle e m p a := by
    intro x u
    obtain ⟨⟨y,w⟩,d⟩ := k x u
    exact ⟨⟨y,(g _ _).mpr w⟩,fun y z l r => d y z ((g _ _).mp l) ((g _ _).mp r)⟩
  obtain ⟨b,v⟩ := h a t
  exact ⟨b,fun y => (v y).trans (exists_congr fun x => and_congr Iff.rfl (g x y))⟩

def Full (U : Universe) := ∀ p, ZFC p → TrueIn U p

theorem Full.fragment (h : Full U) : Fragment U :=
  SetProof.fragment fun _ k => h _ (.tested k)

theorem Full.replaces (h : Full U) (a : Relation r) : Replaces Equal Mem r := by
  obtain ⟨d,_⟩ := h _ (.tested .empty)
  obtain ⟨p,f⟩ := a (Term.here (base U)).old (.here _)
  obtain ⟨W,k,q,σ,t⟩ := twoPlaces d p ((base U).env ())
  have v := instantiate (S := @Rep) (SetLanguage.replacement q) (fun _ j => h _ (.replace j))
    (.start ⟨q,rfl⟩) k σ
  exact ((replacementAt q σ).mp v).change fun x y =>
    (t x y).symm.trans (f (((),x),y))

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
