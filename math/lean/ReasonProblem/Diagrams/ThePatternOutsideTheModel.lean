import ReasonProblem.Diagrams.NoMachineForTheMembershipClaims

/-! A pattern supplying the model's atomic membership claims
is not among its own sets of signs. A finite comparison at each address
does not give a tape machine recognizing the true addresses. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace External
open Henkin SetProof Target Target.Evidence Machine

variable {s : Sign} {F : Axis s} {a : Row} {A : OnSigns}

theorem sound (m : A.Model) : A.view.Sound := ⟨m.1.subst,m.2 _ (.tested .ext)⟩

theorem baseTheory (m : A.Model) : Fragment (A.view.universeOf (sound m)) :=
  SetProof.fragment fun p k => (Candidate.tested (sound m) p).mp (m.2 p (.tested k))

theorem noRecognizer (m : (decoded F a).Model) (M : Tape.Device) :
    ¬∀ i j, Consult F a (Approximation.code (.member i j) id) ↔ M.accepts i j :=
  Tape.noZFC m.1 m.2 id (fun _ => ⟨_,m.1.refl _⟩) M

theorem outside (m : (decoded F a).Model) :
    let _ := baseTheory m
    ∀ (K : Carrier ((decoded F a).view.universeOf (sound m))) (g : Obj _),
    ¬∀ u, K.literal u ∈ᵛ g ↔ Consult F a u := by
  intro _ K g
  let e := sound m
  have k : SelfNames.Covers (fun i : Sign => Candidate.read e i) :=
    fun x => Candidate.represents e x
  intro h
  let r := fun x y => K.bracket (K.literal (Ink.more tip)) (K.bracket x y) ∈ᵛ g
  have t : Relation r := fun i j => (K.bracketTerm (.param _) (K.bracketTerm i j)).mem (.param _)
  exact SelfNames.noReader K _ k r t (fun i j =>
    (h (Approximation.code (.member i j) id)).trans (Candidate.memberAt e i j))

end External

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
