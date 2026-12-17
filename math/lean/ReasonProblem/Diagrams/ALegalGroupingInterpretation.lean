import ReasonProblem.Diagrams.SpecifyingTheGroupingRule

/-! A statement using just a candidate structure, a formula, the finite
stock and legal expressions. No particular naming or equality convention
is required. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Generation
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

open Space Raw.Build Henkin SetProof

variable {B : Candidate} {V : Type}

def Groups (B : Candidate) (s : Sign) (f : Sign → B.D)
    (φ : Formula (Option (Option (Option V)))) (σ : V → B.D) :=
  ∀ x y, Built s x → Built s y → ¬Space.Same s x y → ∀ z,
    Holds B.eq B.mem φ (place (place (place σ (f x)) (f y)) z) ↔ B.eq z (f (bracket x y))

theorem groupAt (h : B.Sound) {s : Sign} {f : Sign → B.D}
    {φ : Formula (Option (Option (Option V)))} {σ : V → B.D} (a : Groups B s f φ σ)
    {x y : Sign} (i : Built s x) (j : Built s y) (d : ¬Space.Same s x y)
    (z : Obj (B.universeOf h)) :
    atThree φ (fun v => Candidate.read h (σ v)) (Candidate.read h (f x)) (Candidate.read h (f y)) z ↔
      z ≈ᵛ Candidate.read h (f (bracket x y)) := by
  obtain ⟨v,e⟩ := Candidate.represents h z
  apply Iff.trans (Candidate.transfer h φ (place (place (place σ (f x)) (f y)) v) _ ?_).symm
  · exact (a _ _ i j d _).trans ((Candidate.equalAt h _ _).trans (eqEq e (.refl _)))
  rintro (_|(_|(_|k)))
  · exact e
  · exact .refl _
  · exact .refl _
  exact .refl _

theorem candidateOmission (h : B.Sound) (t : ∀ p, Tested p → B.Tests p)
    {s : Sign} {f : Sign → B.D} {φ : Formula (Option (Option (Option V)))} {σ : V → B.D}
    (a : Groups B s f φ σ) (O b : B.D) :
    ∃ v, ¬B.mem v b ∧ ¬B.eq v O ∧ ∀ u, Built s u → ¬B.eq v (f u) := by
  let _ : Fragment (B.universeOf h) :=
    fragment (fun p k => (Candidate.tested h _).mp (t p k))
  obtain ⟨x,i,j,k⟩ := legalOmission s (fun u => Candidate.read h (f u)) (Candidate.read h O)
    (threeFormula φ (fun v => Candidate.read h (σ v))) (fun _ _ => groupAt h a) (Candidate.read h b)
  obtain ⟨v,e⟩ := Candidate.represents h x
  exact ⟨v,fun w => i (((Candidate.memberAt h _ _).mp w).left e),
    fun w => j (e.symm.trans ((Candidate.equalAt h _ _).mp w)),
    fun u q w => k u q (e.symm.trans ((Candidate.equalAt h _ _).mp w))⟩

end Target.Generation

end ReasonProblem.Diagrams.Reflection
