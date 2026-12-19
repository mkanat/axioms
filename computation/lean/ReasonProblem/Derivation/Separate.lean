import ReasonProblem.Derivation.Universal
import ReasonProblem.Series.BothWays

/-! A total search with checked answers at every position, whose
answers no one program of the original language can return. -/
namespace ReasonProblem.Derivation.Index
open Current Arithmetic Quantity Script Simulate Instructions Thirds Measure
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def oneself : Certificate :=
  let i := previous .num .num
  ⟨fun i => applyAt i i,evaluate (last .num .num) (program.after i) i⟩

def asksZero : Search :=
  ⟨fun i k => agrees (oneself.tryAt i k) (next zero),eq oneself.program (value _ (next zero))⟩

theorem answer {i y : Count} (h : Returns (applyAt i i) y) :
    asksZero.Appears i ↔ y = zero := by
  constructor
  · rintro ⟨k,e⟩
    have t : applyAt i i k = next zero := (agrees_iff _ _).mp e
    rcases h.safe k with g|g
    · exact (no_zero _ (t.symm.trans g)).elim
    exact cancel (g.symm.trans t)
  rintro rfl
  obtain ⟨k,e⟩ := h.ready
  exact ⟨k,(agrees_iff _ _).mpr (e _ (le_self k))⟩

def checkedReplies : asksZero.Replies := by
  refine ⟨oneself.accepts,asksZero.check,oneself.check,asksZero.test,?_,?_⟩
  · intro i
    obtain ⟨y,h⟩ := runs i i
    obtain ⟨k,e⟩ := h.ready
    exact ⟨k,(oneself.gets (y := y) (e k (le_self _))).1⟩
  intro i k e
  obtain ⟨y,h⟩ := runs i i
  have a : oneself.tryAt i k = next y :=
    (h.safe k).resolve_left (oneself.accepts_iff.mp e)
  exact ⟨fun g => (agrees_iff _ _).mpr (a.trans (congrArg next ((answer h).mp g))),
    fun n w => n ⟨k,w⟩⟩

theorem outside : ¬Nonempty asksZero.Decision := by
  rintro ⟨d⟩
  let f := BinaryRule.numeral d.program
  obtain ⟨i,a⟩ := covers f.code
  have h : Returns (applyAt i i) (eval f.code i) :=
    (all_runs f.code i).change (fun k => congrArg (fun v => trial k v i) a)
  have g : ¬asksZero.Appears i := by
    intro e
    have t := (f.ok i).trans ((BinaryRule.number_eq _).mpr (d.yes _ e))
    exact no_zero _ (t.symm.trans ((answer h).mp e))
  have t := f.ok i
  cases e : d.answer i
  · rw [e] at t
    exact g ((answer h).mpr t)
  exact d.no _ g e

theorem no_name : ¬∃ x, Least asksZero.items x :=
  fun h => outside (asksZero.name_iff.mp h)

theorem strict : Nonempty asksZero.Estimates ∧ ¬∃ x, Least asksZero.items x :=
  ⟨⟨checkedReplies.estimates⟩,no_name⟩

end ReasonProblem.Derivation.Index
