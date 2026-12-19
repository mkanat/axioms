import ReasonSpace.Consequences.Constructions.Ladder
import ReasonSpace.Consequences.Constructions.Recipes
import ReasonSpace.Consequences.Geometry.Cross

/-! T7. A frame records answers about existing labels, with b the center
and bu the unit. Each pair of axes needs just one bisector decision. -/
noncomputable section
namespace ReasonSpace.Paper
open scoped RealInnerProductSpace
universe u
variable {I : Type u} [Fintype I] {D : Type*}
  {s : Laws I} {b u x : I} {lo hi : D → I}

structure Frame (s : Laws I) (b u : I) (lo hi : D → I) : Prop where
  unit : b ≠ u
  ends : ∀ i, s.M (atom (lo i)) (atom b) (atom (hi i))
  radius : ∀ i, hi i = u ∨ s.tie (atom b) (atom (hi i)) (atom u)
  cross : ∀ i j, i ≠ j →
    s.tie (atom (hi i)) (atom (lo j)) (atom (hi j)) ∨
    s.tie (atom (hi j)) (atom (lo i)) (atom (hi i))

theorem Cross.frame {a c d e : I} (f : Cross s a b c d)
    (y : s.M (atom d) (atom b) (atom e)) :
    Frame s b c (fun i : Bool => if i then a else e) (fun i => if i then c else d) := by
  refine ⟨f.arms.1,?_,?_,?_⟩
  · rintro (_|_)
    · refine ⟨⟨y.1.2,y.1.1⟩,?_⟩
      have t := s.domain y.1.1
      have eb : e ≠ b := mt (congrArg atom) t.py.symm
      have ed : e ≠ d := mt (congrArg atom) t.xy.symm
      have bd : b ≠ d := mt (congrArg atom) t.px
      apply ((s.model.represents.midpoint_test eb ed bd).mpr ?_).2
      rw [midpoint_comm]
      exact (s.model.represents.midpoint_test bd.symm ed.symm eb.symm).mp y
    exact f.line
  · rintro (_|_)
    · exact Or.inr ⟨s.trans f.radius.1 f.line.1.1
        (ask_atoms f.arms.2.1 f.arms.1 f.arms.2.2.symm),
        s.trans f.line.1.2 f.radius.2 (ask_atoms f.arms.1 f.arms.2.1 f.arms.2.2)⟩
    exact Or.inl rfl
  rintro (_|_) (_|_) ne
  · exact (ne rfl).elim
  · exact Or.inl f.bisector
  · exact Or.inr f.bisector
  exact (ne rfl).elim

namespace Frame
variable (f : Frame s b u lo hi)
include f

theorem orthonormal : Orthonormal ℝ (s.atUnit b u ∘ hi) := by
  obtain ⟨h,o,e⟩ := s.unitDrawing f.unit
  let p := s.atUnit b u
  have perp (i j : D) (t : s.tie (atom (hi i)) (atom (lo j)) (atom (hi j))) :
      ⟪p (hi i),p (hi j)⟫ = 0 := by
    have g := h.equal t
    rw [h.ends o (f.ends j)] at g
    simpa using (neutral (p (hi i)) 0 (p (hi j))).mp (by simpa using g)
  constructor
  · intro i
    rcases f.radius i with r|t
    · simpa only [Function.comp_apply,r] using (show ‖s.atUnit b u u‖ = 1 from e)
    have g := h.equal t
    rw [o,dist_zero_left,dist_zero_left,e] at g
    exact g
  intro i j ne
  rcases f.cross i j ne with t|t
  · exact perp i j t
  rw [real_inner_comm]
  exact perp j i t

theorem rank [Fintype D] :
    Module.finrank ℝ (Submodule.span ℝ (Set.range (s.atUnit b u ∘ hi))) = Fintype.card D :=
  finrank_span_eq_card f.orthonormal.linearIndependent

