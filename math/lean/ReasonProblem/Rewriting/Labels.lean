import ReasonProblem.Rewriting.Names

/-! An explicit vocabulary for a triple of distinct individuals.
A first label, a second label, and a third label are the entire input
to the assignment. Only these labels are compared. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

abbrev Label := Option Bool

def place (a b c : I) : Label → I
  | .some false => a
  | .some true => b
  | .none => c

theorem labels (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) :
    Distinct (place a b c) := by
  rintro (_|(_|_)) (_|(_|_)) e
  · rfl
  · exact (ac e.symm).elim
  · exact (bc e.symm).elim
  · exact (ac e).elim
  · rfl
  · exact (ab e).elim
  · exact (bc e).elim
  · exact (ab e.symm).elim
  rfl

def ask (x y z : Term Label) := allowed x y z
def read (x : Term Label) := accepts (some false) (some true) x

theorem question (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (x y z : Term Label) :
    ask x y z = true ↔
      Permitted (put (place a b c) x) (put (place a b c) y) (put (place a b c) z) :=
  accepted (labels ab ac bc) x y z

theorem answer (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (x : Term Label) (n : Count) :
    read x = some n ↔ Legal (put (place a b c) x) ∧
      Regroup (put (place a b c) x) (useAt a b n) :=
  reads (labels ab ac bc) (fun h => Bool.false_ne_true (Option.some.inj h)) x n

def A := point (some false)
def B := point (some true)
def C : Term Label := point Option.none

theorem participation :
    ask A B (joint A B) = false ∧ ask A B (joint A C) = true ∧
    legal (joint (joint A B) (joint B A)) = false := ⟨rfl,rfl,rfl⟩

theorem examples :
    read (joint (joint B A) A) = some (next (next zero)) ∧
    read (joint B B) = Option.none ∧ read (joint B (joint A B)) = Option.none :=
  ⟨rfl,rfl,rfl⟩

end ReasonProblem.Rewriting
