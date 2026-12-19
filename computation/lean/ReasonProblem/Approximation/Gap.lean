import ReasonProblem.Approximation.List
import ReasonProblem.Approximation.Omit

/-! The universal search just constructed cannot be replaced by
one numerical program with the same outputs. -/
namespace ReasonProblem.Measure.Index
open Current CollectionRatioSyntax Selection Arity Script Instructions MeasureNotation
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def unpackProgram : Sends .num unpack :=
  let read := firstProgram.withOther secondProgram
  (read.after firstProgram).withOther (read.after secondProgram)

variable (p : Code Two .num)

def Universal := ∀ j i : Count, list.Reports (key j i) (eval p (j,i))

def reads (j i : Count) := unpack (eval p (j,i))

theorem recovers (h : Universal p) {j : Count} {x : Name} (e : Identifies j x) (i : Count) :
    reads p j i = x.reply i :=
  (congrArg unpack ((e i _).mp (h j i))).trans (recovered _)

def sequence (h : Universal p) : Sequence :=
  ⟨reads p,unpackProgram.after (written p),fun j => by
    obtain ⟨x,u⟩ := total j
    apply (valid_iff _).mpr
    intro a b
    rw [recovers p h u,recovers p h u]
    exact (valid_iff _).mp x.valid _ _⟩

theorem no_direct (h : Universal p) : False := by
  apply Thirds.Escape.no_list (sequence p h)
  intro x _
  obtain ⟨j,u⟩ := every_name x
  refine ⟨j,?_,?_⟩
  · intro i k
    change (x.reply i).low ≤ᵣ (reads p j k).high
    rw [recovers p h u]
    exact x.overlap _ _
  intro i k
  change (reads p j i).low ≤ᵣ (x.reply k).high
  rw [recovers p h u]
  exact x.overlap _ _

end ReasonProblem.Measure.Index
