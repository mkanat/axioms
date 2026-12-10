import EuclideanProofs.Ruler
import Mathlib.Analysis.Complex.Basic
import Mathlib.Geometry.Euclidean.PerpBisector
import Mathlib.Tactic.FinCases

noncomputable section
namespace ScaleneSpace.External
open Five Cross

/-- The square in cyclic order a,d,c,e, in the Euclidean plane. -/
def square : Five → ℂ
  | .a => -1 | .b => 0 | .c => 1 | .d => Complex.I | .e => -Complex.I

private theorem square_inj : Function.Injective square := by
  intro i j h
  have re := congrArg Complex.re h
  have im := congrArg Complex.im h
  cases i <;> cases j <;> norm_num [square] at *

def sideLength : Cross.Degree → ℝ
  | .arm => 1 | .cross => Real.sqrt 2 | .diameter => 2

theorem square_dist {x y : Five} (ne : x ≠ y) : dist (square x) (square y) = sideLength (degree x y) := by
  have pos (i) : 0 ≤ sideLength i := by cases i <;> simp [sideLength]
  apply (sq_eq_sq₀ dist_nonneg (pos _)).mp
  cases x <;> cases y <;> first | exact (ne rfl).elim |
    norm_num [square,degree,select,sideLength,dist_eq_norm,Complex.sq_norm,Complex.normSq_apply]

private def rankLength : Rank → ℝ
  | .smallGap => Real.sqrt 2 - 1 | .largeGap => 2 - Real.sqrt 2
  | .arm => 1 | .cross => Real.sqrt 2 | .diameter => 2

private theorem sqrt_bounds : 1 < Real.sqrt 2 ∧ Real.sqrt 2 < 3/2 := by
  have sq := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 2)
  constructor <;> nlinarith [Real.sqrt_nonneg 2]

