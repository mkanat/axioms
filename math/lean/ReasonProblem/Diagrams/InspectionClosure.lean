import ReasonProblem.Diagrams.InspectionInduction

/-! One formula of Separation handles the comprehension rule at all internal
formula codes. The final output rule and the complete closure theorem use the
original finite book of proof rules. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target

namespace Carrier
variable {U : Universe} [Fragment U] {K : Carrier U}

open Raw Raw.Build
variable {ρ δ : Obj U}

theorem instanceRow (K : Carrier U) (p ρ δ : Obj U) :
    ∃ z, z ∈ᵛ power K.signs ∧ ∀ x, x ∈ᵛ K.signs →
      (x ∈ᵛ z ↔ K.holds p (K.addN ρ x) δ) := by
  let f := fun x => K.holds p (K.addN ρ x) δ
  have k : FormulaFor f :=
    K.holdsFormula (.param _) (K.bindTerm K.signs (.param _) (.here _)) (.param _)
  refine ⟨cut K.signs f k,powerAt.mpr (fun _ h => (cutAt.mp h).1),?_⟩
  exact fun x h => cutAt.trans ⟨And.right,fun t => ⟨h,t⟩⟩

theorem specified (l : ρ ∈ᵛ K.names) (r : δ ∈ᵛ K.rows) (p q : K.Token)
    (f : K.Moved empty (K.tag Ink.name empty) p.val q.val) :
    K.Check (comprehension q) ρ δ := by
  obtain ⟨z,t,k⟩ := K.instanceRow p.val ρ δ
  apply (noH l r).mpr
  intro g
  have a := bindIn r t
  apply (noH l a).mp ((everyH l r).mp g z t)
  apply (eachH l a).mpr
  intro x h
  have b := bindIn l h
  apply (iffH b a).mpr
  apply (bitH b a).trans
  apply (memEq (firstValue l h) (K.head t δ)).trans
  have u := (K.rowSupply.skip a r).mpr ⟨z,t,.refl _⟩
  exact (k x h).trans (f _ _ _ _ b b a r (atKeep K.termSupply b) u)

theorem inspectPrinciples (K : Carrier U) :
    Reflection.Closed K.alphabet principles K.records := by
  refine ⟨?_,?_,?_⟩
  · intro i
    exact prove (p := inductiveTest i) fun _ _ l r => generated l r i
  · intro p q f
    apply prove (p := comprehension q)
    intro ρ δ l r
    exact specified l r p q ((recordMove keep skip p q).mp f)
  intro x p h
  apply (recordGoal x p).mpr
  intro ρ δ l r
  have k := bindIn l x.property
  have g := proofAt (p := arrow (eqn (letter nil) (Raw.quote x)) p) h k r
  exact (arrowH k r).mp g ((sameH k r).mpr ((firstValue l x.property).trans
    (quoteV k x).symm))

theorem inspectionClosed (K : Carrier U) (em : Space.ClassicalCases) :
    Reflection.Closed K.alphabet calculus K.records :=
  ⟨K.inspectRewrite,K.inspectLogic em,K.inspectQuantifiers,K.inspectEquations,
    K.inspectPrinciples⟩

end Carrier

end Target

end ReasonProblem.Diagrams.Reflection
