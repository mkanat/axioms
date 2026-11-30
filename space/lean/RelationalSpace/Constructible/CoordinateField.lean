import RelationalSpace.Constructible.PlaneConstructions

/-! The coordinate field of §4.2, in the ordered equilateral frame. Coordinate
operations in this file interpret finite line and circle constructions. -/
namespace RelationalSpace.Intersections
open QuadraticTower

abbrev axisField {S : Set (Pair ℝ)} (closed : Closed S) (origin : (0,0) ∈ S) (unit : (1,0) ∈ S) :=
  parameterField closed origin unit (by norm_num : ((0,0) : Pair ℝ) ≠ (1,0))

private theorem on_axis {S : Set (Pair ℝ)} (closed : Closed S) (origin : (0,0) ∈ S) (unit : (1,0) ∈ S) (t : ℝ) :
    t ∈ axisField closed origin unit ↔ (t,0) ∈ S := by
  change directedPoint (0,0) (1,0) t ∈ S ↔ _
  simp [directedPoint,along,diff]

theorem coordinates_iff {S : Set (Pair ℝ)} (closed : Closed S) (origin : (0,0) ∈ S)
    (unit : (1,0) ∈ S) (third : (0,1) ∈ S) (p : Pair ℝ) :
    p ∈ S ↔ p.1 ∈ axisField closed origin unit ∧ p.2 ∈ axisField closed origin unit := by
  have vertical (t : ℝ) : (0,t) ∈ S ↔ (t,0) ∈ S := by
    constructor <;> intro h
    · have pos : directedPoint (0,0) (0,1) t ∈ S := by simpa [directedPoint,along,diff] using h
      simpa [directedPoint,along,diff] using homothety_mem closed origin third unit (by norm_num) t pos
    · have pos : directedPoint (0,0) (1,0) t ∈ S := by simpa [directedPoint,along,diff] using h
      simpa [directedPoint,along,diff] using homothety_mem closed origin unit third (by norm_num) t pos
  rw [on_axis,on_axis,← vertical p.2]
  constructor
  · intro hp
    have up := translate_mem closed origin third hp
    have right := translate_mem closed origin unit hp
    change along p (diff (0,1) (0,0)) 1 ∈ S at up
    change along p (diff (1,0) (0,0)) 1 ∈ S at right
    constructor
    · apply closed (.line (0,0) (1,0)) (.line p (along p (diff (0,1) (0,0)) 1)) ⟨origin,unit⟩ ⟨hp,up⟩
      all_goals simp [Admissible,Nondegenerate,Incident,det,diff,along,Prod.ext_iff]
    · apply closed (.line (0,0) (0,1)) (.line p (along p (diff (1,0) (0,0)) 1)) ⟨origin,third⟩ ⟨hp,right⟩
      all_goals simp [Admissible,Nondegenerate,Incident,det,diff,along,Prod.ext_iff]
  · rintro ⟨h₁,h₂⟩
    simpa [along,diff] using translate_mem closed origin h₁ h₂

def SqrtClosed (K : Subfield ℝ) : Prop := ∀ t ∈ K, 0 ≤ t → Real.sqrt t ∈ K

/-- On the perpendicular through the origin, intersect the circle with
diameter from minus one to three times the given scalar. The opposite first
coordinate of its upper intersection is the desired square root. -/
theorem axisField_sqrtClosed {S : Set (Pair ℝ)} (closed : Closed S) (origin : (0,0) ∈ S)
    (unit : (1,0) ∈ S) (third : (0,1) ∈ S) : SqrtClosed (axisField closed origin unit) := by
  let K := axisField closed origin unit
  intro t ht hpos
  let m := (3*t-1)/2
  have mk : m ∈ K := K.div_mem (K.sub_mem (K.mul_mem (natCast_mem K 3) ht) K.one_mem) (natCast_mem K 2)
  have atPoint (x y : ℝ) (hx : x ∈ K) (hy : y ∈ K) : (x,y) ∈ S :=
    (coordinates_iff closed origin unit third _).mpr ⟨hx,hy⟩
  have endPoint := atPoint (-1) 0 (K.neg_mem K.one_mem) K.zero_mem
  have center := atPoint m 0 mk K.zero_mem
  have mark := atPoint (-1) 2 (K.neg_mem K.one_mem) (natCast_mem K 2)
  let z : Pair ℝ := (-Real.sqrt t,2*Real.sqrt t)
  have radius : ((m,0) : Pair ℝ) ≠ (-1,0) := fun eq => by
    have h := congrArg Prod.fst eq
    dsimp [m] at h
    linarith
  have held : z ∈ S := by
    apply closed (.line (0,0) (-1,2)) (.circle (m,0) (m,0) (-1,0)) ⟨origin,mark⟩ ⟨center,center,endPoint⟩
      ⟨by norm_num [Nondegenerate],radius,trivial⟩
    · dsimp [z,Incident,det,diff]; ring
    · dsimp [z,Incident,distanceSq,form,diff,m]
      linear_combination 3 * Real.sq_sqrt hpos
  have first := ((coordinates_iff closed origin unit third z).mp held).1
  exact neg_neg (Real.sqrt t) ▸ K.neg_mem first

