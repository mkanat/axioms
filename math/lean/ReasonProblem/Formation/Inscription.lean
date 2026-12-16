import ReasonProblem.Formation.Numeral

/-! Every word used in the mathematical constructions has a legal,
unambiguous inscription even before making any Similarity comparison. -/
namespace ReasonProblem.Inscription
open ReasonSpace
variable {I : Type}

def spell (a b : I) : List Bool → Term I
  | [] => .joint (.point a) (.point b)
  | i :: tail => .joint (.point (if i then b else a)) (spell a b tail)

end ReasonProblem.Inscription

namespace ReasonProblem.Formation
open ReasonSpace ReasonSpace.Paper Term Current Ratio CollectionRatioSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open Inscription

variable {I : Type} {a b : I}

def digit : Bool → Ratio
  | false => Ratio.none
  | true => one

def center := mean Ratio.none one
def score : List Bool → Ratio
  | [] => center
  | i :: w => mean (digit i) (score w)

theorem reads (a b : I) (w : List Bool) : Rate a b (spell a b w) (score w) := by
  induction w with
  | nil => exact (left a b).pair (right a b)
  | cons i _ ih =>
    cases i
    · exact (left a b).pair ih
    exact (right a b).pair ih

theorem inner (w : List Bool) : Ratio.none <ᵣ score w ∧ score w <ᵣ one := by
  induction w with
  | nil => exact middle one_pos
  | cons i w ih =>
    cases i
    · exact ⟨(middle ih.1).1,(middle ih.1).2.then_le ih.2.le⟩
    have e := swap one (score w)
    exact ⟨ih.1.then_le ((middle ih.2).1.le.chain e.2),e.1.then_lt (middle ih.2).2⟩

theorem written (ab : a ≠ b) (w : List Bool) : Legal (spell a b w) := by
  induction w with
  | nil => exact .group (.single _) (.single _) fun e =>
      one_pos.not_le (test ab (left _ _) (right _ _) e).2
  | cons i w ih =>
    cases i
    · exact .group (.single _) ih fun e =>
        (inner w).1.not_le (test ab (left _ _) (reads _ _ w) e).2
    exact .group (.single _) ih fun e =>
      (inner w).2.not_le (test ab (right _ _) (reads _ _ w) e).1

theorem low (w : List Bool) : score (false :: w) <ᵣ center :=
  Ratio.Lt.of_not_le fun e => (inner w).2.not_le (sum_iff.mp e).remove_left

theorem high (w : List Bool) : center <ᵣ score (true :: w) :=
  Ratio.Lt.of_not_le fun e =>
    (inner w).1.not_le (sum_iff.mp (e.chain (swap _ _).1)).remove_left

theorem marked (i : Bool) (w : List Bool) : ¬ score (i :: w) ≃ᵣ center := by
  cases i
  · exact fun e => (low w).not_le e.2
  exact fun e => (high w).not_le e.1

theorem faithful (u v : List Bool) (e : score u ≃ᵣ score v) : u = v := by
  induction u generalizing v with
  | nil =>
    cases v with
    | nil => rfl
    | cons j v => exact (marked j v e.flip).elim
  | cons i u ih =>
    cases v with
    | nil => exact (marked i u e).elim
    | cons j v =>
      cases i <;> cases j
      · exact congrArg (List.cons _) (ih v (cancel e))
      · exact ((low u).not_le ((high v).le.chain e.2)).elim
      · exact ((low v).not_le ((high u).le.chain e.1)).elim
      exact congrArg (List.cons _) (ih v (cancel e))

theorem same_writing (ab : a ≠ b) (u v : List Bool) :
    Regroup (spell a b u) (spell a b v) ↔ u = v :=
  ⟨fun e => faithful u v (test ab (reads _ _ _) (reads _ _ _) e),
    fun h => h ▸ Regroup.refl _⟩

end ReasonProblem.Formation
