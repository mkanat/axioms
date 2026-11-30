import RelationalCrypto.Observer.Fold
import RelationalSpace.Constructible.CoordinateField

open RelationalSpace

namespace RelationalCrypto.Fold
open Intersections QuadraticTower

def side (a b x : Pair ℝ) := distanceSq x b - distanceSq x a

noncomputable def mirror (a b x : Pair ℝ) :=
  along x (diff b a) (side a b x / distanceSq a b)

noncomputable def fold (a b x : Pair ℝ) := if side a b x < 0 then mirror a b x else x

private theorem base_pos {a b : Pair ℝ} (ne : a ≠ b) : 0 < distanceSq a b := dir_pos ne.symm

private theorem distance_change {a b : Pair ℝ} (ne : a ≠ b) (x p : Pair ℝ) :
    distanceSq (mirror a b x) p - distanceSq x p = (side a b x / distanceSq a b) * side a b p := by
  have expand (t : ℝ) : distanceSq (along x (diff b a) t) p - distanceSq x p =
      t*(side a b p - side a b x) + t^2*distanceSq a b := by
    dsimp [distanceSq,form,diff,along,side]; ring
  rw [mirror,expand]; field_simp [(base_pos ne).ne']; ring

private theorem distance_swap (x y : Pair ℝ) : distanceSq x y = distanceSq y x := by
  dsimp [distanceSq,form,diff]; ring

theorem reflected_swaps {a b : Pair ℝ} (ne : a ≠ b) (x : Pair ℝ) :
    distanceSq (mirror a b x) a = distanceSq x b ∧ distanceSq (mirror a b x) b = distanceSq x a := by
  have atA := distance_change ne x a
  have atB := distance_change ne x b
  have aa : side a b a = distanceSq a b := by simp [side,distanceSq,form,diff]
  have bb : side a b b = -distanceSq a b := by rw [side,distance_swap b a]; simp [distanceSq,diff,form]
  rw [aa,div_mul_cancel₀ _ (base_pos ne).ne'] at atA
  rw [bb,mul_neg,div_mul_cancel₀ _ (base_pos ne).ne'] at atB
  unfold side at atA atB
  constructor <;> linarith

theorem side_mirror {a b : Pair ℝ} (ne : a ≠ b) (x : Pair ℝ) : side a b (mirror a b x) = - side a b x := by
  obtain ⟨left,right⟩ := reflected_swaps ne x
  simp [side,right,left]

theorem twice {a b : Pair ℝ} (ne : a ≠ b) (x : Pair ℝ) : mirror a b (mirror a b x) = x := by
  change along (mirror a b x) (diff b a) (side a b (mirror a b x) / distanceSq a b) = x
  rw [side_mirror ne]
  ext <;> dsimp [mirror,along] <;> ring

theorem mirror_fixed {a b : Pair ℝ} (ne : a ≠ b) (x : Pair ℝ) : mirror a b x = x ↔ side a b x = 0 := by
  constructor
  · intro same; have swap := side_mirror ne x; rw [same] at swap; linarith
  · intro on; simp [mirror,on,along]

/-- The dividing line is also the perpendicular bisector of each off-crease
point and its reflection, as required by the geometric definition. -/
theorem bisects_reflection {a b x : Pair ℝ} (ne : a ≠ b) (off : side a b x ≠ 0) (p : Pair ℝ) :
    distanceSq p x = distanceSq p (mirror a b x) ↔ side a b p = 0 := by
  have change := distance_change ne x p
  rw [distance_swap p x, distance_swap p (mirror a b x)]
  constructor
  · intro same; rw [← same,sub_self] at change
    exact (mul_eq_zero.mp change.symm).resolve_left (div_ne_zero off (base_pos ne).ne')
  · intro on; rw [on,mul_zero] at change
    exact (sub_eq_zero.mp change).symm

theorem result_side {a b : Pair ℝ} (ne : a ≠ b) (x : Pair ℝ) : 0 ≤ side a b (fold a b x) := by
  unfold fold
  split <;> first | (rw [side_mirror ne]; linarith) | linarith

/-- This single characterization handles the discarded side, the crease,
and the two preimages over each interior output. -/
theorem preimages {a b : Pair ℝ} (ne : a ≠ b) (x y : Pair ℝ) :
    fold a b x = y ↔ 0 ≤ side a b y ∧ (x = y ∨ x = mirror a b y) := by
  constructor
  · rintro rfl
    refine ⟨result_side ne x,?_⟩
    unfold fold
    split
    · exact Or.inr (twice ne x).symm
    · exact Or.inl rfl
  · rintro ⟨hy,rfl | rfl⟩
    · simp [fold,not_lt.mpr hy]
    · rw [fold,side_mirror ne]
      by_cases positive : 0 < side a b y
      · rw [ite_eq_left (by linarith),twice ne]
      · rw [ite_eq_right (by linarith), (mirror_fixed ne y).mpr (by linarith)]

/-- Every constructed dividing line has a pair of equilateral tips that
represent its two sides. Both tips belong to the intersection closure. -/
theorem every_line {a b x : Pair ℝ} :
    Incident (.line a b) x ↔ side (firstTip a b) (secondTip a b) x = 0 := by
  change det (diff x a) (diff b a) = 0 ↔ _
  have identity : side (firstTip a b) (secondTip a b) x = -3 * det (diff x a) (diff b a) := by
    dsimp [side,firstTip,secondTip,det,form,distanceSq,diff]; ring
  rw [identity]; constructor <;> intro eq <;> linarith

/-- Both branches of the inverse lie in the constructed domain. This also
applies when the inverting observer has never previously placed the other point. -/
theorem mirror_mem {S : Set (Pair ℝ)} (closed : Closed S) {a b x : Pair ℝ}
    (ha : a ∈ S) (hb : b ∈ S) (hx : x ∈ S) (ne : a ≠ b) : mirror a b x ∈ S := by
  by_cases crease : side a b x = 0
  · rwa [(mirror_fixed ne x).mpr crease]
  let p := firstTip a b
  let q := secondTip a b
  obtain ⟨hp,hq⟩ := tips_mem closed ha hb ne
  have pp : side a b p = 0 := by dsimp [p,side,firstTip,distanceSq,form,diff]; ring
  have qq : side a b q = 0 := by dsimp [q,side,secondTip,distanceSq,form,diff]; ring
  have pq : p ≠ q := by
    intro eq
    have detPos := tip_off_line ne
    have rev : det (diff b a) (diff p a) = -det (diff b a) (diff q a) := by
      dsimp [p,q,firstTip,secondTip,det,diff]; ring
    rw [← eq] at rev
    exact detPos (by change det (diff b a) (diff p a) = 0; linarith)
  have px : p ≠ x := fun eq => crease (eq ▸ pp)
  have qx : q ≠ x := fun eq => crease (eq ▸ qq)
  apply closed (.circle p p x) (.circle q q x) ⟨hp,hp,hx⟩ ⟨hq,hq,hx⟩ ⟨px,qx,Or.inl pq.symm⟩
  all_goals change distanceSq (mirror a b x) _ = distanceSq _ x
  · rw [distance_swap (mirror ..) p]; exact ((bisects_reflection ne crease p).mpr pp).symm
  · rw [distance_swap (mirror ..) q]; exact ((bisects_reflection ne crease q).mpr qq).symm

theorem fails_betweenness {S : Set (Pair ℝ)} (closed : Closed S) {a b : S} (ne : a ≠ b) :
    ∃ mid : S, (domainComparison S).Between a mid b ∧
      fold a b a = a.val ∧ fold a b mid = mid.val ∧ fold a b b = a.val ∧
      ¬ (domainComparison S).Between a mid a := by
  let m : S := ⟨_,midpoint_mem closed a.property b.property⟩
  have middle := ((domain_midpoint_iff closed a b m).mpr (midpoint_interpretation a b))
  have ab := base_pos (Subtype.coe_ne_coe.mpr ne)
  have fa : side a b a = distanceSq a b := by simp [side,distanceSq,form,diff]
  have fb : side a b b = -distanceSq a b := by rw [side,distance_swap b.val a.val]; simp [distanceSq,form,diff]
  have fm : side a b m = 0 := by dsimp [m,side,directedPoint,along,diff,distanceSq,form]; ring
  have foldB : fold a b b = a.val := by
    rw [fold, ite_eq_left (show side a b b < 0 by linarith),mirror,fb,neg_div,div_self ab.ne']
    ext <;> dsimp [along,diff] <;> ring
  refine ⟨m,middle.1,by simp [fold,fa,not_lt.mpr ab.le],by simp [fold,fm],foldB,?_⟩
  intro between
  have atA := (domainComparison S).between_self.mp between
  have tie := middle.2
  rw [atA] at tie
  exact ne ((domainComparison S).congruent_diagonal_iff.mp ((domainComparison S).congruent_equivalence.symm tie))

/-- List all preimages of a chain by examining its last fold first. -/
noncomputable def branches (a b y : Pair ℝ) : List (Pair ℝ) :=
  if side a b y < 0 then [] else if side a b y = 0 then [y] else [y,mirror a b y]

theorem branches_spec {a b : Pair ℝ} (ne : a ≠ b) (x y : Pair ℝ) :
    x ∈ branches a b y ↔ fold a b x = y := by
  rw [preimages ne]
  unfold branches
  split
  next neg => simp [not_le.mpr neg]
  next nonneg =>
    split
    next eq => simp [eq,(mirror_fixed ne y).mpr eq]
    next => simp [le_of_not_gt nonneg]

noncomputable def unfoldChain : List (Pair ℝ × Pair ℝ) → Pair ℝ → List (Pair ℝ)
  | [], y => [y]
  | (a,b) :: earlier,y => (branches a b y).flatMap (unfoldChain earlier)

theorem unfoldChain_spec (chain : List (Pair ℝ × Pair ℝ)) (valid : ∀ t ∈ chain, t.1 ≠ t.2) (x y : Pair ℝ) :
    x ∈ unfoldChain chain y ↔ chain.foldr (fun t p => fold t.1 t.2 p) x = y := by
  induction chain generalizing y with
  | nil => simp [unfoldChain]
  | cons t earlier ih =>
    simp only [unfoldChain,List.mem_flatMap,List.foldr_cons]
    simp [branches_spec (valid t List.mem_cons_self),ih (fun t ht => valid t (List.mem_cons_of_mem _ ht))]

theorem unfoldChain_bound (chain : List (Pair ℝ × Pair ℝ)) (y : Pair ℝ) :
    (unfoldChain chain y).length ≤ 2^chain.length := by
  induction chain generalizing y with
  | nil => simp [unfoldChain]
  | cons t earlier ih =>
    simp only [unfoldChain,branches,List.length_cons,pow_succ]
    split
    · simp
    · split <;> simp <;> grind

theorem place_spec (s : Frame M) (a b x : s.Point) :
    let out := place s.ops s.catalog a b x
    let pos := coords s.interp ∘ out.stage.address
    Function.Injective pos ∧ (∀ p, pos (out.old p) = s.pos p) ∧ pos out.point = fold (s.pos a) (s.pos b) (s.pos x) := by
  have lt := less_iff s.interp s.catalog (x,b) (x,a)
  change _ ↔ distanceSq (s.pos x) (s.pos b) < distanceSq (s.pos x) (s.pos a) at lt
  let correct (out : Catalog.Placement s.catalog) :=
    let pos := coords s.interp ∘ out.stage.address
    Function.Injective pos ∧ (∀ p, pos (out.old p) = s.pos p) ∧
      pos out.point = fold (s.pos a) (s.pos b) (s.pos x)
  change correct (place s.ops s.catalog a b x)
  by_cases yes : less s.ops s.catalog (x,b) (x,a) = true
  · have run : place s.ops s.catalog a b x = s.catalog.insert (same s.ops)
        (reflected s.ops (s.catalog.address a) (s.catalog.address b) (s.catalog.address x)) :=
      ite_eq_left yes
    rw [run]
    have negative : side (s.pos a) (s.pos b) (s.pos x) < 0 := sub_neg.mpr (lt.mp yes)
    obtain ⟨valid,old,placed⟩ := Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) _ _ s.unique
    refine ⟨valid, old, placed.trans ?_⟩
    rw [fold,ite_eq_left negative]
    simp [reflected,mirror,coords_at,s.interp.mul,s.interp.inv,side,sub,s.interp.add,s.interp.neg,
      Frame.pos,Function.comp_apply,div_eq_mul_inv,sub_eq_add_neg]
  · have run : place s.ops s.catalog a b x = ⟨s.catalog,id,x⟩ := ite_eq_right yes
    rw [run]
    have nonnegative : ¬side (s.pos a) (s.pos b) (s.pos x) < 0 := fun h => yes (lt.mpr (sub_neg.mp h))
    exact ⟨s.unique,fun _ => rfl,by rw [fold,ite_eq_right nonnegative]; rfl⟩

end RelationalCrypto.Fold
