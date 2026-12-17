import ReasonProblem.Diagrams.AProposedFurtherSearch

/-! First protect the later questions. If the next candidate
search would discover a new proof for the first question, retain the
discovery and protect the later ones once more. The recursion is on a
fixed finite writing. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

universe u

variable {H : Sign → Sign} (g : ∀ b, Grows b (H b))
include g

theorem quiet (s b : Sign) : Grows b (answer H s b) ∧ Quiet H s (answer H s b) := by
  induction s generalizing b with
  | tip => exact ⟨.refl _,fun _ h => (initially _ h).elim⟩
  | fork q s _ k =>
    let d := answer H s b
    obtain ⟨l,v⟩ := k b
    rw [answer]
    cases p : hit q (answer H s b) with
    | true => exact ⟨l,v.add fun _ => (hitAt _ _).mp p⟩
    | false =>
      cases t : hit q (H (answer H s b)) with
      | true =>
        obtain ⟨e,u⟩ := k (H d)
        exact ⟨(l.trans (g d)).trans e,u.add fun _ => Plan.keep e _ ((hitAt _ _).mp t)⟩
      | false =>
        exact ⟨l,v.add fun a => (Bool.false_ne_true (t.symm.trans ((hitAt _ _).mpr a))).elim⟩

omit g in
theorem holds {X : Type u} {a : Plan X} {b d s : Sign} (h : Quiet H s b)
    (t : Grows a.questions s) (l : Grows b d) (r : Grows d (H b)) : a.run b = a.run d := by
  induction a with
  | leaf => rfl
  | ask p next ih =>
    have e : Found p b = Found p d := by
      cases u : Found p b with
      | true => exact (l.keeps u).symm
      | false =>
        cases v : Found p d with
        | false => rfl
        | true =>
          have w := h _ (t _ (.here _ _)) (Plan.keep r _ (found.mp v))
          exact u.symm.trans (found.mpr w)
    rw [Plan.run,Plan.run,e]
    apply ih
    intro i k
    apply t
    apply Listed.more
    apply Patterns.joined.mpr
    cases v : Found p d
    · rw [v] at k
      exact .inr k
    rw [v] at k
    exact .inl k

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
