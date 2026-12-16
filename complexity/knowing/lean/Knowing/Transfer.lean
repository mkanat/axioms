import Knowing.Selectors
import Knowing.Tape
import PaperLib.Computability.Complexity.CookLevin.Reduction

/-!
# The exact targets

The two sides use different libraries' definitions. The left hand sides
are the actual Formal Conjectures classes. The right hand sides refer to
possible answers in the space paper. Both decisions reject malformed tapes.
-/

open Computability ComplexityTheory PaperLib.Computability.Complexity
namespace Knowing
open Blocks

def negative : Set ThreeSATInstance :=
  {f | possible f.clauses (fun _ => none) (some false)}

theorem negative_eq : negative = threeSATLanguage := by
  ext f
  change possible f.clauses _ _ ↔ f.IsSatisfiable
  simp [negative_iff, sat, extendsPins]

theorem force_spec (f : ThreeSATInstance) :
    forced f.clauses (fun _ => none) ↔ ¬f.IsSatisfiable := by
  simp [forced_iff, sat, extendsPins]

theorem class_iff : P = NP ↔ PEqNP :=
  Blocks.binary_classes.trans pEqNP_iff_setOf_inP_eq_setOf_inNP.symm

theorem typed_iff : P = NP ↔ InP encodeThreeSAT negative := by
  rw [class_iff, negative_eq, pEqNP_iff_inP_threeSATLanguage]

namespace Codec
variable (c : Codec)

/-- Truth-table semantics. The complexity theorems below make no efficiency
claim about executing this particular occurrence of `decide`. -/
def counter (s : Word) : Bool := decide (c.read s).IsSatisfiable && c.valid s

def necessary (s : Word) : Bool := !decide (c.read s).IsSatisfiable && c.valid s

theorem counter_spec (s : Word) :
    c.counter s = true ↔ ∃ f : ThreeSATInstance,
      c.parse s = some f ∧ possible f.clauses (fun _ => none) (some false) := by
  have h (f : ThreeSATInstance) :
      possible f.clauses (fun _ => none) (some false) ↔ f.IsSatisfiable :=
    Set.ext_iff.mp negative_eq f
  simp only [counter, Bool.and_eq_true, decide_eq_true_eq, h, parse]
  cases c.valid s <;> simp

theorem necessary_spec (s : Word) :
    c.necessary s = true ↔ ∃ f : ThreeSATInstance,
      c.parse s = some f ∧ forced f.clauses (fun _ => none) := by
  simp only [necessary, Bool.and_eq_true, Bool.not_eq_true', decide_eq_false_iff_not,
    force_spec, parse]
  cases c.valid s <;> simp

theorem on_image (f : ThreeSATInstance) :
    (c.counter (c.print f) = true ↔ f.IsSatisfiable) ∧
    (c.necessary (c.print f) = true ↔ ¬f.IsSatisfiable) := by
  simp [counter, necessary, print_valid, roundtrip]

theorem reduces :
    PolyTimeManyOneReducible encodeThreeSAT raw threeSATLanguage (language c.counter) :=
  ⟨c.print, c.printP, fun f => (c.on_image f).1.symm⟩

theorem counter_inNP : InNP raw (language c.counter) := by
  have a : InNP raw {s | (c.read s).IsSatisfiable} :=
    InNP.of_manyOneReducible ⟨c.read, c.readP, fun _ => Iff.rfl⟩ threeSATLanguage_inNP
  have e : language c.counter =
      {s | (c.read s).IsSatisfiable} ∩ {s | c.valid s = true} := by
    ext s
    simp [language, counter]
  rw [e]
  exact a.inter_inP c.valid_inP

theorem complete : IsNPComplete raw (language c.counter) :=
  IsNPComplete.of_threeSAT_reducible c.counter_inNP c.reduces

theorem verifier : c.counter ∈ NP := (np_iff _).mpr c.counter_inNP

theorem search_iff : P = NP ↔ c.counter ∈ P := by
  rw [class_iff, p_iff]
  exact pEqNP_iff_inP_of_inNP_of_threeSAT_reducible c.counter_inNP c.reduces

private theorem valid_complement :
    language c.necessary = (language c.counter)ᶜ ∩ {s | c.valid s = true} := by
  ext s
  cases h : c.valid s <;> simp [language, counter, necessary, h]

theorem forced_iff_p : P = NP ↔ c.necessary ∈ P := by
  rw [c.search_iff, p_iff, p_iff]
  constructor
  · intro h
    rw [c.valid_complement]
    exact h.compl.inter c.valid_inP
  · intro h
    have e : language c.counter = (language c.necessary)ᶜ ∩ {s | c.valid s = true} := by
      ext s
      change c.counter s = true ↔ (¬ c.necessary s = true) ∧ c.valid s = true
      unfold counter necessary
      cases decide (c.read s).IsSatisfiable <;> cases c.valid s <;> decide
    rw [e]
    exact h.compl.inter c.valid_inP

private theorem compl_language (d : DecisionProblem) : language dᶜ = (language d)ᶜ := by
  ext s
  change (d s)ᶜ = true ↔ ¬ d s = true
  cases d s <;> decide

private theorem reduces_compl {d : DecisionProblem} (h : d ∈ NP) :
    PolyTimeManyOneReducible raw raw (language dᶜ) (language c.necessary) := by
  obtain ⟨f, time, spec⟩ := polyTimeManyOneReducible_of_inNP_threeSAT ((np_iff _).mp h)
  rw [compl_language]
  refine ⟨c.print ∘ f, time.comp c.printP, fun s => ?_⟩
  change ¬ s ∈ language d ↔ c.necessary (c.print (f s)) = true
  rw [spec, (c.on_image (f s)).2]
  rfl

/-- Short proof existence alone gives exactly the second class equality. -/
theorem short_iff : NP = coNP ↔ c.necessary ∈ NP := by
  constructor
  · intro e
    have h : c.counter ∈ coNP := e ▸ c.verifier
    have k := (np_iff (c.counter)ᶜ).mp h
    rw [compl_language] at k
    rw [np_iff, valid_complement]
    exact k.inter_inP c.valid_inP
  · intro h
    have close (d : DecisionProblem) (hd : d ∈ NP) : dᶜ ∈ NP :=
      (np_iff _).mpr (InNP.of_manyOneReducible (c.reduces_compl hd) ((np_iff _).mp h))
    ext d
    exact ⟨close d, fun hd => by simpa using close dᶜ hd⟩

end Codec
end Knowing