private theorem rank_cmp (i j : Rank) : cmp (rankLength i) (rankLength j) = Strip.read i.row j.row := by
  obtain ⟨lo,hi⟩ := sqrt_bounds
  have gt {x y : ℝ} (h : y < x) : cmp x y = .gt := by simp [cmp,not_lt.mpr h.le,h.ne']
  cases i <;> cases j <;> first
    | exact cmp_eq.mpr rfl
    | exact cmp_lt.mpr (by dsimp [rankLength]; linarith)
    | exact gt (by dsimp [rankLength]; linarith)

theorem square_exists {P : Type} (p : P → Five) (inj : Function.Injective p) :
    Realizes (records p).stage (square ∘ p) := by
  have amount (s : Side P) : length (square ∘ p) s = sideLength (degree (p s.first) (p s.second)) :=
    square_dist (inj.ne s.distinct)
  have classify (i : Item (records p).sides) :
      ∃ r : Rank, measure (S := (records p).stage) (square ∘ p) i = rankLength r ∧ (records p).value i = r.row := by
    cases i with
    | side s =>
      rw [show measure (S := (records p).stage) (square ∘ p) (.side s : Item (records p).sides) = _ from amount s]
      change ∃ r : Rank, _ = rankLength r ∧ row (degree (p s.first) (p s.second)) = r.row
      cases degree (p s.first) (p s.second) with
      | arm => exact ⟨.arm,rfl,rfl⟩
      | cross => exact ⟨.cross,rfl,rfl⟩
      | diameter => exact ⟨.diameter,rfl,rfl⟩
    | gap g =>
      obtain ⟨s,t,h⟩ := g
      change ∃ r : Rank, |length _ t - length _ s| = rankLength r ∧
        Strip.gap (row (degree (p s.first) (p s.second))) (row (degree (p t.first) (p t.second))) = r.row
      rw [amount,amount]
      change Strip.read (row (degree (p s.first) (p s.second))) (row (degree (p t.first) (p t.second))) = .lt at h
      obtain ⟨lo,hi⟩ := sqrt_bounds
      cases hs : degree (p s.first) (p s.second) <;> cases ht : degree (p t.first) (p t.second) <;>
        rw [hs,ht] at h <;>
        first | separate_outcomes | (refine ⟨.smallGap,?_,rfl⟩; simp [sideLength,rankLength,abs_of_nonneg (by linarith : 0 ≤ Real.sqrt 2 - 1)]) |
          (refine ⟨.arm,?_,rfl⟩; norm_num [sideLength,rankLength]) |
          (refine ⟨.largeGap,?_,rfl⟩; simp [sideLength,rankLength,abs_of_nonneg (by linarith : 0 ≤ 2 - Real.sqrt 2)])
  refine ⟨square_inj.comp inj,?_⟩
  intro i j
  obtain ⟨x,mx,rx⟩ := classify i
  obtain ⟨y,my,ry⟩ := classify j
  change cmp _ _ = Strip.read ((records p).value i) ((records p).value j)
  rw [mx,my,rx,ry,rank_cmp]

variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- Any Euclidean realization of the choices, in any ambient dimension,
is similar on its five labels to the displayed square. -/
theorem square_unique {S : Stage P} {L : Labels Five P} (h : CrossChoices S L)
    {f : P → V} (r : Realizes S f) : Equivalent square (f ∘ L.point) := by
  let u := length f L.ab
  have pos : 0 < u := dist_pos.mpr (r.injective.ne L.ab.distinct)
  have base := r.between h.base.toBetween
  have legs := cmp_eq.mp ((r.sides _ _).trans h.base.equalParts)
  have arm := cmp_eq.mp ((r.sides _ _).trans h.firstArm)
  have diam := cmp_eq.mp ((r.sides _ _).trans h.diameter)
  have other := cmp_eq.mp ((r.sides _ _).trans h.otherArm)
  have bal := cmp_eq.mp ((r.sides _ _).trans h.balanced)
  have bal' := cmp_eq.mp ((r.sides _ _).trans h.otherBalanced)
  have equal := cmp_eq.mp ((r.sides _ _).trans h.equalCross)
  let F := f ∘ L.point
  change dist (F a) (F b) + dist (F b) (F c) = dist (F a) (F c) at base
  change dist (F a) (F b) = dist (F b) (F c) at legs
  change dist (F b) (F d) = dist (F a) (F b) at arm
  change dist (F d) (F e) = dist (F a) (F c) at diam
  change dist (F b) (F e) = dist (F b) (F d) at other
  change dist (F a) (F d) = dist (F c) (F d) at bal
  change dist (F a) (F e) = dist (F c) (F e) at bal'
  change dist (F c) (F e) = dist (F a) (F d) at equal
  have ab : dist (F a) (F b) = u := rfl
  have ac : dist (F a) (F c) = 2*u := by linarith
  have m := r.mid h.base
  change F b = midpoint ℝ (F a) (F c) at m
  have med := midpoint_sq (F a) (F c) (F d)
  rw [← m,arm,ab,ac,← bal] at med
  have cross : dist (F a) (F d) = u * Real.sqrt 2 := by
    apply (sq_eq_sq₀ dist_nonneg (mul_nonneg pos.le (Real.sqrt_nonneg _))).mp
    rw [mul_pow,Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 2)]; nlinarith only [med]
  apply equivalent_of_dist pos
  intro i j
  by_cases ij : i = j
  · subst j; simp
  rw [square_dist ij]
  change dist (F i) (F j) = u * sideLength (degree i j)
  have bc := legs.symm.trans ab
  have bd := arm.trans ab
  have be := other.trans bd
  have de := diam.trans ac
  have cd := bal.symm.trans cross
  have ce := equal.trans cross
  have ae := bal'.trans ce
  cases i <;> cases j <;> first | exact (ij rfl).elim |
    (simp only [degree,select,sideLength,mul_one]; first | assumption | linarith |
      (rw [dist_comm]; first | assumption | linarith))

