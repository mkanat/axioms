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

variable {I : Type} [Fintype I]

def subject (i : I) : W (Label I) := atom (.inr i)
def anchor (b : Bool) : W (Label I) := atom (.inl b)

theorem permitted (i : I) : Ask (subject i) (anchor true) (anchor false) :=
  ask_atoms (by simp) (by simp) (by simp)

open Classical in
def answer (s : Laws (Label I)) (i : I) : Reply :=
  if s.r (subject i) (anchor true) (anchor false) then
    if s.r (subject i) (anchor false) (anchor true) then none else some true
  else some false

theorem answer_spec (s : Laws (Label I)) (i : I) :
    (answer s i = some true ↔ s.favors (subject i) (anchor true) (anchor false)) ∧
    (answer s i = none ↔ s.tie (subject i) (anchor true) (anchor false)) ∧
    (answer s i = some false ↔ s.favors (subject i) (anchor false) (anchor true)) := by
  have h := s.total (permitted i)
  unfold answer Laws.favors Laws.tie
  split_ifs <;> simp_all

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
theorem realize (v : I → Reply) : ∃ s : Laws (Label I), answer s = v := by
  let p := drawing (fun i => offset (v i))
  let s := ofDrawing p (distinct _)
  have h : RepresentsAll p s := converse p (distinct _)
  refine ⟨s, ?_⟩
  funext i
  have h₁ := h.weak (permitted i)
  have h₂ := h.weak (permitted i).rev
  unfold answer
  simp only [h₁, h₂]
  simp only [subject, anchor, mark_atom, ← dist_sq_le]
  rcases e : v i with (_ | (_ | _)) <;>
    norm_num [p, drawing, e, point, offset, EuclideanSpace.dist_sq_eq, Fin.sum_univ_two,
      Real.dist_eq]

end Knowing
