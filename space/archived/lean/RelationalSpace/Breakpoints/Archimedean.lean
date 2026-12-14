import RelationalSpace.Finite.SegmentCopies
import RelationalSpace.Constructible.IncidenceTestsModel

/-! Breakpoint 4. Finite congruent copies exceed any prescribed bound in the constructed frame. -/
namespace RelationalSpace.Intersections
open QuadraticTower
variable {C M : Type} {A : Arithmetic C} (I : Interpretation A)

private theorem along_add (p d : Pair ℝ) (s t : ℝ) :
    along (along p d s) d t = along p d (s+t) := by
  ext <;> dsimp [along] <;> ring

private theorem copyAddresses_spec (d p : Pair C) (marks : List M) :
    (copyAddresses A d p marks).map (coords I) =
      (List.range marks.length).map (fun n : ℕ => along (coords I p) (coords I d) ((n : ℝ)+1)) := by
  induction marks generalizing p with
  | nil => rfl
  | cons _ rest ih =>
    simp only [copyAddresses, List.map_cons, coords_at, I.one, ih, List.length_cons, List.range_succ_eq_map,
      List.map_map, List.cons.injEq]
    constructor
    · norm_num
    · apply List.map_congr_left
      intro n _
      simp [along_add, Nat.cast_succ, add_comm]

/-- The returned labels include each successive equimultiple of the given
segment, and old positions persist through all requested placements. -/
theorem Frame.copiesAlong_spec (s : Frame M) (a b : s.Point) (ms : List M) :
    let out := copiesAlong s.ops s.catalog a b ms
    let value := coords s.interp ∘ out.stage.address
    Function.Injective value ∧ (∀ p, value (out.old p) = s.pos p) ∧
    out.points.map value = (List.range ms.length).map (fun n : ℕ => directedPoint (s.pos a) (s.pos b) ((n : ℝ)+1)) := by
  obtain ⟨inj,old,created⟩ := Catalog.insertAll_spec (coords s.interp) _ (same_iff s.interp) s.catalog
    (copyAddresses s.ops (delta s.ops (s.catalog.address b) (s.catalog.address a)) (s.catalog.address a) ms) s.unique
  refine ⟨inj,old,created.trans ?_⟩
  simpa only [coords_delta, directedPoint, pos, Function.comp_apply] using
    copyAddresses_spec s.interp (delta s.ops (s.catalog.address b) (s.catalog.address a)) (s.catalog.address a) ms

noncomputable def Frame.segmentLength (s : Frame M) (p : s.Point × s.Point) := dist (euclidean (s.pos p.1)) (euclidean (s.pos p.2))

theorem Frame.copied_endpoint (s : Frame M) (a b : s.Point) (ms : List M) (mark : M) :
    let out := copiesAlong s.ops s.catalog a b (mark :: ms)
    ∃ p ∈ out.points, coords s.interp (out.stage.address p) = directedPoint (s.pos a) (s.pos b) (ms.length+1 : ℝ) := by
  let out := copiesAlong s.ops s.catalog a b (mark :: ms)
  have all := (s.copiesAlong_spec a b (mark :: ms)).2.2
  have last : ms.length ∈ List.range (mark :: ms).length := List.mem_range.mpr (Nat.lt_succ_self _)
  have hit := List.mem_map_of_mem (f := fun n : ℕ => directedPoint (s.pos a) (s.pos b) ((n:ℝ)+1)) last
  rw [← all] at hit
  exact List.mem_map.mp hit

/-- After the first transported segment is set on a ray, some finite mark
record carries the chain strictly past any specified distance. -/
theorem Frame.copies_exceed (s : Frame M) (a b : s.Point) (ab : a ≠ b) (r : ℝ) :
    ∃ ms : List M, let out := copiesAlong s.ops s.catalog a b ms
      ∃ p ∈ out.points, r < dist (euclidean (s.pos a)) (euclidean (coords s.interp (out.stage.address p))) := by
  have pos : 0 < s.segmentLength (a,b) := dist_pos.mpr (euclidean_injective.ne (fun e => ab (s.unique e)))
  obtain ⟨n,hn⟩ := exists_nat_gt (r / s.segmentLength (a,b))
  let ms := List.replicate n s.catalog.mark
  obtain ⟨p,mem,eq⟩ := s.copied_endpoint a b ms s.catalog.mark
  refine ⟨s.catalog.mark :: ms,p,mem,?_⟩
  rw [eq,euclidean_directed,dist_left_lineMap,Real.norm_eq_abs,abs_of_nonneg (by positivity)]
  change r < (ms.length+1 : ℝ) * s.segmentLength (a,b)
  simp only [ms, List.length_replicate]
  linarith only [(div_lt_iff₀ pos).mp hn,pos]

end RelationalSpace.Intersections