/-- The two diagonals are perpendicular and the five marks span exactly a plane. -/
theorem square_dimension {S : Stage P} {L : Labels Five P} (h : CrossChoices S L)
    {f : P → V} (r : Realizes S f) :
    let F := f ∘ L.point
    inner ℝ (F e - F d) (F c - F a) = 0 ∧ Module.finrank ℝ (vectorSpan ℝ (Set.range F)) = 2 := by
  let F := f ∘ L.point
  let v := F c - F a
  let w := F e - F d
  have hd : dist (F a) (F d) = dist (F c) (F d) := cmp_eq.mp ((r.sides L.ad L.cd).trans h.balanced)
  have he : dist (F a) (F e) = dist (F c) (F e) := cmp_eq.mp ((r.sides L.ae L.ce).trans h.otherBalanced)
  have orth : inner ℝ w v = 0 := EuclideanGeometry.inner_vsub_vsub_of_dist_eq_of_dist_eq hd he
  refine ⟨orth,?_⟩
  let pair : Fin 2 → V := ![v,w]
  have independent : LinearIndependent ℝ pair := by
    apply linearIndependent_of_ne_zero_of_inner_eq_zero
    · intro i
      fin_cases i
      · exact sub_ne_zero.mpr (r.injective.ne L.ac.distinct.symm)
      · exact sub_ne_zero.mpr (r.injective.ne L.de.distinct.symm)
    · intro i j ne
      fin_cases i <;> fin_cases j <;> first
        | exact (ne rfl).elim
        | exact orth
        | exact (real_inner_comm _ _).trans orth
  have ma := r.mid h.base
  have me := r.mid h.shared_midpoint
  change F b = midpoint ℝ (F a) (F c) at ma
  change F b = midpoint ℝ (F d) (F e) at me
  let T := Submodule.span ℝ (Set.range pair)
  have hv : v ∈ T := Submodule.subset_span (Set.mem_range_self (f := pair) 0)
  have hw : w ∈ T := Submodule.subset_span (Set.mem_range_self (f := pair) 1)
  have eq : vectorSpan ℝ (Set.range F) = T := by
    apply le_antisymm
    · rw [vectorSpan_range_eq_span_range_vsub_right ℝ F b]
      apply Submodule.span_le.mpr
      rintro _ ⟨i,rfl⟩
      change F i - F b ∈ T
      cases i with
      | b => simp
      | a =>
        convert T.smul_mem (-1/2 : ℝ) hv using 1
        rw [ma]; dsimp [v]; simp only [midpoint_eq_smul_add,invOf_eq_inv]; module
      | c =>
        convert T.smul_mem (1/2 : ℝ) hv using 1
        rw [ma]; dsimp [v]; simp only [midpoint_eq_smul_add,invOf_eq_inv]; module
      | d =>
        convert T.smul_mem (-1/2 : ℝ) hw using 1
        rw [me]; dsimp [w]; simp only [midpoint_eq_smul_add,invOf_eq_inv]; module
      | e =>
        convert T.smul_mem (1/2 : ℝ) hw using 1
        rw [me]; dsimp [w]; simp only [midpoint_eq_smul_add,invOf_eq_inv]; module
    · apply Submodule.span_le.mpr
      rintro _ ⟨i,rfl⟩
      have diff (x y : Five) : F x - F y ∈ vectorSpan ℝ (Set.range F) :=
        vsub_mem_vectorSpan ℝ (Set.mem_range_self x) (Set.mem_range_self y)
      fin_cases i
      · exact diff c a
      · exact diff e d
  change Module.finrank ℝ (vectorSpan ℝ (Set.range F)) = 2
  rw [eq]
  simpa only [Fintype.card_fin] using finrank_span_eq_card independent

def namedFive : Labels Five Five := ⟨id, fun e => e⟩

theorem square_fixes_shape {S : Stage Five} (h : CrossChoices S namedFive) :
    FixesShape S square :=
  ⟨(square_exists id Function.injective_id).same_ranking (Cross.full_ordering h),
    fun _ _ _ _ r => square_unique h r⟩

/-- The fourth and fifth creations realize the square on their actual birth labels. -/
theorem created_square : FixesShape (records fifth).stage (square ∘ fifth) := by
  have inv (p) : labels.point (fifth p) = p := by
    repeat' first | rfl | cases ‹Option _› | cases ‹Empty›
  have inj : Function.Injective fifth := fun {i j} h =>
    (inv i).symm.trans ((congrArg labels.point h).trans (inv j))
  refine ⟨square_exists fifth inj,?_⟩
  intro W _ _ g r
  obtain ⟨k,pos,φ,hm,hd⟩ := square_unique choices r
  apply equivalent_of_dist pos
  intro i j
  have same (p q : Five) := hd
    ⟨square p,⟨.mark p,rfl⟩⟩ ⟨square q,⟨.mark q,rfl⟩⟩
  have eq := same (fifth i) (fifth j)
  rw [hm,hm] at eq
  change dist (g (labels.point (fifth i))) (g (labels.point (fifth j))) = _ at eq
  simpa only [Function.comp_apply,inv] using eq

end ScaleneSpace.External
