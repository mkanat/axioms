import RelationalSpace.Constructible.PlaneConstructions

namespace RelationalSpace.Intersections
variable {S : Set (Pair ℝ)}

private def orient (a b c : Pair ℝ) := det (diff b a) (diff c a)

private def weighted (a b c : Pair ℝ) (i j k : ℝ) : Pair ℝ :=
  (i*a.1 + j*b.1 + k*c.1, i*a.2 + j*b.2 + k*c.2)

private theorem weighted_cycle (a b c : Pair ℝ) (i j k : ℝ) :
    weighted a b c i j k = weighted b c a j k i := by ext <;> dsimp [weighted] <;> ring

private theorem orient_cycle (a b c : Pair ℝ) : orient a b c = orient b c a := by
  dsimp [orient,det,diff]; ring

private theorem weights (a b c x : Pair ℝ) (independent : orient a b c ≠ 0) :
    ∃ i j k : ℝ, i+j+k = 1 ∧ x = weighted a b c i j k := by
  let j := det (diff x a) (diff c a) / orient a b c
  let k := det (diff b a) (diff x a) / orient a b c
  refine ⟨1-j-k,j,k,by ring,?_⟩
  ext <;> dsimp [j,k,weighted] <;> field_simp [independent] <;> dsimp [orient,det,diff] <;> ring

private def sameSide (a b : ℝ) := (0 ≤ a ∧ 0 ≤ b ∧ 0 < a+b) ∨ (a ≤ 0 ∧ b ≤ 0 ∧ a+b < 0)

private theorem two_weights {i j k : ℝ} (sum : i+j+k = 1) : sameSide j k ∨ sameSide k i ∨ sameSide i j := by
  unfold sameSide
  grind (splits := 18)

/-- The line through a vertex and a point on the opposite closed side
contains the specified point. Its defining points must be distinct. -/
def OnSideLine (x v p q : S) :=
  ∃ y : S, (domainComparison S).Between p y q ∧ v ≠ y ∧ x ∈ domainLine v y

private theorem side_line (closed : Closed S) {a b c x : S} {i j k : ℝ}
    (abc : orient a b c ≠ 0) (sum : i+j+k = 1) (pos : x.val = weighted a b c i j k)
    (signs : sameSide j k) : OnSideLine x a b c := by
  let t := j+k
  have ht : t ≠ 0 := signs.elim (fun h => h.2.2.ne') (fun h => h.2.2.ne)
  have fraction : k/t ∈ Set.Icc (0:ℝ) 1 := by
    rcases signs with ⟨hj,hk,h⟩ | ⟨hj,hk,h⟩
    · exact ⟨div_nonneg hk h.le,(div_le_one h).mpr (by linarith)⟩
    · exact ⟨div_nonneg_of_nonpos hk h.le,(div_le_one_of_neg h).mpr (by linarith)⟩
  let y := directedPoint b c (k/t)
  have wi : i = 1-(j+k) := by linarith
  have atX : x.val = directedPoint a y t := by
    rw [pos,wi]
    ext <;> dsimp [weighted,y,directedPoint,along,diff] <;> field_simp [ht] <;> dsimp [t] <;> ring
  have cross : det (diff x a) (diff c b) ≠ 0 := by
    have id : det (diff x a) (diff c b) = t * orient a b c := by
      rw [pos,wi]; dsimp [weighted,t,orient,det,diff]; ring
    exact id.trans_ne (mul_ne_zero ht abc)
  have ax : a.val ≠ x.val := fun h => cross (by rw [h]; simp [det,diff])
  have bc : b.val ≠ c.val := fun h => cross (by rw [h]; simp [det,diff])
  have ay : a.val ≠ y := fun h => ax (by simpa [← h,directedPoint,along,diff] using atX.symm)
  have hy : y ∈ S := by
    apply closed (.line a x) (.line b c) ⟨a.property,x.property⟩ ⟨b.property,c.property⟩ ⟨ax,bc,Or.inl cross⟩
    · change det (diff y a) (diff x a) = 0
      rw [atX]; dsimp [directedPoint,along,det,diff]; ring
    · dsimp [y,Incident,det,directedPoint,diff,along]; ring
  let Y : S := ⟨y,hy⟩
  have ne : a ≠ Y := fun h => ay (congrArg Subtype.val h)
  refine ⟨Y,(domain_between_iff closed ..).mpr ⟨k/t,fraction,(euclidean_directed b c _).symm⟩,ne,
    (domainLine_iff_incident closed ne _).mpr ?_⟩
  change det (diff x a) (diff y a) = 0
  rw [atX]; dsimp [directedPoint,along,det,diff]; ring

/-- Every constructible point lies on a line meeting two sides of any
noncollinear constructible triangle at distinct points. This covers exterior
points as well as points on the triangle. -/
theorem triangle_plane (closed : Closed S) {a b c : S} (ab : a ≠ b) (off : c ∉ domainLine a b) (x : S) :
    OnSideLine x a b c ∨ OnSideLine x b c a ∨ OnSideLine x c a b := by
  have independent : orient a b c ≠ 0 := by
    intro h
    apply off
    apply (domainLine_iff_incident closed ab _).mpr
    change det (diff c a) (diff b a) = 0
    rw [direction_swap,show det (diff b a) (diff c a) = 0 from h,neg_zero]
  obtain ⟨i,j,k,total,atX⟩ := weights a b c x independent
  have ind' := (orient_cycle a b c) ▸ independent
  have atX' := atX.trans (weighted_cycle ..)
  rcases two_weights total with signs | signs | signs
  · exact Or.inl (side_line closed independent total atX signs)
  · exact Or.inr (Or.inl (side_line closed ind' (by linarith) atX' signs))
  · exact Or.inr (Or.inr (side_line closed ((orient_cycle b c a) ▸ ind') (by linarith)
      (atX'.trans (weighted_cycle ..)) signs))

end RelationalSpace.Intersections
