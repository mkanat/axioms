import Knowing.Five
import Knowing.ThresholdClass

/-!
# Logarithmic comparability on the ordinary binary language of 3-CNFs

The entry points use the formula encoding from Cook–Levin. They make no
reference to observations or to the encoding of books. A more general
statement works for any many-one NP-complete binary decision problem.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast
open scoped Classical

theorem ListsAnswers.pull {D A : Word → Bool} (h : ListsAnswers D)
    (red : PolyTimeManyOneReducible raw raw (language A) (language D)) : ListsAnswers A := by
  obtain ⟨g,time,eq⟩ := red
  have same : D ∘ g = A := funext fun w => Bool.eq_iff_iff.mpr (eq w).symm
  have m := rowsInput.map (f:=fun _ => g) (rowsInput.entry.raw.map time).word
  obtain ⟨L,cost,ok⟩ := h.get m
  exact ⟨L,cost,fun q => by simpa only [List.map_map,same] using ok q⟩

variable {D : Word → Bool}

theorem comparable_complete (h : IsNPComplete raw (language D)) :
    LogComparable D ↔ P = NP :=
  ⟨fun mc => equal_of_comparable_hard mc (h.2 _ Book.complete.1),
   fun e => (log_comparable_iff.mpr e).pull (Book.complete.2 _ h.1)⟩

theorem threshold_complete (h : IsNPComplete raw (language D)) :
    LT1 D ↔ P = NP :=
  ⟨fun l => equal_of_lt1_hard l (h.2 _ Book.complete.1),
   fun e => lt1_of_p (e.symm ▸ (np_iff D).mpr h.1)⟩

theorem five_complete (h : IsNPComplete raw (language D)) :
    (P = NP ↔ ∃ A, PSelective A ∧ TruthTable D A) ∧
    (P = NP ↔ ∃ A, BoundedApprox A ∧ TruthTable D A) ∧
    (P = NP ↔ FPparallel = FPlog) ∧
    (P = NP ↔ LogComparable D) := by
  have easy (e : P = NP) : ∃ A, PSelective A ∧ TruthTable D A :=
    ⟨_,empty_selective,truthTable_of_inP (e.symm ▸ (np_iff D).mpr h.1) _⟩
  have step : (∃ A, PSelective A ∧ TruthTable D A) →
      (∃ A, BoundedApprox A ∧ TruthTable D A) := by
    rintro ⟨A,sel,red⟩
    exact ⟨A,sel.approx,red⟩
  have last : (∃ A, BoundedApprox A ∧ TruthTable D A) → P = NP := by
    rintro ⟨A,approx,red⟩
    exact equal_of_answers ((red.transport approx.lists).pull (h.2 _ Book.complete.1))
  exact ⟨⟨easy,last ∘ step⟩,⟨step ∘ easy,last⟩,
    parallel_eq_log_iff.symm,(comparable_complete h).symm⟩

namespace FormulaSAT

def sat : List Bool → Bool := Tape.formula.counter

theorem spec (w : List Bool) :
    sat w = true ↔ ∃ f : ThreeSATInstance, encodeThreeSAT f = w ∧ f.IsSatisfiable := by
  constructor
  · intro h
    obtain ⟨ok,v⟩ := Bool.and_eq_true_iff.mp h
    exact ⟨_,of_decide_eq_true v,of_decide_eq_true ok⟩
  rintro ⟨f,rfl,ok⟩
  exact (Tape.formula.on_image f).1.mpr ok

theorem comparable_iff : LogComparable sat ↔ P = NP :=
  comparable_complete Tape.formula.complete

theorem threshold_iff : LT1 sat ↔ P = NP :=
  threshold_complete Tape.formula.complete

theorem five :
    (P = NP ↔ ∃ A, PSelective A ∧ TruthTable sat A) ∧
    (P = NP ↔ ∃ A, BoundedApprox A ∧ TruthTable sat A) ∧
    (P = NP ↔ FPparallel = FPlog) ∧
    (P = NP ↔ LogComparable sat) :=
  five_complete Tape.formula.complete

end FormulaSAT
end Knowing
