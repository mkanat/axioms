import RelationalCrypto.RatioPlane
import Mathlib.Tactic.IntervalCases

/-! §4.3 allows public seeds in an ambient Euclidean model. These two possible seed
placements illustrate exactly which input information the initial ordinal table carries.
The comparison uses the equilateral coordinate frame of RatioPlane. -/

namespace RelationalCrypto.PublicSeeds

open RatioPlane (Point separation)

inductive Label | origin | unit | third | seed deriving DecidableEq

def point (s : ℚ) : Label → Point
  | .origin => (0,0)
  | .unit => (1,0)
  | .third => (0,1)
  | .seed => (s,0)

abbrev Table := Label → Label → Label → Label → Prop

def table (s : ℚ) : Table := fun a b c d =>
  separation (point s a, point s b) < separation (point s c, point s d)

/-- On this entire range the six unordered off-diagonal pairs have four ranks,
in increasing order: origin–seed, unit–seed, third–seed, and the three frame sides. -/
private def rank : Label → Label → ℕ
  | .origin,.seed | .seed,.origin => 1
  | .unit,.seed | .seed,.unit => 2
  | .third,.seed | .seed,.third => 3
  | a,b => if a = b then 0 else 4

private def lengthAt (s : ℚ) : ℕ → ℚ
  | 0 => 0
  | 1 => s^2
  | 2 => (1-s)^2
  | 3 => 1-s+s^2
  | _ => 1

private theorem separation_rank (s : ℚ) (a b : Label) :
    separation (point s a, point s b) = lengthAt s (rank a b) := by
  cases a <;> cases b <;> simp [point, rank, lengthAt, separation, RatioPlane.normSq] <;> ring

/-- Equality covers all old comparisons, including all ties and diagonal pairs. -/
theorem same_table : table (1/5) = table (1/3) := by
  funext a b c d
  simp only [table, separation_rank]
  have bound (i j : Label) : rank i j < 5 := by cases i <;> cases j <;> decide
  generalize hn : rank a b = n
  generalize hm : rank c d = m
  have hn' : n < 5 := hn ▸ bound a b
  have hm' : m < 5 := hm ▸ bound c d
  interval_cases n <;> interval_cases m <;> norm_num [lengthAt]

/-- The midpoint of the base is (1/2,0) in both ambient placements. -/
def closerToMidpoint (s : ℚ) : Prop :=
  separation (point s .seed, (1/2,0)) < separation (point s .seed, point s .origin)

theorem incompatible_answers : ¬ closerToMidpoint (1/5) ∧ closerToMidpoint (1/3) := by
  norm_num [closerToMidpoint,point,separation,RatioPlane.normSq]

/-- A decision based only on that table cannot agree with both external placements. -/
theorem no_table_only_rule (answer : Table → Prop) :
    ¬ ∀ s : ℚ, answer (table s) ↔ closerToMidpoint s := by
  intro correct
  have first := correct (1/5)
  rw [same_table] at first
  exact incompatible_answers.1 (first.mp ((correct (1/3)).mpr incompatible_answers.2))

end RelationalCrypto.PublicSeeds
