import ReasonProblem.Diagrams.TheSeparationInstanceForARelation

/-! Renaming the parameters commutes with every clause of both schemes. The
domain, the input and the possible output can be arbitrary letters. -/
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

theorem singleRename (p : Matrix V) (a : W) (e : ∀ i, g (f i) = k i) :
    rename (single p a f) g = single p (g a) k := by
  unfold single
  rw [rename,rename,atMostRename _ _ (through e)]
  rfl

theorem functionalRename (p : Matrix V) (a : W) (e : ∀ i, g (f i) = k i) :
    rename (functional p a f) g = functional p (g a) k := by
  rw [totalForm,totalForm p (g a),rename,rename]
  apply congrArg Formula.all
  apply congrArg (Formula.imp _)
  exact congrArg₂ Formula.and (definedRename p _ (through e)) (atMostRename p _ (through e))

theorem domainRename (p : Matrix V) (a b : W) (e : ∀ i, g (f i) = k i) :
    rename (domain p a b f) g = domain p (g a) (g b) k := by
  apply congrArg Formula.all
  apply congrArg (equiv _)
  exact congrArg (Formula.and _) (definedRename p none (through e))

theorem cutRename (p : Matrix V) (a : W) (e : ∀ i, g (f i) = k i) :
    rename (cut p a f) g = cut p (g a) k :=
  congrArg Formula.ex (domainRename p (some a) none (through e))

theorem containsRename (p : Matrix V) (a y : W) (e : ∀ i, g (f i) = k i) :
    rename (contains p a y f) g = contains p (g a) (g y) k :=
  congrArg Formula.ex (congrArg (Formula.and _) (atTwoRename p none (some y) (through e)))

theorem imageRename (p : Matrix V) (a b : W) (e : ∀ i, g (f i) = k i) :
    rename (image p a b f) g = image p (g a) (g b) k :=
  congrArg Formula.all (congrArg (equiv _) (containsRename p (some a) none (through e)))

theorem rangeRename (p : Matrix V) (a : W) (e : ∀ i, g (f i) = k i) :
    rename (rangeOf p a f) g = rangeOf p (g a) k :=
  congrArg Formula.ex (imageRename p (some a) none (through e))

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
