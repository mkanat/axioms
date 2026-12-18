import ReasonProblem.Diagrams.SpecializingTheReplacementPremises

/-! Inside the filtered domain both existence and uniqueness hold. With
totality already available one can simply keep its uniqueness clause. -/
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

theorem push (f : V → W) : ∀ i, some (f i) = up f i := fun _ => rfl

def domainAt (x : W) (d : Deduction h (domain p a b f)) :
    Deduction h (equiv (.member x b) (.and (.member x a) (definedAt p x f))) :=
  have e : supply (equiv (.member none (some b))
      (.and (.member none (some a)) (definedAt p none (up f)))) x =
      equiv (.member x b) (.and (.member x a) (definedAt p x f)) :=
    congrArg (equiv _) (congrArg (Formula.and _) (definedRename p none (back f x)))
  e ▸ Deduction.specialize x d

def singleAt (x : W) (d : Deduction h (single p a f)) :
    Deduction h (.imp (.member x a) (atMostOne p x f)) := by
  have k := Deduction.specialize x d
  unfold supply at k
  rw [rename,atMostRename p _ (back f x)] at k
  exact k

def atLatest {p : Formula (Option W)} (d : Deduction h (.all p)) :
    Deduction (older h) p := by
  have t := Deduction.specialize none d.more
  change Deduction _ (supply (rename p (liftVar some)) none) at t
  rw [expand,straight p (place some none) (by rintro (_|i) <;> rfl)] at t
  exact t

def removeExistence (d : Deduction h (functional p a f)) : Deduction h (single p a f) := by
  rw [totalForm] at d
  exact .general (.assumeThat (.right (.applyTo ((atLatest d).extra _) (.right .given))))

def totalOn (d : Deduction h (domain p a b f)) (u : Deduction h (single p a f)) :
    Deduction h (functional p b f) := by
  rw [totalForm]
  apply Deduction.general
  apply Deduction.assumeThat
  have k := d.more
  have l := u.more
  unfold older at k l
  rw [domainRename p _ _ (push f)] at k
  rw [singleRename p _ (push f)] at l
  have t := (domainAt none k).left
  exact .both (.right (.applyTo (t.extra _) (.right .given)))
    (.applyTo ((singleAt none l).extra _) (.left (.applyTo (t.extra _) (.right .given))))

end SetProof.PartialImages

end ReasonProblem.Diagrams.Reflection
