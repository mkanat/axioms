import ReasonProblem.Questions.Check

/-! One existential question quantifier describes the truth of
closed arithmetic sentences. Its comprehension instance fails in
the actual domain of writings. The classical case does not rely on
extracting a witness from a double negation. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Satisfaction
open Quantity CollectionOrderSyntax Numbering Arity

open Describe

def request : Defines (fun m r d =>
    Correct m (d none) (next (here r)) ∧ row m (d none) (here r) zero :
    Questions.Meaning (Option Empty) (Option Empty)) :=
  (requirements none Names.last.more).both
    (Defines.test none (Names.last.couple Names.base))

def truth : Form (Option Empty) Empty := .someQ request.text

def asked (m : Mode) (c : Count) :=
  m.holds truth (bind absent c) (Empty.elim : Empty → Writing)

theorem requests (m : Mode) (c : Count) :
    asked m c ↔ m.wrap (∃ w, Correct m (m.asks w) (next c) ∧ row m (m.asks w) c zero) :=
  m.congr (exists_congr fun w => request.correct m (bind absent c) (bind Empty.elim (w : Writing)))

theorem supply (m : Mode) (c : Count) :
    asked m c ↔ row m (m.asks (table (next c))) c zero := by
  apply (requests m c).trans
  refine ⟨?_,fun h => m.includeProof ⟨_,built m _,h⟩⟩
  intro u
  apply m.stableAsk
  exact m.map (fun ⟨_,h,v⟩ => (forced h (built m _) c (before _) zero).mp v) u

theorem sentence (m : Mode) {s : Kind} (q : Claim Closed Empty s) :
    asked m (claim empty q) ↔ m.interprets q absent :=
  (supply m _).trans (agrees_on (built m _) q (before _) (fun i => Empty.elim i))

theorem omitted (m : Mode) (w : Writing) :
    ¬m.represents absent (Empty.elim : Empty → Writing) truth w := by
  intro h
  have matchAt {s : Kind} (q : Claim Closed Empty s) :
      m.interprets q absent ↔ m.asks w (claim empty q) :=
    (sentence m q).symm.trans (h _).symm
  cases m
  · exact Truth.no_truth (read w).2 (fun q => (matchAt q).mp)
      (fun q g e => g ((matchAt q).mpr e))
  exact Truth.no_negative_truth (read w).2 matchAt

theorem fails (m : Mode) : ¬m.holds truth.comprehension absent (Empty.elim : Empty → Writing) := by
  intro h
  have u := (m.means_comprehension absent (Empty.elim : Empty → Writing) truth).mp h
  exact m.refuted (m.map (fun ⟨w,b⟩ => omitted m w b) u)

theorem no_proof (m : Mode) : ¬Nonempty (Proof m .yes truth.comprehension) :=
  fun ⟨p⟩ => fails m (p.proven absent (Empty.elim : Empty → Writing))

theorem arithmetic (m : Mode) {V W : Type} (a : Form (Option V) W) (h : a.numerical) :
    Nonempty (Proof m .yes a.comprehension) := ⟨.comprehend a h⟩

theorem boundary (m : Mode) :
    (∀ a : Form (Option Empty) Empty, a.numerical → Nonempty (Proof m .yes a.comprehension)) ∧
    ∃ a : Form (Option Empty) (Option Empty), a.numerical ∧
      ¬Nonempty (Proof m .yes (Form.someQ a).comprehension) :=
  ⟨arithmetic m,_,request.numerical,no_proof m⟩

end Satisfaction
end ReasonProblem.Questions
