import ReasonProblem.Diagrams.OpenCases

/-! Abstract the particular fresh sign back to a free slot. The existing
condition and each closed citation keep all their references. The fresh
instance becomes the original body. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding FiniteProof

open Approximation Space
variable {V W : Type} {f g : V → W}

theorem renameUsed (p : Formula V) (a : V → Sign)
    (e : ∀ i, Inside (a i) (code p a) → f i = g i) : rename p f = rename p g := by
  induction p generalizing W with
  | bot => rfl
  | equal i j =>
    exact congrArg₂ Formula.equal (e i (.right _ (.left _ (.here _))))
      (e j (.right _ (.right _ (.here _))))
  | member i j =>
    exact congrArg₂ Formula.member (e i (.right _ (.left _ (.here _))))
      (e j (.right _ (.right _ (.here _))))
  | and _ _ l r =>
    exact congrArg₂ Formula.and (l a fun i h => e i (.right _ (.left _ h)))
      (r a fun i h => e i (.right _ (.right _ h)))
  | or _ _ l r =>
    exact congrArg₂ Formula.or (l a fun i h => e i (.right _ (.left _ h)))
      (r a fun i h => e i (.right _ (.right _ h)))
  | imp _ _ l r =>
    exact congrArg₂ Formula.imp (l a fun i h => e i (.right _ (.left _ h)))
      (r a fun i h => e i (.right _ (.right _ h)))
  | all _ k | ex _ k =>
    first | apply congrArg Formula.all | apply congrArg Formula.ex
    apply k (Ink.push a)
    rintro (_|i) t
    · rfl
    exact congrArg some (e i (.right _ ((Inside.right _ (.here _)).trans t)))

def unbind (c : Line) (p : Body) (i : Sign) :=
  match Patterns.isEqual i (fresh c p) with
  | .isTrue _ => none
  | .isFalse _ => some i

theorem onFresh (c : Line) (p : Body) : unbind c p (fresh c p) = none := by
  unfold unbind
  cases Patterns.isEqual (fresh c p) (fresh c p) with
  | isTrue => rfl
  | isFalse h => exact (h rfl).elim

theorem onOld {c : Line} {p : Body} {i : Sign} (k : i ≠ fresh c p) :
    unbind c p i = some i := by
  unfold unbind
  cases Patterns.isEqual i (fresh c p) with
  | isTrue h => exact (k h).elim
  | isFalse => rfl

theorem preserved (c : Line) (p : Body) :
    rename c (unbind c p) = older c :=
  renameUsed c id (fun _ h => onOld fun e => (Space.finite _).1 _ (e ▸ h))

theorem original (c : Line) (p : Body) :
    rename (plug p (fresh c p)) (unbind c p) = p := by
  apply (sequential p (place id (fresh c p)) (unbind c p)
    (place (unbind c p) none) (by rintro (_|i); exact onFresh c p; rfl)).trans
  apply Eq.trans _ (straight p id (fun _ => rfl))
  apply renameUsed p (Ink.push id)
  rintro (_|i) k
  · rfl
  apply onOld
  intro e
  have v : Inside i (code p (Ink.push id)) := (Inside.right _ (.here _)).trans k
  exact (Space.finite _).2 _ (e ▸ v)

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
