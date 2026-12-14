import ScaleneSpace
import Mathlib.Analysis.InnerProductSpace.Convex
import Mathlib.Analysis.Convex.StrictConvexBetween
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Module
import Mathlib.Tactic.Ring
import Mathlib.Tactic.NormNum

/-! External interpretation only. The field and inner product belong to the
target of a realization. No construction in ScaleneSpace imports this package. -/

noncomputable section
namespace ScaleneSpace.External
open scoped RealInnerProductSpace

variable {P : Type} {S : Stage P}
variable {V W : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  [NormedAddCommGroup W] [InnerProductSpace ℝ W]

def length [Dist X] (f : P → X) (s : Side P) := dist (f s.first) (f s.second)

def measure [Dist X] (f : P → X) : Item S.toSides → ℝ
  | .side s => length f s
  | .gap g => |length f g.high - length f g.low|

def cmp (x y : ℝ) : Ordering := if x < y then .lt else if x = y then .eq else .gt

@[simp] theorem cmp_lt {x y : ℝ} : cmp x y = .lt ↔ x < y := by
  unfold cmp; split <;> simp_all
  split <;> simp_all

@[simp] theorem cmp_eq {x y : ℝ} : cmp x y = .eq ↔ x = y := by
  unfold cmp; split <;> simp_all [ne_of_lt]

structure Realizes (S : Stage P) [Dist X] (f : P → X) : Prop where
  injective : Function.Injective f
  ranks : ∀ i j : Item S.toSides, cmp (measure f i) (measure f j) = S.ranks.read i j

theorem Realizes.sides [Dist X] {f : P → X} (r : Realizes S f) (s t : Side P) :
    cmp (length f s) (length f t) = S.read s t :=
  (r.ranks (.side s) (.side t)).trans (S.sideRank s t)

theorem Realizes.restrict [Dist X] {f : Q → X} {T : Stage Q} (r : Realizes T f)
    {i : P → Q} {inj : Function.Injective i} (pres : Preservation S T i (fun h => inj h)) :
    Realizes S (f ∘ i) := by
  refine ⟨r.injective.comp inj,?_⟩
  intro x y
  refine Eq.trans ?_ (pres.items x y)
  let lift : Item S.toSides → Item T.toSides
    | .side e => .side (e.map i (fun h => inj h))
    | .gap g => .gap ⟨_,_,(pres.sides g.low g.high).trans g.ordered⟩
  have hr := r.ranks (lift x) (lift y)
  cases x <;> cases y <;> exact hr

omit [InnerProductSpace ℝ V] in
theorem Realizes.between {f : P → V} (r : Realizes S f) {x y z} (h : Between S x y z) :
    dist (f x) (f y) + dist (f y) (f z) = dist (f x) (f z) := by
  have lt := cmp_lt.mp ((r.sides _ _).trans h.shorter)
  have eq := cmp_eq.mp ((r.ranks _ _).trans h.fills)
  change dist (f x) (f y) < dist (f x) (f z) at lt
  change |dist (f x) (f z) - dist (f x) (f y)| = dist (f y) (f z) at eq
  rw [abs_of_pos (sub_pos.mpr lt)] at eq; linarith

theorem Realizes.mid {f : P → V} (r : Realizes S f) {x y z} (h : Midpoint S x y z) :
    f y = midpoint ℝ (f x) (f z) := by
  have eq := cmp_eq.mp ((r.sides _ _).trans h.equalParts)
  change dist (f x) (f y) = dist (f y) (f z) at eq
  have bt := r.between h.toBetween
  apply eq_midpoint_of_dist_eq_half <;> linarith

/-- The squared distance of an affine combination from a third point. -/
theorem affine_dist_sq (t : ℝ) (x y z : V) :
    dist ((1-t) • x + t • y) z ^ 2 =
      (1-t) * dist x z ^ 2 + t * dist y z ^ 2 - t*(1-t)*dist x y ^ 2 := by
  simp only [dist_eq_norm, ← real_inner_self_eq_norm_sq, inner_sub_left, inner_sub_right,
    inner_add_left, inner_add_right, real_inner_smul_left, real_inner_smul_right]
  rw [real_inner_comm y x,real_inner_comm z x,real_inner_comm z y]
  ring

/-- Points of the affine span are exactly the finite affine expressions in the marks.
Arbitrary real coefficients here include continuations beyond an endpoint. -/
inductive AffineWord (P : Type)
  | mark (p : P)
  | mix (t : ℝ) (x y : AffineWord P)

def AffineWord.eval (f : P → V) : AffineWord P → V
  | .mark p => f p
  | .mix t x y => (1-t) • x.eval f + t • y.eval f

def Span (f : P → V) := Set.range (AffineWord.eval f)

theorem span_eq_affineSpan (f : P → V) : Span f = (affineSpan ℝ (Set.range f) : Set V) := by
  apply Set.Subset.antisymm
  · rintro _ ⟨x,rfl⟩
    change x.eval f ∈ affineSpan ℝ (Set.range f)
    induction x with
    | mark p => exact subset_affineSpan ℝ _ ⟨p,rfl⟩
    | mix t x y hx hy =>
      simpa only [AffineMap.lineMap_apply_module,AffineWord.eval] using AffineMap.lineMap_mem t hx hy
  · intro x hx
    refine affineSpan_induction (p := fun y => y ∈ Span f) hx ?_ ?_
    · rintro _ ⟨p,rfl⟩; exact ⟨.mark p,rfl⟩
    · rintro t _ _ _ ⟨u,rfl⟩ ⟨v,rfl⟩ ⟨w,rfl⟩
      refine ⟨.mix 2 v (.mix (1/2) w (.mix t v u)),?_⟩
      change (1-(2:ℝ)) • _ + (2:ℝ) • ((1-1/2:ℝ) • _ + (1/2:ℝ) • ((1-t) • _ + t • _)) =
        t • (u.eval f - v.eval f) + w.eval f
      module

/-- A bijection of the spans matching each mark and multiplying all distances
by one positive scalar. This includes every rigid motion after uniform rescaling. -/
def Equivalent (f : P → V) (g : P → W) : Prop :=
  ∃ k : ℝ, 0 < k ∧ ∃ φ : Span f ≃ Span g,
    (∀ p, φ ⟨f p, .intro (.mark p) rfl⟩ = ⟨g p, .intro (.mark p) rfl⟩) ∧
    ∀ x y, dist (φ x).val (φ y).val = k * dist x.val y.val

/-- One representative exists, and every realization is equivalent to it. -/
def FixesShape (S : Stage P) (f : P → V) : Prop :=
  Realizes S f ∧ ∀ (W : Type) [NormedAddCommGroup W] [InnerProductSpace ℝ W]
    (g : P → W), Realizes S g → Equivalent f g

/-- Replacing a stage with the identical ranking on the same labels preserves
every realization, including comparisons involving gaps. -/
theorem Realizes.same_ranking [Dist X] {S T : Stage P} {f : P → X}
    (r : Realizes S f) (h : Preservation S T id (fun e => e)) : Realizes T f := by
  refine ⟨r.injective,?_⟩
  let old : Item T.toSides → Item S.toSides
    | .side e => .side e
    | .gap g => .gap ⟨g.low,g.high,(h.sides g.low g.high).symm.trans g.ordered⟩
  intro i j
  have hr := (r.ranks (old i) (old j)).trans (h.items (old i) (old j)).symm
  cases i <;> cases j <;> exact hr

theorem equivalent_of_dist {f : P → V} {g : P → W} {k : ℝ} (pos : 0 < k)
    (marks : ∀ i j, dist (g i) (g j) = k * dist (f i) (f j)) : Equivalent f g := by
  let Same (x y : AffineWord P) := dist (x.eval g) (y.eval g) ^ 2 = k^2 * dist (x.eval f) (y.eval f) ^ 2
  have flip {x y} (h : Same x y) : Same y x := by
    dsimp [Same] at *; simpa only [dist_comm (y.eval _) (x.eval _)] using h
  have mix {x y z} (t : ℝ) (xz : Same x z) (yz : Same y z) (xy : Same x y) :
      Same (.mix t x y) z := by
    dsimp only [Same,AffineWord.eval] at *
    rw [affine_dist_sq,affine_dist_sq,xz,yz,xy]; ring
  let rec allSq (x y : AffineWord P) : Same x y := by
    cases x with
    | mix t i j => exact mix t (allSq i y) (allSq j y) (allSq i j)
    | mark p =>
      cases y with
      | mark q =>
        change dist (g p) (g q)^2 = k^2 * dist (f p) (f q)^2
        rw [marks,mul_pow]
      | mix t i j => exact flip (mix t (allSq i (.mark p)) (allSq j (.mark p)) (allSq i j))
    termination_by sizeOf x + sizeOf y
    decreasing_by
      all_goals simp_wf
      all_goals omega
  have distWord (x y : AffineWord P) : dist (x.eval g) (y.eval g) = k * dist (x.eval f) (y.eval f) := by
    have h := allSq x y
    dsimp only [Same] at h
    apply (sq_eq_sq₀ dist_nonneg (mul_nonneg pos.le dist_nonneg)).mp
    rwa [mul_pow]
  choose word hw using fun x : Span f => x.property
  let F (x : Span f) : Span g := ⟨(word x).eval g, ⟨word x,rfl⟩⟩
  have mapDist (x y : Span f) : dist (F x).val (F y).val = k * dist x.val y.val := by
    simpa only [F,hw] using distWord (word x) (word y)
  have onWord (x : AffineWord P) : F ⟨x.eval f,⟨x,rfl⟩⟩ = ⟨x.eval g,⟨x,rfl⟩⟩ := by
    apply Subtype.ext
    apply dist_eq_zero.mp
    rw [show (F _).val = (word _).eval g from rfl,distWord,hw,dist_self,mul_zero]
  refine ⟨k,pos,Equiv.ofBijective F ⟨?_,?_⟩,fun p => onWord (.mark p),mapDist⟩
  · intro x y h
    have e := mapDist x y
    rw [h,dist_self] at e
    exact Subtype.ext (dist_eq_zero.mp ((mul_eq_zero.mp e.symm).resolve_left pos.ne'))
  · rintro ⟨_,x,rfl⟩
    exact ⟨_,onWord x⟩

end ScaleneSpace.External
