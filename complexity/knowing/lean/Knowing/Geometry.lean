import ReasonSpace.Consequences.Decisions.Comparisons

/-!
# Independent answers with two shared anchors

A question is always an actual question on atoms in the space paper.
An answer of `none` means a tie, not missing data.
-/

open ReasonSpace ReasonSpace.Paper
noncomputable section
namespace Knowing

abbrev Reply := Option Bool
abbrev Label (I : Type) := Bool ⊕ I

/-- A completion supplies both directions of every comparison on finite descriptions. -/
abbrev Completion (I : Type) := {r : Answers (Label I) // Rules r}

variable {I : Type}

def subject (i : I) : Term (Label I) := .point (.inr i)
def anchor (b : Bool) : Term (Label I) := .point (.inl b)

theorem permitted [Fintype I] (i : I) (b : Bool) :
    Permitted (subject i) (anchor b) (anchor (!b)) :=
  (permitted_iff ..).mpr (ask_atoms (by simp) (by simp) (by cases b <;> simp))

open Classical in
def answer (s : Completion I) (i : I) : Reply :=
  if s.val (subject i) (anchor true) (anchor false) then
    if s.val (subject i) (anchor false) (anchor true) then none else some true
  else some false

theorem answer_spec [Fintype I] (s : Completion I) (i : I) :
    let a := s.val (subject i) (anchor true) (anchor false)
    let b := s.val (subject i) (anchor false) (anchor true)
    (answer s i = some true ↔ a ∧ ¬b) ∧
    (answer s i = none ↔ a ∧ b) ∧
    (answer s i = some false ↔ b ∧ ¬a) := by
  have h := s.property.total (permitted i true)
  dsimp only [answer]
  split_ifs <;> simp_all

variable [Fintype I]

private abbrev Plane := EuclideanSpace ℝ (Fin 2)
private def point (x y : ℝ) : Plane := WithLp.toLp 2 ![x, y]
private def offset : Reply → ℝ
  | none => 0
  | some true => 1
  | some false => -1

private def height (i : I) : ℝ := ((Fintype.equivFin I i).val : ℝ) + 1

private def drawing (v : I → ℝ) : Label I → Plane
  | .inl true => point 1 0
  | .inl false => point (-1) 0
  | .inr i => point (v i) (height i)

private theorem distinct (v : I → ℝ) : Function.Injective (drawing v) := by
  have pos (i : I) : 0 < height i := by unfold height; positivity
  intro i j h
  have x := congrArg (fun p : Plane => p 0) h
  have y := congrArg (fun p : Plane => p 1) h
  rcases i with ((_ | _) | i) <;> rcases j with ((_ | _) | j) <;>
    norm_num [drawing, point] at x <;>
    norm_num [drawing, point, (pos _).ne, (pos _).ne'] at y <;> simp
  apply (Fintype.equivFin I).injective
  apply Fin.ext
  unfold height at y
  exact_mod_cast (add_right_cancel y : ((Fintype.equivFin I i).val : ℝ) =
    (Fintype.equivFin I j).val)

/-- There is no restriction on the common-anchor score of any subject. -/
theorem arbitrary (x : I → ℝ) :
    ∃ p : Label I → EuclideanSpace ℝ (Fin 2), Function.Injective p ∧
      ∀ i, dist (p (.inr i)) (p (.inl false)) ^ 2 - dist (p (.inr i)) (p (.inl true)) ^ 2 =
        x i := by
  refine ⟨drawing (fun i => x i / 4), distinct _, fun i => ?_⟩
  simp [drawing,point,EuclideanSpace.dist_sq_eq, Fin.sum_univ_two,Real.dist_eq]
  ring

/-- The same plane works for arbitrarily many ties and both strict signs. -/
theorem realize (v : I → Reply) : ∃ s : Completion I, answer s = v := by
  let p := drawing (fun i => offset (v i))
  refine ⟨⟨drawingAnswers p, rules_of_drawing p (distinct _)⟩, ?_⟩
  funext i
  have h₁ := permitted i true
  have h₂ := permitted i false
  simp only [Bool.not_true, Bool.not_false] at h₁ h₂
  simp only [answer, drawingAnswers, h₁, h₂, true_and]
  simp only [subject, anchor, Term.eval, ← dist_sq_le]
  rcases e : v i with (_ | (_ | _)) <;>
    norm_num [p, drawing, e, point, offset, EuclideanSpace.dist_sq_eq, Fin.sum_univ_two,
      Real.dist_eq]

end Knowing
