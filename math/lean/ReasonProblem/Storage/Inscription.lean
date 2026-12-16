import ReasonProblem.NumeralQuestion
import ReasonProblem.Reading.Layout
import ReasonProblem.Logic.Realize

/-! Write any finite string by choosing one of two present members
at each pairing, beginning with their Collection. -/
namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper
variable {I : Type} {a b c : I}

def spell (a b : I) : List Bool → Term I
  | [] => .joint (.point a) (.point b)
  | i :: tail => .joint (.point (if i then b else a)) (spell a b tail)

noncomputable def share (a b : I) (w : List Bool) := weights (spell a b w) b

theorem middle (ab : a ≠ b) : share a b [] = 1/2 := by
  classical
  change pair (atom a) (atom b) b = _
  simp [ab]

theorem low (ab : a ≠ b) (w : List Bool) : share a b (false :: w) = share a b w / 2 := by
  classical
  change pair (atom a) (weights (spell a b w)) b = _
  simp [ab,share]

theorem high (a b : I) (w : List Bool) :
    share a b (true :: w) = (1 + share a b w) / 2 := by
  classical
  change pair (atom b) (weights (spell a b w)) b = _
  simp [share]

theorem inside (ab : a ≠ b) (w : List Bool) : 0 < share a b w ∧ share a b w < 1 := by
  induction w with
  | nil => rw [middle ab]; norm_num
  | cons i w h =>
    cases i
    · rw [low ab]; constructor <;> linarith
    · rw [high]; constructor <;> linarith

theorem legal (ab : a ≠ b) (w : List Bool) : Legal (spell a b w) := by
  classical
  induction w with
  | nil =>
    exact .group (.single a) (.single b) fun e =>
      (atom_inj.ne ab) ((Regroup.iff_weights _ _).mp e)
  | cons i w h =>
    refine .group (.single _) h fun e => ?_
    have eq := congrFun ((Regroup.iff_weights _ _).mp e) b
    have bound := inside ab w
    change atom (if i then b else a) b = share a b w at eq
    cases i <;> simp [ab] at eq <;> linarith

theorem formed_of_legal {u : Term I} (l : Legal u) : Numerals.Formed (weights u) := by
  induction l with
  | single i => exact .individual i
  | group _ _ n a b => exact .collect a b fun e => n ((Regroup.iff_weights _ _).mpr e)

theorem outside (ac : a ≠ c) (bc : b ≠ c) (w : List Bool) :
    weights (spell a b w) c = 0 := by
  classical
  induction w with
  | nil => change pair (atom a) (atom b) c = _; simp [ac,bc]
  | cons i w ih =>
    change pair (atom (if i then b else a)) (weights (spell a b w)) c = _
    cases i <;> simp [ac,bc,ih]

theorem halves (ab : a ≠ b) (w : List Bool) :
    share a b (false :: w) < share a b [] ∧ share a b [] < share a b (true :: w) := by
  rw [low ab,high,middle ab]
  have h := inside ab w
  constructor <;> linarith

theorem unique (ab : a ≠ b) (w z : List Bool) (h : share a b w = share a b z) : w = z := by
  induction w generalizing z with
  | nil =>
    cases z with
    | nil => rfl
    | cons i z =>
      have g := halves ab z
      cases i <;> linarith
  | cons i w f =>
    have g := halves ab w
    cases z with
    | nil => cases i <;> linarith
    | cons j z =>
      have g' := halves ab z
      cases i <;> cases j
      · rw [low ab,low ab] at h
        exact congrArg _ (f z (by linarith))
      · linarith
      · linarith
      · rw [high,high] at h
        exact congrArg _ (f z (by linarith))

theorem distinct (ab : a ≠ b) (w z : List Bool) :
    Regroup (spell a b w) (spell a b z) ↔ w = z := by
  refine ⟨fun e => unique ab w z (congrFun ((Regroup.iff_weights _ _).mp e) b),?_⟩
  rintro rfl
  exact .refl _

def store (a b : I) (x : Reading.Tree) := spell a b (Reading.pack x)

theorem writing (ab : a ≠ b) (x y : Reading.Tree) :
    Legal (store a b x) ∧ (Regroup (store a b x) (store a b y) ↔ x = y) :=
  ⟨legal ab _,fun h => Reading.injective ((distinct ab _ _).mp h),
    fun h => h ▸ Regroup.refl _⟩

end ReasonProblem.Inscription
