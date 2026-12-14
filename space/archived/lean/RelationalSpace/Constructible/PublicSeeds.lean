import RelationalSpace.Constructible.RationalPlane

/-! External models for §4.2. The analyst supplies rational coordinates to compare
two extensions of the same initial ranking. The observer has only named creations
and their comparisons at that stage. Giving a fraction an observer-side geometric
meaning requires a separate construction of a subdivision. -/

namespace RelationalSpace.PublicSeeds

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

/-- Equality covers all old comparisons, including all ties and diagonal pairs. -/
theorem same_table : table (1/5) = table (1/3) := by
  funext a b c d
  apply propext
  cases a <;> cases b <;> cases c <;> cases d <;> unfold table <;> decide +kernel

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

end RelationalSpace.PublicSeeds
