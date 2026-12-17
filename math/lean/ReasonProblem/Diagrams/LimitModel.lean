import ReasonProblem.Diagrams.LimitClauses

/-! Read atomic decisions as membership and equality on signs. A formula is
true in this limit exactly when its renamed copy is accepted. Every finite
conjunction of truths in the limit can still be realized by a presentation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

variable {V : Type}

def diagram : Candidate where
  D := Sign
  eq i j := Accept (.equal i j)
  mem i j := Accept (.member i j)

theorem pluggedRename (p : Formula (Option V)) (f : V → Sign) (i : Sign)
    {U : Universe} {ρ : Sign → Obj U} :
    Holds Equal Mem (plug (rename p (liftVar f)) i) ρ ↔
    Holds Equal Mem (rename p (place f i)) ρ := by
  apply (plugged _ _ _).trans
  apply (renamed _ _ p _ _ (fun j => ρ (place f i j)) _).trans
  · exact (renamed _ _ _ _ _ _ (fun _ => rfl)).symm
  rintro (_|j) <;> rfl

theorem plugDecision (p : Formula (Option V)) (f : V → Sign) (i : Sign) :
    Accept (plug (rename p (liftVar f)) i) ↔ Accept (rename p (place f i)) :=
  ⟨fun k => k.pass fun _ _ h => (pluggedRename p f i).mp h,
    fun k => k.pass fun _ _ h => (pluggedRename p f i).mpr h⟩

variable (em : Space.ClassicalCases) (s : Often start)
include em s

theorem truth (p : Formula V) (f : V → Sign) :
    Accept (rename p f) ↔ Holds diagram.eq diagram.mem p f := by
  induction p with
  | equal | member => exact Iff.rfl
  | bot => exact ⟨Accept.bottom em s,False.elim⟩
  | and _ _ l r => exact Accept.conjunction.trans (and_congr (l f) (r f))
  | or _ _ l r => exact (Accept.alternative em).trans (or_congr (l f) (r f))
  | imp _ _ l r => exact (Accept.implies em).trans (imp_congr (l f) (r f))
  | all p h =>
    apply (Accept.every em s).trans
    exact forall_congr' fun i => (plugDecision p f i).trans (h _)
  | ex p h =>
    apply (Accept.someLetter em s).trans
    exact exists_congr fun i => (plugDecision p f i).trans (h _)

theorem satisfies (p : Formula Empty) (k : Tested p) : diagram.Tests p :=
  (truth em s p Empty.elim).mp (Accept.mandatory em s k)

theorem sound : diagram.Sound := by
  refine ⟨(substitutionAt _).mp ((truth em s substitution Empty.elim).mp
    (Accept.valid ?_)),satisfies em s _ .ext⟩
  intro U a b e c
  have l := memEq e (.refl c)
  have r := memEq (.refl c) e
  exact ⟨⟨l.mp,l.mpr⟩,⟨r.mp,r.mpr⟩⟩

theorem compact :
    ∃ (U : Universe) (ρ : Sign → Obj U), (∀ x, ∃ i, ρ i ≈ᵛ x) ∧
      (∀ p, Tested p → TrueIn U p) ∧
      ∀ c : Line, Holds Equal Mem c ρ → Often c := by
  have h := sound em s
  refine ⟨diagram.universeOf h,Candidate.read h,Candidate.represents h,
    fun p t => (Candidate.tested h _).mp (satisfies em s p t),?_⟩
  intro c u
  have g := (Candidate.transfer h c id _ (fun _ => .refl _)).mpr u
  have k := ((truth em s c id).mpr g).often em s
  exact k.pass fun _ ρ a => (renamed _ _ _ _ ρ ρ (fun _ => rfl)).mp a

end Approximation

end ReasonProblem.Diagrams.Reflection