private noncomputable def subfieldOps (K : Subfield ℝ) : Arithmetic K :=
  ⟨0,1,(· + ·),Neg.neg,(· * ·),Inv.inv,fun p => decide (0 < p.val)⟩

private noncomputable def subfieldValues (K : Subfield ℝ) : Interpretation (subfieldOps K) where
  val := Subtype.val
  zero := rfl
  one := rfl
  add _ _ := rfl
  neg _ := rfl
  mul _ _ := rfl
  inv _ := rfl
  pos _ := decide_eq_true_iff

/-- The existing intersection solver supplies the converse. With inputs in a
square-root-closed subfield every returned coordinate belongs to that field. -/
theorem field_plane_closed (K : Subfield ℝ) (roots : SqrtClosed K) : Closed (Set.prod (K : Set ℝ) K) := by
  let I := subfieldValues K
  have liftLocus (l : Locus (Pair ℝ)) (h : Supported (Set.prod (K : Set ℝ) K) l) :
      ∃ k : Locus (Pair K), k.map (coords I) = l := by
    let lift (x : Pair ℝ) (h : x ∈ Set.prod (K : Set ℝ) K) : Pair K := (⟨x.1,h.1⟩,⟨x.2,h.2⟩)
    cases l with
    | line a b => exact ⟨.line (lift a h.1) (lift b h.2),rfl⟩
    | circle o a b => exact ⟨.circle (lift o h.1) (lift a h.2.1) (lift b h.2.2),rfl⟩
  intro l k hl hk ok x hitL hitK
  obtain ⟨l',rfl⟩ := liftLocus l hl
  obtain ⟨k',rfl⟩ := liftLocus k hk
  obtain ⟨out,ran⟩ := (candidates_available I l' k').mpr ok
  obtain ⟨pos,allHits⟩ := candidates_spec I l' k' out ran
  obtain ⟨p,_,rfl⟩ := List.mem_map.mp ((allHits x).mp ⟨hitL,hitK⟩)
  have inside (z : K × K) : (adjoinValues out.radicand I pos).val z ∈ K :=
    K.add_mem z.1.property (K.mul_mem z.2.property (roots _ out.radicand.property pos.le))
  exact ⟨inside p.1,inside p.2⟩

/-- With any designated setup outputs in the ordered seed frame, the generated
plane is the square of the least Euclidean subfield containing their coordinates. -/
theorem generated_coordinate_field (setup : Set (Pair ℝ)) :
    ∃ K : Subfield ℝ, SqrtClosed K ∧ generated (Frame.seed.domain ∪ setup) = Set.prod (K : Set ℝ) K ∧
      ∀ F : Subfield ℝ, SqrtClosed F → setup ⊆ Set.prod (F : Set ℝ) F → K ≤ F := by
  let S := generated (Frame.seed.domain ∪ setup)
  have start : Frame.seed.domain ⊆ S := fun _ h _ initial _ => initial (Or.inl h)
  rw [Frame.seed_domain] at start
  have o := start (by simp : ((0,0) : Pair ℝ) ∈ _)
  have u := start (by simp : ((1,0) : Pair ℝ) ∈ _)
  have v := start (by simp : ((0,1) : Pair ℝ) ∈ _)
  let K := axisField (generated_closed _) o u
  refine ⟨K,axisField_sqrtClosed _ _ _ v,Set.ext (coordinates_iff _ _ _ v),?_⟩
  intro F roots contains x hx
  have seed : Frame.seed.domain ⊆ Set.prod (F : Set ℝ) F := by
    rw [Frame.seed_domain]
    rintro p (rfl | rfl | rfl)
    exacts [⟨F.zero_mem,F.zero_mem⟩,⟨F.one_mem,F.zero_mem⟩,⟨F.zero_mem,F.one_mem⟩]
  exact (((on_axis _ _ _ x).mp hx) _ (Set.union_subset seed contains) (field_plane_closed F roots)).1

end RelationalSpace.Intersections
