import ReasonProblem.Possibility.Completion
import ReasonSpace.Representation.Theorem

/-! Two fixed substitutions suffice to witness the difference of two
individuals. Hence Separation passes to pointwise settled answers. -/
namespace ReasonProblem.Possibility
open ReasonSpace ReasonSpace.Paper Filter

variable {J : Type} [Fintype J] {i j : J} {z : W J} {s : ℕ → Laws J} {r : Weak J}

/-- The balanced question is available, and so is the one obtained
by substituting the other label in the first alternative. -/
theorem tests (N : 3 ≤ Fintype.card J) (u : Full z) (ne : i ≠ j) :
    Ask (pair (atom i) z) (atom i) z ∧ Ask (pair (atom i) z) (atom j) z := by
  have full := u.right (atom_valid i)
  have diff : pair (atom i) z ≠ z := by
    intro e
    have d := congrFun e j
    classical
    simp [ne] at d
    linarith [u.pos j]
  exact ⟨full.ask N (atom_valid _) u.toValid (full.ne_atom _ _ ne)
    diff (u.ne_atom _ _ ne).symm,
    full.ask N (atom_valid _) u.toValid (full.ne_atom _ _ ne.symm)
    diff (u.ne_atom _ _ ne.symm).symm⟩

def TwoTests (r : Weak J) :=
  ∀ {i j : J} {z : W J}, i ≠ j →
    r (pair (atom i) z) (atom j) z → ¬ r (pair (atom j) z) (atom i) z

section
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V] {p : J → V}
  {t : Laws J}

private theorem obtuse (h : RepresentsAll p t) (a : t.r (pair (atom i) z) (atom j) z) :
    dist (p i) (p j)^2 + dist (p j) (mark p z)^2 ≤ dist (p i) (mark p z)^2 := by
  rw [h.2] at a
  have le := pow_le_pow_left₀ dist_nonneg a.2 2
  rw [mark_pair,mark_atom,mark_atom,median,median,dist_self,dist_comm (mark p z) (p j)] at le
  linarith

/-- No choice of an ambient geometry is needed for the two questions. -/
theorem from_drawing (h : RepresentsAll p t) : TwoTests t.r := by
  intro i j z ne a b
  have c := obtuse h a
  have d := obtuse h b
  rw [dist_comm (p j) (p i)] at d
  linarith [sq_pos_of_pos (dist_pos.mpr (h.1.ne ne))]

end

theorem all_drawings (t : Laws J) : TwoTests t.r := by
  obtain ⟨_,_,_,_,_,_,h⟩ := t.representation
  exact from_drawing h

theorem Settles.separation_of_tests (h : Settles s r) (g : ∀ n, TwoTests (s n).r) :
    Separates r := by
  intro N i j ne same
  let _ : Nonempty J := ⟨i⟩
  obtain ⟨u,hu⟩ := exists_full (I := J)
  obtain ⟨a,b⟩ := tests N hu ne
  obtain ⟨c,d⟩ := tests N hu ne.symm
  have x := (same.2.1 _ _ a b).mp (h.eventual.mpr
    (Eventually.of_forall fun n => (s n).balance a))
  have y := (same.2.1 _ _ d c).mpr (h.eventual.mpr
    (Eventually.of_forall fun n => (s n).balance c))
  obtain ⟨n,f,k⟩ := ((h.truth x).and (h.truth y)).exists
  exact g n ne f k

/-- For arbitrary converging systems we invoke the space theorem.
For rational samples the given drawings already suffice. -/
theorem Settles.complete_iff (h : Settles s r) : (∃ t : Laws J, t.r = r) ↔ Stable r := by
  rw [h.criterion,and_iff_right (h.separation_of_tests fun _ => all_drawings _)]

end ReasonProblem.Possibility
