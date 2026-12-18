import ReasonProblem.Diagrams.RenamingDomainAndImage

/-! Each application below is a node in a deduction tree. Its renaming
equalities express the result in the current slots. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.PartialImages
open Check Completion Coding FiniteProof SetLanguage

variable {V W X : Type} {p : Matrix V} {f : V → W} {g : W → X} {k : V → X}
  {x y a b : W} {h : Formula W}

def totalRule (p : Matrix V) (f : V → W) :=
  Formula.all (.imp (functional p none (up f)) (rangeOf p none (up f)))

def partialRule (p : Matrix V) (f : V → W) :=
  Formula.all (.imp (single p none (up f)) (rangeOf p none (up f)))

def filterRule (p : Matrix V) (f : V → W) := Formula.all (cut p none (up f))

theorem totalRename (e : ∀ i, g (f i) = k i) (p : Matrix V) :
    rename (totalRule p f) g = totalRule p k :=
  congrArg Formula.all (congrArg₂ Formula.imp (functionalRename p none (through e))
    (rangeRename p none (through e)))

theorem partialRename (e : ∀ i, g (f i) = k i) (p : Matrix V) :
    rename (partialRule p f) g = partialRule p k :=
  congrArg Formula.all (congrArg₂ Formula.imp (singleRename p none (through e))
    (rangeRename p none (through e)))

theorem filterRename (e : ∀ i, g (f i) = k i) (p : Matrix V) :
    rename (filterRule p f) g = filterRule p k :=
  congrArg Formula.all (cutRename p none (through e))

theorem back (f : V → W) (a : W) : ∀ i, place id a (up f i) = f i := fun _ => rfl

def totalAt (a : W) (d : Deduction h (totalRule p f)) :
    Deduction h (.imp (functional p a f) (rangeOf p a f)) := by
  have k := Deduction.specialize a d
  unfold supply at k
  rw [rename,functionalRename p _ (back f a),rangeRename p _ (back f a)] at k
  exact k

def partialAt (a : W) (d : Deduction h (partialRule p f)) :
    Deduction h (.imp (single p a f) (rangeOf p a f)) := by
  have k := Deduction.specialize a d
  unfold supply at k
  rw [rename,singleRename p _ (back f a),rangeRename p _ (back f a)] at k
  exact k

def filterAt (a : W) (d : Deduction h (filterRule p f)) : Deduction h (cut p a f) := by
  have k := Deduction.specialize a d
  unfold supply at k
  rw [cutRename p _ (back f a)] at k
  exact k

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
