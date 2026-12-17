import ReasonProblem.Diagrams.CasesWithParameters

/-! Eliminate all excluded-middle citations in a certificate while retaining
the ZFC premises. This transformation can use the Choice formula within the
target deduction. No Choice principle is used in checking the transformation.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {F G : Statement → Prop} {p : Statement}

theorem regroup (h : ∀ q, G q → proofFrom F q) (k : Part G p) : proofFrom F p := by
  induction k with
  | one a => exact h _ a
  | together _ _ l r => exact twoProofs l r

theorem replacePremises (h : ∀ q, G q → proofFrom F q) (k : proofFrom G p) : proofFrom F p :=
  let ⟨_,g,⟨d⟩⟩ := k
  entails (regroup h g) d

theorem sameConclusions (h : AllCases F) (p : Statement) :
    proofFrom (fun a => F a ∨ Closure (@Middle) a) p ↔ proofFrom F p :=
  ⟨replacePremises (fun q g => g.elim (fun a => cited a) (h q)),
    replacePremises (fun _ g => cited (.inl g))⟩

theorem citations (p : Statement) : Confirms p ↔ proofFrom ZFC p :=
  (verifiesZFC p).trans (sameConclusions inZFC p)

theorem readers (p : Statement) :
    (∃ w, check classical (closed p) w = true) ↔ (∃ w, check axioms (closed p) w = true) :=
  (citations p).trans (withoutCases p).symm

theorem remove {w : Sign} (h : check classical (closed p) w = true) :
    ∃ v, check axioms (closed p) v = true :=
  (readers p).mp ⟨w,h⟩

theorem contradicts : Consistent ↔ ¬proofFrom ZFC .bot :=
  safe.trans (not_congr (citations _))

theorem withoutClassical : Consistent ↔ ∀ w, check axioms (closed .bot) w = false := by
  apply Iff.trans (contradicts.trans (not_congr (withoutCases _)).symm)
  refine ⟨?_,fun h ⟨w,t⟩ => Bool.false_ne_true ((h w).symm.trans t)⟩
  intro h w
  cases k : check axioms (closed .bot) w with
  | false => rfl
  | true => exact (h ⟨w,k⟩).elim

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
