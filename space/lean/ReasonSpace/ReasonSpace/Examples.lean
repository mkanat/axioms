import ReasonSpace.Euclidean

/-! Exact arithmetic checks on the examples from §8.2. -/
namespace ReasonSpace.Examples

private def sq (x y : ℚ × ℚ) := (x.1-y.1)^2 + (x.2-y.2)^2
private def mean (x y : ℚ × ℚ) := ((x.1+y.1)/2,(x.2+y.2)/2)

def point_order (h : ℚ) :=
  let a : ℚ × ℚ := (-3,0)
  let b : ℚ × ℚ := (3,0)
  let x : ℚ × ℚ := (10,0)
  let y : ℚ × ℚ := (0,h)
  sq a b < sq b x ∧ sq b x < sq a y ∧ sq a y = sq b y ∧
    sq b y < sq a x ∧ sq a x < sq x y

def group_answer (h : ℚ) :=
  let m := mean (-3,0) (3,0)
  sq m (10,0) - sq m (0,h)

/-- All three joint answers remain open under the very same point order. -/
theorem ambiguity :
    point_order 9 ∧ point_order 10 ∧ point_order 11 ∧
      0 < group_answer 9 ∧ group_answer 10 = 0 ∧ group_answer 11 < 0 := by
  norm_num [point_order,group_answer,sq,mean]

private def fourth (x y : ℚ × ℚ) := (x.1-y.1)^4 + (x.2-y.2)^4

theorem fourth_power_failure :
    let p : ℚ × ℚ := (1,0)
    let q : ℚ × ℚ := (3,-1)
    let x : ℚ × ℚ := (2,4)
    let y : ℚ × ℚ := (-2,-4)
    fourth p x < fourth p y ∧ fourth q x < fourth q y ∧
      fourth (mean p q) y < fourth (mean p q) x := by
  norm_num [mean,fourth]

def lexLess (x y : ℚ × ℚ) := x.1 < y.1 ∨ (x.1 = y.1 ∧ x.2 < y.2)

/-- On this nonnegative quadrant all displayed pairs are displacements
from the origin. No iterate along the diagonal can witness Stability. -/
theorem lex_failure :
    lexLess (1,0) (1,1) ∧ ∀ k : ℕ,
      lexLess ((fun t => mean t (1,1))^[k] (0,0)) (1,0) := by
  refine ⟨by norm_num [lexLess],fun k => Or.inl ?_⟩
  induction k with
  | zero => norm_num
  | succ k ih =>
    rw [Function.iterate_succ_apply']
    simp only [mean] at ih ⊢
    linarith

/-- On just two effects, commutativity and idempotence can coexist with
a joint effect that absorbs a participant. The third-context premise
is empty on this carrier. -/
theorem two_only :
    ∃ j : Bool → Bool → Bool, (∀ x, j x x = x) ∧ (∀ x y, j x y = j y x) ∧
      (∀ a b c d, j (j a b) (j c d) = j (j a c) (j b d)) ∧
      j false true = false ∧ ¬ ∃ z : Bool, z ≠ false ∧ z ≠ true := by
  exact ⟨(· && ·),by decide⟩

end ReasonSpace.Examples
