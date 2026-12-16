import ReasonProblem.Approximation.Crossing

/-! Preserving strict comparisons requires finite separating replies. -/
namespace ReasonProblem.Measure.Name
open Current CollectionRatioSyntax MeasureNotation
variable {x y u v : Name}

theorem Apart.remove (h : x +ₘ u <ₘ y +ₘ u) : x <ₘ y := by
  obtain ⟨i,j,t⟩ := h
  rw [hi_add,lo_add] at t
  exact ⟨_,_,Ratio.Lt.of_not_le fun e => t.not_le (e.add (u.overlap _ _))⟩

theorem Apart.remove_left (h : u +ₘ x <ₘ u +ₘ y) : x <ₘ y :=
  ((flip_add x u).1.then_apart (h.then_le (flip_add _ _).1)).remove

theorem Apart.increase (h : x <ₘ y) (u : Name) : x +ₘ u <ₘ y +ₘ u := by
  obtain ⟨i,j,t⟩ := h
  let k := Ratio.between (x.hi i) (y.lo j)
  have e : x.hi i +ᵣ u.hi k <ᵣ y.lo j +ᵣ u.lo k :=
    ((Ratio.refl _).add (u.narrow k)).then_lt
      (((Ratio.assoc_add _ _ _).2.chain (Ratio.flip_last _ _ _).1).then_lt
        ((Ratio.gap t).add (Ratio.refl _)))
  exact (((x.high_bound i).add (u.high_bound k)).chain (exact_add _ _).1).then_apart
    (((exact_apart _ _).mpr e).then_le
      ((exact_add _ _).2.chain ((y.low_bound j).add (u.low_bound k))))

theorem Apart.add (h : x <ₘ y) (k : u ≤ₘ v) : x +ₘ u <ₘ y +ₘ v :=
  (h.increase u).then_le ((refl _).add k)

theorem Apart.mul (h : zeroName <ₘ x) (k : zeroName <ₘ u) : zeroName <ₘ x *ₘ u := by
  obtain ⟨_,i,a⟩ := h
  obtain ⟨_,j,b⟩ := k
  exact ((exact_apart _ _).mpr (Ratio.positive_mul a b)).then_le
    ((exact_mul _ _).2.chain ((x.low_bound i).mul (u.low_bound j)))

end ReasonProblem.Measure.Name
