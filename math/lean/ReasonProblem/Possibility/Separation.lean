import ReasonProblem.Possibility.Completion
import ReasonSpace.Representation.Theorem

/-! Two fixed substitutions give a strict comparison. A Stability witness
then gives two fixed alternatives that the individuals rank differently. -/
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
  exact ⟨full.ask N (atom_valid _) u.toValid (apart i ne (full.pos j)).symm
    diff (apart i ne (u.pos j)),
    full.ask N (atom_valid _) u.toValid (apart j ne.symm (full.pos i)).symm
    diff (apart j ne.symm (u.pos i))⟩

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

/-- One successful trial gives the same two offers in every drawing
where it succeeds. Both labels can answer, and their preferences differ. -/
private theorem offers (h : RepresentsAll p t) (N : 3 ≤ Fintype.card J)
    (u : Full z) (ne : i ≠ j) {k : ℕ} (_pos : 0 < k)
    (win : ¬t.r (pair (atom i) z) (mix (pair (atom i) z) (atom j) k) z)
    (ok : Ask (pair (atom i) z) z (mix (pair (atom i) z) (atom j) k)) :
    let a := pair (atom i) z
    let x := mix a (atom i) (k+1)
    let y := mix a (atom j) (k+1)
    Ask (atom i) x y ∧ Ask (atom j) x y ∧ t.r (atom i) x y ∧ ¬ t.r (atom j) x y := by
  intro a x y
  rw [h.2] at win ⊢
  have bound : dist (mark p a) (mark p z) < dist (mark p a) (mark p (mix a (atom j) k)) :=
    lt_of_not_ge fun le => win ⟨ok.rev,le⟩
  rw [distance_mix _ _ _ k,mark_atom] at bound
  have tie : dist (mark p a) (p i) = dist (mark p a) (mark p z) := by
    unfold a
    rw [mark_pair,mark_atom,← dist_sq_eq,median,median,dist_self,dist_self,dist_comm (p i) (mark p z)]
    ring
  have smaller : dist (mark p a) (p i) < dist (mark p a) (p j) := by
    have g : 0 ≤ share k * dist (mark p a) (p j) := by unfold share; positivity
    linarith
  have margin : share k * dist (mark p a) (p j) < dist (p i) (p j) := by
    linarith [dist_triangle (mark p a) (p i) (p j)]
  have near (l : J) : dist (p l) (mark p (mix a (atom l) (k+1))) =
      share k * dist (mark p a) (p l) / 2 := by
    rw [mix,← mark_atom p l,distance_move p _ _ (share_pos _).le,dist_comm _ (mark p a),
      share,pow_succ,share]
    ring
  have dx : dist (p i) (mark p x) < dist (p i) (p j) / 2 := by
    unfold x
    rw [near]
    linarith [mul_lt_mul_of_pos_left smaller (show 0 < share k by unfold share; positivity)]
  have dy : dist (p j) (mark p y) < dist (p i) (p j) / 2 := by
    unfold y
    rw [near]
    linarith
  have f : dist (p i) (mark p x) < dist (p i) (mark p y) := by
    linarith [dist_triangle_right (p i) (p j) (mark p y)]
  have g : dist (p j) (mark p y) < dist (p j) (mark p x) := by
    linarith [dist_triangle_right (p i) (p j) (mark p x)]
  have xy : x ≠ y := fun e => f.ne (by rw [e])
  have hx : Full x := (u.right (atom_valid i)).mixed (atom_valid i) _
  have hy : Full y := (u.right (atom_valid i)).mixed (atom_valid j) _
  have b := (hx.ask N hy.toValid (atom_valid i) xy (apart i ne (hx.pos j)).symm
    (apart i ne (hy.pos j)).symm).turn.turn
  have c := (hx.ask N hy.toValid (atom_valid j) xy (apart j ne.symm (hx.pos i)).symm
    (apart j ne.symm (hy.pos i)).symm).turn.turn
  exact ⟨b,c,⟨b,by simpa [Predict] using f.le⟩,fun w => g.not_ge (by simpa [Predict] using w.2)⟩

end

def Drawn (t : Laws J) :=
  ∃ (V : Type) (_ : NormedAddCommGroup V) (_ : InnerProductSpace ℝ V)
    (p : J → V), RepresentsAll p t

theorem all_drawings (t : Laws J) : Drawn t := by
  obtain ⟨V,a,b,_,_,p,h⟩ := t.representation
  exact ⟨V,a,b,p,h⟩

private theorem Settles.different (h : Settles s r) (g : ∀ n, Drawn (s n))
    (st : Stable r) (N : 3 ≤ Fintype.card J) (u : Full z) (ne : i ≠ j)
    (strict : ¬r (pair (atom i) z) (atom j) z) : ¬ SameAnswers r (atom i) (atom j) := by
  obtain ⟨k,pos,ok,win⟩ := st (tests N u ne).2.rev strict
  let a := pair (atom i) z
  let x := mix a (atom i) (k+1)
  let y := mix a (atom j) (k+1)
  obtain ⟨n,e,f,l⟩ := ((h.missing.mp win).and ((h (atom i) x y).and (h (atom j) x y))).exists
  obtain ⟨_,_,_,_,rep⟩ := g n
  obtain ⟨b,c,v,w⟩ := offers rep N u ne pos e ok
  exact fun same => w (l.mpr ((same x y b c).mp (f.mp v)))

theorem Settles.separation_of_tests (h : Settles s r) (g : ∀ n, Drawn (s n))
    (st : Stable r) : Separates r := by
  intro N i j ne same
  let _ : Nonempty J := ⟨i⟩
  obtain ⟨u,hu⟩ := exists_full (I := J)
  by_cases x : r (pair (atom i) u) (atom j) u
  · have y : ¬r (pair (atom j) u) (atom i) u := by
      intro w
      obtain ⟨n,a,b⟩ := ((h.truth x).and (h.truth w)).exists
      obtain ⟨_,_,_,_,rep⟩ := g n
      exact from_drawing rep ne a b
    exact h.different g st N hu ne.symm y (fun _ _ a b => (same _ _ b a).symm)
  exact h.different g st N hu ne x same

/-- For arbitrary converging systems we invoke the space theorem.
For rational samples the given drawings already suffice. -/
theorem Settles.complete_iff (h : Settles s r) : (∃ t : Laws J, t.r = r) ↔ Stable r := by
  rw [h.criterion]
  exact ⟨And.right,fun st => ⟨h.separation_of_tests (fun _ => all_drawings _) st,st⟩⟩

end ReasonProblem.Possibility
