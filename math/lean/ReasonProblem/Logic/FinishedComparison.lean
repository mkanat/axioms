import ReasonProblem.Logic.Finished
import ReasonProblem.Rewriting.Fractions

/-! Only the comparison to the language the space paper already uses.
The implication from consequence to induction is in Structural and Finished. -/
namespace ReasonProblem.Structural.Descriptions
open ReasonSpace Term Paper
variable {I : Type} {t : Term I}

/-- Two actual individuals suffice for a nested example. The only external
test needed here is that regrouping preserves the occurrence of a label. -/
theorem nested {a b : I} (ab : a ≠ b) :
    Made (joint (point a) (joint (point a) (point b))) :=
  make_pair (make_label a)
    (make_pair (make_label a) (make_label b)
      (fun e => ab ((Rewriting.path e b).mpr rfl)))
    (fun e => ab ((Rewriting.path e b).mpr (.inr rfl)))

/- Comparisons *back* from Lean's inductively defined language. These are
deliberately separate because these proofs use the old elimination rules. -/
theorem all_terms (s : Term I) : Written s := by
  induction s with
  | point i => exact write_label i
  | joint _ _ a b => exact write_pair a b

theorem of_legal (h : Legal t) : Made t := by
  induction h with
  | single i => exact make_label i
  | group _ _ diff a b => exact make_pair a b diff

theorem paper_iff (s : Term I) : Made s ↔ Legal s :=
  ⟨is_legal s, of_legal⟩

end ReasonProblem.Structural.Descriptions
