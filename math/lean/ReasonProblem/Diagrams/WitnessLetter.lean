import ReasonProblem.Diagrams.MembershipLetters

/-! A fresh label is available for an individual witnessing an existential or
refuting a universal. Changing its value leaves the earlier condition
unchanged. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Approximation
open Henkin SetProof Target Coding Sign

open Space
variable {D V : Type} {E M : D → D → Prop}
  {f : V → Sign} {ρ σ : V → D}

theorem onUsed (p : Formula V) (e : ∀ i, Inside (f i) (code p f) → ρ i = σ i) :
    Holds E M p ρ ↔ Holds E M p σ := by
  induction p with
  | bot => exact Iff.rfl
  | equal i j =>
    change E (ρ i) (ρ j) ↔ E (σ i) (σ j)
    rw [e i (.right _ (.left _ (.here _))),e j (.right _ (.right _ (.here _)))]
  | member i j =>
    change M (ρ i) (ρ j) ↔ M (σ i) (σ j)
    rw [e i (.right _ (.left _ (.here _))),e j (.right _ (.right _ (.here _)))]
  | and _ _ l r =>
    exact and_congr (l fun i k => e i (.right _ (.left _ k)))
      (r fun i k => e i (.right _ (.right _ k)))
  | or _ _ l r =>
    exact or_congr (l fun i k => e i (.right _ (.left _ k)))
      (r fun i k => e i (.right _ (.right _ k)))
  | imp _ _ l r =>
    exact imp_congr (l fun i k => e i (.right _ (.left _ k)))
      (r fun i k => e i (.right _ (.right _ k)))
  | all _ ih =>
    apply forall_congr'
    intro z
    apply ih (f := Ink.push f)
    rintro (_|i) t
    · exact rfl
    exact e i (.right _ ((Inside.right _ (.here _)).trans t))
  | ex _ ih =>
    apply exists_congr
    intro z
    apply ih (f := Ink.push f)
    rintro (_|i) t
    · exact rfl
    exact e i (.right _ ((Inside.right _ (.here _)).trans t))

def change (s : Sign → D) (j : Sign) (x : D) (i : Sign) :=
  match equalSigns i j with
  | .isTrue _ => x
  | .isFalse _ => s i

theorem changed (s : Sign → D) (i : Sign) (x : D) : change s i x i = x := by
  unfold change
  cases equalSigns i i with
  | isTrue => rfl
  | isFalse h => exact (h rfl).elim

theorem unchanged (s : Sign → D) {i j : Sign} (x : D) (h : i ≠ j) :
    change s j x i = s i := by
  unfold change
  cases equalSigns i j with
  | isTrue e => exact (h e).elim
  | isFalse => rfl

def fresh (c : Line) (p : Body) := fork (code c id) (code p (Ink.push id))
def plug (p : Body) (i : Sign) : Line := rename p (place id i)

theorem plugged (p : Body) (s : Sign → D) (i : Sign) :
    Holds E M (plug p i) s ↔ Holds E M p (place s (s i)) :=
  renamed _ _ p _ s _ (by rintro (_|i) <;> rfl)

theorem oldCondition (c : Line) (p : Body) (s : Sign → D) (x : D) :
    Holds E M c (change s (fresh c p) x) ↔ Holds E M c s := by
  apply onUsed (f := id)
  exact fun i h => unchanged _ _ fun e => (Space.finite _).1 _ (e ▸ h)

theorem newInstance (c : Line) (p : Body) (s : Sign → D) (x : D) :
    Holds E M (plug p (fresh c p)) (change s (fresh c p) x) ↔ Holds E M p (place s x) := by
  apply (plugged p _ _).trans
  apply onUsed (f := Ink.push id)
  rintro (_|i) k
  · exact changed _ _ _
  apply unchanged
  intro e
  have v : Inside i (code p (Ink.push id)) := (Inside.right _ (.here _)).trans k
  exact (Space.finite _).2 _ (e ▸ v)

end Approximation

end ReasonProblem.Diagrams.Reflection
