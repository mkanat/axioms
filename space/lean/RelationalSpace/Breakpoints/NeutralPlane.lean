import RelationalSpace.Constructible.PlaneConstructions

/-! Breakpoint 2. The upper and lower dimension rules on the constructed plane. -/
namespace RelationalSpace.Intersections
variable {S : Set (Pair ℝ)}

theorem upper_dimension (closed : Closed S) {a b : S} (ab : a ≠ b) (p q r : S)
    (pTie : (domainComparison S).Congruent (p,a) (p,b))
    (qTie : (domainComparison S).Congruent (q,a) (q,b))
    (rTie : (domainComparison S).Congruent (r,a) (r,b)) : r ∈ domainLine p q := by
  by_cases same : p = q
  · subst q; exact Or.inl ((domainComparison S).between_left _ _)
  have ne := Subtype.coe_ne_coe.mpr ab
  obtain ⟨h₁,h₂⟩ := tips_mem closed a.property b.property ne
  let c : S := ⟨secondTip a b,h₂⟩
  let d : S := ⟨firstTip a b,h₁⟩
  have cd : c ≠ d := by
    intro eq
    have detZero : det (diff b a) (diff d c) = 0 := by rw [eq]; simp [det,diff]
    have identity : det (diff b a) (diff d c) = 2 * form (diff b a) := by
      dsimp [c,d,firstTip,secondTip,det,diff,form]; ring
    exact (mul_pos (by norm_num) (dir_pos ne)).ne' (identity.symm.trans detZero)
  have onLine (x : S) (tie : (domainComparison S).Congruent (x,a) (x,b)) : x ∈ domainLine c d := by
    apply (domainLine_iff_incident closed cd _).mpr
    apply bisector_line.mpr
    rw [← euclidean_dist_sq,← euclidean_dist_sq,(domain_congruent ..).mp tie]
  have left : p ∈ domainLine p q := Or.inr (Or.inr ((domainComparison S).between_left _ _))
  have right : q ∈ domainLine p q := Or.inl ((domainComparison S).between_right _ _)
  rw [line_eq_of_two_points closed same cd same ⟨left,onLine _ pTie⟩ ⟨right,onLine _ qTie⟩]
  exact onLine _ rTie

theorem lower_dimension (closed : Closed S) {a b : S} (ab : a ≠ b) :
    ∃ c : S, c ∉ domainLine a b := by
  have ne := Subtype.coe_ne_coe.mpr ab
  refine ⟨⟨_,(tips_mem closed a.property b.property ne).1⟩,?_⟩
  rw [domainLine_iff_incident closed ab]
  change det (diff (firstTip a b) a) (diff b a) ≠ 0
  rw [direction_swap,neg_ne_zero]
  exact tip_off_line ne

end RelationalSpace.Intersections
