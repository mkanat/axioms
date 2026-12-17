import ReasonProblem.Diagrams.OneSetIsItsOwnSingleton

/-! Keep precisely the old names and equality, even for a
presentation with many names per set. Quantifiers over objects can be read
back over those names one witness at a time. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Rearrangement
open FiniteProof Henkin SetProof

open Candidate
variable {B : Candidate} {V : Type} (e : B.Sound)
  (J : Exchange (B.universeOf e))

def relation (x y : B.D) := J.inside (read e x) (read e y)

def changed : Candidate := ⟨B.D,B.eq,relation e J⟩

theorem good (u : Deduction.Equality B) : Deduction.Equality (changed e J) := by
  refine ⟨u.refl,u.symm,u.trans,fun a b t c => ?_⟩
  have k := (equalAt e _ _).mp t
  exact ⟨J.agree k (.refl _),J.agree (.refl _) k⟩

theorem truth (p : Formula V) (ρ : V → B.D) (σ : V → Obj (B.universeOf e))
    (v : ∀ i, read e (ρ i) ≈ᵛ σ i) :
    Holds B.eq (relation e J) p ρ ↔ Holds Equal J.inside p σ := by
  have extend {W : Type} {s : W → B.D} {t : W → Obj (B.universeOf e)}
      (u : ∀ i, read e (s i) ≈ᵛ t i) {a x} (w : read e a ≈ᵛ x) :
      ∀ j, read e (place s a j) ≈ᵛ place t x j := by
    rintro (_|i)
    · exact w
    exact u i
  induction p with
  | equal i j => exact (equalAt e _ _).trans (eqEq (v i) (v j))
  | member i j => exact J.agree (v i) (v j)
  | bot => exact Iff.rfl
  | and _ _ l r => exact and_congr (l _ _ v) (r _ _ v)
  | or _ _ l r => exact or_congr (l _ _ v) (r _ _ v)
  | imp _ _ l r => exact imp_congr (l _ _ v) (r _ _ v)
  | all _ ih =>
    constructor
    · intro k x
      obtain ⟨a,u⟩ := represents e x
      exact (ih _ _ (extend v u)).mp (k a)
    exact fun k a => (ih _ _ (extend v (.refl (read e a)))).mpr (k _)
  | ex _ ih =>
    constructor
    · rintro ⟨a,k⟩
      exact ⟨_,(ih _ _ (extend v (.refl (read e a)))).mp k⟩
    rintro ⟨x,k⟩
    obtain ⟨a,u⟩ := represents e x
    exact ⟨a,(ih _ _ (extend v u)).mpr k⟩

theorem readsAt (p : Formula Empty) : (changed e J).Tests p ↔ J.Valid p :=
  truth e J p Empty.elim Empty.elim (fun i => i.elim)

theorem splits (h : Full (B.universeOf e)) : Splits.Arbitrary (changed e J) := by
  intro V p ρ
  let U := B.universeOf e
  let σ := fun i => read e (ρ i)
  obtain ⟨q,w⟩ := J.express (C := base U) p (fun _ => σ) (fun _ => .param _)
  have t := (w ()).trans (truth e J p ρ σ (fun _ => .refl _)).symm
  exact (h.casesAt q ((base U).env ())).imp t.mp (not_congr t).mp

end Target.Rearrangement

end ReasonProblem.Diagrams.Reflection