theorem new_direction [Fintype D] (ne : x ≠ b)
    (t : ∀ i, s.tie (atom x) (atom (lo i)) (atom (hi i))) :
    let p := s.atUnit b u
    p x ∉ Submodule.span ℝ (Set.range (p ∘ hi)) ∧
    Module.finrank ℝ (Submodule.span ℝ (Set.range
      (fun i : Option D => i.casesOn' (p x) (p ∘ hi)))) = Fintype.card D + 1 := by
  obtain ⟨h,o,_⟩ := s.unitDrawing f.unit
  have nz : s.atUnit b u x ≠ 0 := o ▸ h.1.ne ne
  have k (i : D) : dist (s.atUnit b u x) (-(s.atUnit b u ∘ hi) i) =
      dist (s.atUnit b u x) ((s.atUnit b u ∘ hi) i) := by
    rw [Function.comp_apply,← h.ends o (f.ends i)]
    exact h.equal (t i)
  exact ⟨outside_span nz k,increase f.orthonormal nz k⟩

/-- The sign is read even for a point outside the frame's span. -/
theorem side (i : D) (l : x ≠ lo i) (r : x ≠ hi i) :
    let p := s.atUnit b u
    (s.favors (atom x) (atom (hi i)) (atom (lo i)) ↔ 0 < ⟪p x,p (hi i)⟫) ∧
    (s.tie (atom x) (atom (lo i)) (atom (hi i)) ↔ ⟪p x,p (hi i)⟫ = 0) ∧
    (s.favors (atom x) (atom (lo i)) (atom (hi i)) ↔ ⟪p x,p (hi i)⟫ < 0) := by
  obtain ⟨h,o,_⟩ := s.unitDrawing f.unit
  have q := ask_atoms l r (mt (congrArg atom) (s.domain (f.ends i).1.1).xy)
  dsimp only
  rw [h.favors q.rev,h.tie q,h.favors q,mark_atom,mark_atom,mark_atom,h.ends o (f.ends i),
      ← dist_sq_lt,← dist_sq_eq,← dist_sq_lt]
  have k := opposite (s.atUnit b u x) 0 (s.atUnit b u (hi i))
  rw [zero_sub,zero_add,sub_zero] at k
  constructor
  · constructor <;> intro <;> linarith
  constructor <;> constructor <;> intro <;> linarith

variable [Fintype D]

theorem grid_lengths (r t : D → ℝ) :
    let v := s.atUnit b u ∘ hi
    dist (grid v r) (grid v t) ^ 2 = ∑ i, (r i - t i)^2 :=
  grid_distance f.orthonormal r t

theorem exact_grid (n : ℕ) (m : D → ℤ) :
    let start : Display.{u} s.model.space :=
      ⟨I,inferInstance,s,s.atUnit b u,(s.unitDrawing f.unit).1⟩
    ∃ e, start.History e ∧ e.Has (grid (s.atUnit b u ∘ hi) fun i => share n * m i) := by
  exact (Reach.grid_point _ n m).history _ ⟨b,(s.unitDrawing f.unit).2.1⟩
    (fun i => ⟨hi i,rfl⟩)

theorem approximate (r : D → ℝ) {ε : ℝ} (pos : 0 < ε) :
    let start : Display.{u} s.model.space :=
      ⟨I,inferInstance,s,s.atUnit b u,(s.unitDrawing f.unit).1⟩
    ∃ e, start.History e ∧ ∃ i, dist (grid (s.atUnit b u ∘ hi) r) (e.drawing i) < ε := by
  dsimp only
  refine grid_history _ ?_ ?_ f.orthonormal r pos
  · exact ⟨b,(s.unitDrawing f.unit).2.1⟩
  exact fun i => ⟨hi i,rfl⟩

/-- Integer components -2, 0 and 2 realize all three answers independently.
The zero vector reuses the center. -/
theorem sign_patterns (m : D → ℤ) :
    let start : Display.{u} s.model.space :=
      ⟨I,inferInstance,s,s.atUnit b u,(s.unitDrawing f.unit).1⟩
    ∃ e, start.History e ∧ ∃ x : e.labels, ∀ i,
      dist (e.drawing x) (s.atUnit b u (lo i)) ^ 2 -
      dist (e.drawing x) (s.atUnit b u (hi i)) ^ 2 = 4 * (m i : ℝ) := by
  obtain ⟨e,h,x,g⟩ := f.exact_grid 0 m
  refine ⟨e,h,x,fun i => ?_⟩
  obtain ⟨q,o,_⟩ := s.unitDrawing f.unit
  rw [g,q.ends o (f.ends i)]
  simpa only [share,pow_zero,one_mul,grid,Function.comp_apply] using
    orientation f.orthonormal (fun j => (m j : ℝ)) i

/-- The span of this frame has dimension at least three exactly when three
distinct rulers in it can supply the three participants. Using their half-steps
preserves the comparison of their endpoints. The rank is that of the frame
itself, even when other labels lie outside its span. -/
theorem three :
    (3 ≤ Module.finrank ℝ (Submodule.span ℝ (Set.range (s.atUnit b u ∘ hi)))) ↔
    ∃ i j k, i ≠ j ∧ i ≠ k ∧ j ≠ k ∧
      Ask (two b (hi i)) (two b (hi j)) (two b (hi k)) ∧
      (s.r (two b (hi i)) (two b (hi j)) (two b (hi k)) ↔
        s.r (atom (hi i)) (atom (hi j)) (atom (hi k))) := by
  rw [f.rank]
  constructor
  · intro h
    obtain ⟨i,j,k,ij,ik,jk⟩ := Fintype.two_lt_card_iff.mp h
    have ne (i : D) : hi i ≠ b :=
      mt (congrArg atom) (s.domain (f.ends i).1.1).py.symm
    have inj : Function.Injective hi :=
      fun _ _ e => f.orthonormal.linearIndependent.injective (congrArg (s.atUnit b u) e)
    exact ⟨i,j,k,ij,ik,jk,s.arms (ne i) (ne j) (ne k) (inj.ne ij) (inj.ne ik) (inj.ne jk)⟩
  rintro ⟨i,j,k,ij,ik,jk,_⟩
  exact Fintype.two_lt_card_iff.mpr ⟨i,j,k,ij,ik,jk⟩

end Frame
end ReasonSpace.Paper
