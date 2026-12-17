import ReasonProblem.Diagrams.ReadDeduction

/-! Free letters of a deduction can be assigned any available slots. Renaming
commutes with substitution at the most recent slot. We compare individual
occurrences and require no equation between functions. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open Coding
variable {V W X : Type}

theorem straight (p : Formula V) (f : V → V) (e : ∀ i, f i = i) :
    rename p f = p := by
  induction p with
  | bot => rfl
  | equal x y => exact congrArg₂ Formula.equal (e x) (e y)
  | member x y => exact congrArg₂ Formula.member (e x) (e y)
  | and _ _ l r => exact congrArg₂ Formula.and (l _ e) (r _ e)
  | or _ _ l r => exact congrArg₂ Formula.or (l _ e) (r _ e)
  | imp _ _ l r => exact congrArg₂ Formula.imp (l _ e) (r _ e)
  | all _ k => exact congrArg Formula.all (k (liftVar f) (by
      rintro (_|i)
      · rfl
      exact congrArg some (e i)))
  | ex _ k => exact congrArg Formula.ex (k (liftVar f) (by
      rintro (_|i)
      · rfl
      exact congrArg some (e i)))

theorem sequential (p : Formula V) (f : V → W) (g : W → X) (k : V → X)
    (e : ∀ i, g (f i) = k i) : rename (rename p f) g = rename p k := by
  induction p generalizing W X with
  | bot => rfl
  | equal x y => exact congrArg₂ Formula.equal (e x) (e y)
  | member x y => exact congrArg₂ Formula.member (e x) (e y)
  | and _ _ l r => exact congrArg₂ Formula.and (l _ _ _ e) (r _ _ _ e)
  | or _ _ l r => exact congrArg₂ Formula.or (l _ _ _ e) (r _ _ _ e)
  | imp _ _ l r => exact congrArg₂ Formula.imp (l _ _ _ e) (r _ _ _ e)
  | all _ t => exact congrArg Formula.all (t (liftVar f) (liftVar g) (liftVar k) (by
      rintro (_|i)
      · rfl
      exact congrArg some (e i)))
  | ex _ t => exact congrArg Formula.ex (t (liftVar f) (liftVar g) (liftVar k) (by
      rintro (_|i)
      · rfl
      exact congrArg some (e i)))

theorem olderRename (p : Formula V) (f : V → W) :
    rename (older p) (liftVar f) = older (rename p f) :=
  (sequential p some (liftVar f) (fun i => some (f i)) (fun _ => rfl)).trans
    (sequential p f some _ (fun _ => rfl)).symm

theorem afterSupply (p : Formula (Option V)) (x : V) (f : V → W) :
    rename (supply p x) f = supply (rename p (liftVar f)) (f x) :=
  (sequential p (place id x) f (place f (f x)) (by rintro (_|_) <;> rfl)).trans
    (sequential p (liftVar f) (place id (f x)) (place f (f x)) (by rintro (_|_) <;> rfl)).symm

theorem letterCode (p : Formula V) (s : Block W) (f : V → W) (a : V → Sign)
    (h : ∀ i, notationAt s (f i) = a i) :
    text s (rename p f) = Approximation.code p a := by
  induction p generalizing W with
  | bot => rfl
  | equal i j | member i j =>
    exact congrArg (fork _) (congrArg₂ fork (h i) (h j))
  | and _ _ l r | or _ _ l r | imp _ _ l r =>
    exact congrArg (fork _) (congrArg₂ fork (l _ _ _ h) (r _ _ _ h))
  | all _ k | ex _ k =>
    exact congrArg (fork _) (k (.more s) (liftVar f) (Ink.push a) (by
      rintro (_|i)
      · rfl
      exact congrArg Ink.more (h i)))

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
