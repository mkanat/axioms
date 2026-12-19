import Mathlib.Analysis.Normed.Affine.AddTorsor
import ReasonSpace.Foundations.Questions
import ReasonSpace.Representation.Euclidean

noncomputable section
namespace ReasonSpace.Paper
variable {I V : Type*} [Fintype I] [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  (p : I → V) {a b x y : W I}

/-- The location assigned by a drawing to a participant's list of shares. -/
def mark (a : W I) := ∑ i, a i • p i

@[simp] theorem mark_atom (i : I) : mark p (atom i) = p i := by
  classical
  simp [mark]

theorem mark_pair (a b : W I) :
    mark p (pair a b) = midpoint ℝ (mark p a) (mark p b) := by
  simp only [pair,mark,Pi.smul_apply,Pi.add_apply,smul_eq_mul,mul_smul,add_smul,
    Finset.sum_add_distrib,Finset.smul_sum,smul_add,midpoint_eq_smul_add,invOf_eq_inv]

theorem tie_mid (x y : W I) :
    dist (mark p (pair x y)) (mark p x) = dist (mark p (pair x y)) (mark p y) := by
  rw [mark_pair, dist_midpoint_left, dist_midpoint_right]

theorem mark_mix (a b : W I) (n : ℕ) :
    mark p (mix a b n) = (fun z => midpoint ℝ z (mark p b))^[n] (mark p a) := by
  induction n with
  | zero => simp
  | succ n ih => rw [mix_succ,mark_pair,ih,Function.iterate_succ_apply']

/-- The weak Similarity answers represented by this drawing, restricted by Participation. -/
def read (a x y : W I) := Ask a x y ∧ dist (mark p a) (mark p x) ≤ dist (mark p a) (mark p y)

def RepresentsAll (s : Laws I) := Function.Injective p ∧ s.r = read p

theorem sameAnswers (e : mark p a = mark p b) : SameAnswers (read p) a b := by
  intro u v h k; simp [read,h,k,e]

omit [NormedAddCommGroup V] [InnerProductSpace ℝ V] in
theorem Valid.mixed (u : Valid a) (v : Valid b) (k : ℕ) : Valid (mix a b k) := by
  induction k with
  | zero => simpa
  | succ k ih => rw [mix_succ];exact ih.pairing v

omit [NormedAddCommGroup V] [InnerProductSpace ℝ V] in
theorem Full.mixed (u : Full a) (v : Valid b) (k : ℕ) : Full (mix a b k) := by
  induction k with
  | zero => simpa
  | succ k ih => rw [mix_succ];exact ih.left v

theorem approx_label [Nonempty I] (i : I) {r : ℝ} (h : 0 < r) :
    ∃ x, Full x ∧ dist (p i) (mark p x) < r := by
  obtain ⟨x,hx⟩ := exists_full (I := I)
  let d := dist (mark p x) (p i)
  obtain ⟨k,hk⟩ := exists_pow_lt_of_lt_one (div_pos h (show 0 < d+1 by unfold d;positivity))
    (by norm_num : (1/2:ℝ) < 1)
  rw [lt_div_iff₀ (by unfold d;positivity : 0 < d+1)] at hk
  refine ⟨_,hx.mixed (atom_valid i) k,?_⟩
  rw [dist_comm,mark_mix,mark_atom,toward]
  unfold d at hk
  linarith [show 0 < (1/2:ℝ)^k by positivity]

omit [NormedAddCommGroup V] [InnerProductSpace ℝ V] in
theorem Full.ne_atom (h : Full x) (i j : I) (ne : i ≠ j) : x ≠ atom i := by
  classical
  intro e
  have a := h.pos j
  simp [e,ne] at a

theorem separated (inj : Function.Injective p) (N : 3 ≤ Fintype.card I) {i j : I} (ne : i ≠ j) :
    ¬ SameAnswers (read p) (atom i) (atom j) := by
  let : Nonempty I := ⟨i⟩
  have h := half_pos (dist_pos.mpr (inj.ne ne))
  obtain ⟨x,hx,a⟩ := approx_label p i h
  obtain ⟨y,hy,b⟩ := approx_label p j h
  have u : dist (p i) (mark p x) < dist (p i) (mark p y) := by
    linarith [dist_triangle_right (p i) (p j) (mark p y)]
  have v : dist (p j) (mark p y) < dist (p j) (mark p x) := by
    linarith [dist_triangle_right (p i) (p j) (mark p x)]
  have xy : x ≠ y := fun e => u.ne (by rw [e])
  have t := (hx.ask N hy.toValid (atom_valid i) xy (hx.ne_atom i j ne)
    (hy.ne_atom i j ne)).turn.turn
  have w := (hx.ask N hy.toValid (atom_valid j) xy (hx.ne_atom j i ne.symm)
    (hy.ne_atom j i ne.symm)).turn.turn
  intro z
  have d := ((z x y t w).mp ⟨t,by simpa using u.le⟩).2
  rw [mark_atom] at d
  exact v.not_ge d

theorem stability (h : Ask a x y) (l : ¬read p a y x) :
    ∃ k, 0 < k ∧ Ask a x (mix a y k) ∧ ¬ read p a (mix a y k) x := by
  have g : dist (mark p a) (mark p x) < dist (mark p a) (mark p y) :=
    lt_of_not_ge fun e => l ⟨h.rev,e⟩
  obtain ⟨k,hk,d⟩ := eventual g
  rw [← mark_mix] at d
  have ne : a ≠ mix a y k := by
    intro e
    have z := (dist_nonneg.trans_lt d).ne
    exact z (dist_eq_zero.mpr (congrArg _ e)).symm
  have m : x ≠ mix a y k := fun e => d.ne (congrArg (fun z => dist (mark p a) (mark p z)) e)
  obtain ⟨i,j,t,u,v,w,o,r,s⟩ := h.reps
  have pos : 0 < mix a y k t := by
    cases k with
    | zero => omega
    | succ n =>
      rw [mix_succ,pair_apply]
      exact half_pos (add_pos_of_nonneg_of_pos ((h.subject.mixed h.second n).nn _) w)
  exact ⟨k,hk,⟨h.subject,h.first,h.subject.mixed h.second k,h.px,ne,m,i,j,t,u,v,pos,o,r,s⟩,
    fun e => d.not_ge e.2⟩

/-- §27. The converse for the actual participation rule, including
coincident marks of distinct participants and all small universes. -/
def ofDrawing (inj : Function.Injective p) : Laws I where
  r := read p
  domain h := h.1
  total h := (le_total _ _).imp (fun e => ⟨h,e⟩) (fun e => ⟨h.rev,e⟩)
  trans a b h := ⟨h,a.2.trans b.2⟩
  agreement := by
    intro a b x y _ u v h
    have g := mid_agree u.2 v.2
    refine ⟨⟨h,by rw [mark_pair]; exact g.1⟩,fun z w => ?_⟩
    have k := g.2 (.inl (lt_of_not_ge fun t => z ⟨u.1.rev,t⟩))
    rw [← mark_pair] at k
    exact k.not_ge w.2
  separation := separated p inj
  balance := fun {x y} h => ⟨h, (tie_mid p x y).le⟩
  closer := by
    intro x y _ u v
    have ne : mark p x ≠ mark p y := fun e => u (sameAnswers p e)
    have k := v.2
    rw [mark_pair, dist_left_midpoint, Real.norm_of_nonneg (by norm_num : (0:ℝ) ≤ 2),
      inv_mul_eq_div] at k
    exact (half_lt_self (dist_pos.mpr ne)).not_ge k
  stable := stability p

theorem converse (inj : Function.Injective p) : RepresentsAll p (ofDrawing p inj) := ⟨inj,rfl⟩

end ReasonSpace.Paper
