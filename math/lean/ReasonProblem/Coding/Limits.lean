import ReasonProblem.Coding.Diagonal
import ReasonProblem.Classical.Choice

/-! The formula belongs to ordinary arithmetic. The failure concerns
every range of predicates whose negative instances admit finite checks.
The arithmetic proof of a choice is really present in PA. -/
namespace ReasonProblem.Describe
open Current Arithmetic Quantity CollectionOrderSyntax Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Selection Thirds Instructions Claim ClassicalProof

def Checkable (P : Count → Prop) :=
  ∃ s : Search, ∀ i, s.Appears i ↔ P i

/-- Only the parameter-free instances with one numeral input. -/
def Comprehension {A : Type} (holdsAt : A → Count → Prop) :=
  ∀ {t : Kind} (p : Unary t), ∃ a, ∀ i, holdsAt a i ↔ meaning p i

namespace Question

theorem affirmative : Checkable (meaning formula.text) :=
  ⟨search,fun i => (found i).trans (meaning_iff i).symm⟩

theorem negative : ¬ Checkable (fun i => ¬meaning formula.text i) :=
  fun ⟨s,h⟩ => no_negative s h

theorem no_comprehension {A : Type} (holdsAt : A → Count → Prop)
    (e : ∀ a, Checkable (fun i => ¬holdsAt a i)) :
    ¬Comprehension holdsAt := by
  intro h
  obtain ⟨a,g⟩ := h formula.text
  obtain ⟨s,k⟩ := e a
  exact no_negative s (fun i => (k i).trans (not_congr (g i)))

theorem no_positive_domain {A : Type} (holdsAt : A → Count → Prop)
    (e : ∀ a, Checkable (holdsAt a)) :
    ¬Comprehension holdsAt := by
  intro h
  obtain ⟨a,g⟩ := h (deny formula.text)
  obtain ⟨s,k⟩ := e a
  exact no_negative s (fun i => (k i).trans (g i))

theorem no_search_domain : ¬Comprehension Search.Appears :=
  no_positive_domain _ fun s => ⟨s,fun _ => Iff.rfl⟩

theorem no_decision : ¬Compiled (meaning formula.text) := by
  rintro ⟨p,⟨c⟩,k⟩
  exact no_negative ⟨fun i _ => !p i,(negate c).extend .num⟩ fun i =>
    ⟨fun ⟨_,h⟩ => (negate_iff _).mp h ∘ (k i).mpr,
     fun h => ⟨zero,(negate_iff _).mpr (h ∘ (k i).mp)⟩⟩

theorem no_filter :
    ¬∃ c : Code .num .num, ∀ a, Separates a (meaning formula.text) (eval c a) :=
  fun h => no_decision ((uniform_separation _).mp h)

def request := Claim.all (.witness (result formula.text))

def classically : PA request := decidesClassically formula.text

def translated : Source (change .empty request) := classically.negative

theorem no_solution : ¬Solves (holds (result formula.text)) := by
  rintro ⟨p,k⟩
  apply no_decision
  refine ⟨fun i => agrees (eval p i) (next zero),⟨eq (written p) (value _ (next zero))⟩,?_⟩
  intro i
  apply (agrees_iff _ _).trans
  rcases ClassicalProof.returning (p := formula.text) i (eval p i) (k i) with e|e
  · exact ⟨fun _ => e.1,fun _ => e.2⟩
  exact ⟨fun h => (no_zero _ (h.symm.trans e.2)).elim,fun h => (e.1 h).elim⟩

theorem no_direct : ¬Nonempty (Source request) :=
  fun ⟨d⟩ => no_solution ⟨solution d.toBook,Written.solves d.toBook⟩

theorem no_universal_decision :
    ¬Nonempty (Source (.all (ClassicalProof.split formula.text))) :=
  fun ⟨d⟩ => no_decision ⟨_,⟨checkProof d.toBook⟩,check_ok d.toBook⟩

theorem outside : ¬Nonempty (Request request) :=
  fun ⟨g⟩ => no_direct ((unchanged g).mp ⟨classically⟩)

theorem no_preservation :
    ¬(∀ {t : Kind} (p : Written.Binary t), Nonempty (PA (.all (.witness p))) →
        Solves (holds p)) :=
  fun h => no_solution (h _ ⟨classically⟩)

end Question
end ReasonProblem.Describe
