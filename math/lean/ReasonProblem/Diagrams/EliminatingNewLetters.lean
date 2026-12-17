import ReasonProblem.Diagrams.FiniteRefutations

/-! Eliminate witness and counterexample letters from refutations. The
universal case uses a closed instance of excluded middle specialized to exactly
the open body. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Approximation
variable {c p : Line} {b : Body} {F : Statement → Prop} {a : Statement}

theorem fromWitness (h : Refutes F (.and c (plug b (fresh c b))))
    (d : Deduction c (.ex b)) : Refutes F c := by
  obtain ⟨a,l,⟨u⟩⟩ := h
  obtain ⟨k⟩ := replay u (unbind c b)
  change Deduction (.and (rename (liftClosed a) (unbind c b))
    (.and (rename c (unbind c b)) (rename (plug b (fresh c b)) (unbind c b)))) .bot at k
  rw [preserved,original,staysClosed] at k
  have g : liftClosed a = older (liftClosed (V := Sign) a) := (staysClosed a some).symm
  rw [g] at k
  refine ⟨a,l,⟨?_⟩⟩
  apply Deduction.useOne (.pass (.right .given) d)
  exact .pass (.both (.left (.left .given)) (.both (.right (.left .given)) (.right .given))) k

theorem fromCounter (B : Basis F) (h : Refutes F (.and c (no (plug b (fresh c b)))))
    (d : Deduction c (no (.all b))) : Refutes F c := by
  obtain ⟨a,l,⟨u⟩⟩ := h
  obtain ⟨k⟩ := replay u (unbind c b)
  change Deduction (.and (rename (liftClosed a) (unbind c b))
    (.and (rename c (unbind c b)) (SetLanguage.deny (rename (plug b (fresh c b)) (unbind c b)))))
    .bot at k
  rw [preserved,original,staysClosed] at k
  obtain ⟨m,j,⟨s⟩⟩ := openCase b none
  have g (p : Statement) : liftClosed p = older (liftClosed (V := Sign) p) :=
    (staysClosed p some).symm
  rw [g] at k s
  refine ⟨_,.together l (.one (B.cases j)),⟨?_⟩⟩
  apply Deduction.applyTo (.pass (.right .given) d)
  apply Deduction.general
  apply removeDouble (.pass (.right (.left .given)) s)
  exact .pass (.both (.left (.left (.left .given)))
    (.both (.right (.left .given)) (.right .given))) k

theorem forYes (h : Refutes F (yes c p)) : Refutes F (.and c p) := by
  cases p with
  | ex => exact fromWitness h (.right .given)
  | _ => exact h

theorem forNo (B : Basis F) (h : Refutes F (denied c p)) : Refutes F (.and c (no p)) := by
  cases p with
  | all => exact fromCounter B h (.right .given)
  | _ => exact h

theorem bothFail (g : Refutes F (.and c p)) (h : Refutes F (.and c (no p))) :
    Refutes F c := by
  obtain ⟨a,l,⟨d⟩⟩ := g
  obtain ⟨b,r,⟨e⟩⟩ := h
  refine ⟨_,.together l r,⟨?_⟩⟩
  apply Deduction.pass _ e
  apply Deduction.both (.right (.left .given))
  apply Deduction.both (.right .given)
  apply Deduction.assumeThat
  exact .pass (.both (.left (.left (.left .given)))
    (.both (.right (.left .given)) (.right .given))) d

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
