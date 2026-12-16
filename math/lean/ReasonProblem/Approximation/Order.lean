import ReasonProblem.Approximation.Names

/-! Order on names is a statement about their finite replies. A strict
separation is witnessed by one requested pair of replies. -/
namespace ReasonProblem.Measure.Name
open Current CollectionOrderSyntax CollectionRatioSyntax MeasureNotation
variable {x y z : Name}

theorem refl (x : Name) : x ≤ₘ x := x.overlap
theorem same (x : Name) : x ≃ₘ x := ⟨refl _,refl _⟩

theorem Le.chain (h : x ≤ₘ y) (g : y ≤ₘ z) : x ≤ₘ z := by
  intro i j
  exact Ratio.close fun n => (h i n).chain ((y.narrow n).chain ((g n j).add (Ratio.refl _)))

theorem Same.flip (h : x ≃ₘ y) : y ≃ₘ x := ⟨h.2,h.1⟩
theorem Same.link (h : x ≃ₘ y) (k : y ≃ₘ z) : x ≃ₘ z :=
  ⟨h.1.chain k.1,k.2.chain h.2⟩

theorem Apart.not_le (h : x <ₘ y) (e : y ≤ₘ x) : False := by
  obtain ⟨i,j,k⟩ := h
  exact k.not_le (e _ _)

theorem no_apart (h : ¬x <ₘ y) : y ≤ₘ x := fun i j =>
  Ratio.Le.of_not_lt fun e => h ⟨j,i,e⟩

theorem Apart.le (h : x <ₘ y) : x ≤ₘ y := by
  obtain ⟨i,j,k⟩ := h
  exact fun u v => (x.overlap u i).chain (k.le.chain (y.overlap j v))

theorem exact_le (a b : Ratio) : exactRatio a ≤ₘ exactRatio b ↔ a ≤ᵣ b :=
  ⟨fun e => e zero zero,fun h _ _ => h⟩

theorem exact_apart (a b : Ratio) : exactRatio a <ₘ exactRatio b ↔ a <ᵣ b :=
  ⟨fun ⟨_,_,h⟩ => h,fun h => ⟨zero,zero,h⟩⟩

theorem bottom (x : Name) : exactRatio Ratio.none ≤ₘ x := fun _ _ => Ratio.bottom _

theorem low_bound (x : Name) (i : Count) : exactRatio (x.lo i) ≤ₘ x := fun _ j => x.overlap i j
theorem high_bound (x : Name) (i : Count) : x ≤ₘ exactRatio (x.hi i) := fun j _ => x.overlap j i

theorem one_request (h : ∀ i, x.lo i ≤ᵣ y.hi i) : x ≤ₘ y := by
  intro i j
  apply Ratio.two_limits
  intro n
  exact (x.overlap i n).chain ((x.narrow n).chain
    (((h n).chain ((y.narrow n).chain ((y.overlap n j).add (Ratio.refl _)))).add (Ratio.refl _)))

theorem Apart.then_le (h : x <ₘ y) (k : y ≤ₘ z) : x <ₘ z := by
  obtain ⟨i,j,e⟩ := h
  let n := Ratio.between (x.hi i) (y.lo j)
  refine ⟨i,n,Ratio.Lt.of_not_le ?_⟩
  intro q
  exact (Ratio.gap e).not_le
    ((k j n).chain ((z.narrow n).chain (q.add (Ratio.refl _))))

theorem Le.then_apart (h : x ≤ₘ y) (k : y <ₘ z) : x <ₘ z := by
  obtain ⟨i,j,e⟩ := k
  let n := Ratio.between (y.hi i) (z.lo j)
  exact ⟨n,j,((x.narrow n).chain ((h n i).add (Ratio.refl _))).then_lt (Ratio.gap e)⟩

/-- Every strict gap has a rational between its endpoints. -/
theorem intermediate (h : x <ₘ y) :
    ∃ a, x <ₘ exactRatio a ∧ exactRatio a <ₘ y := by
  obtain ⟨i,j,e⟩ := h
  let k := Ratio.between (x.hi i) (y.lo j)
  exact ⟨x.hi i +ᵣ Ratio.eps k,⟨i,zero,(Ratio.add_none _).2.then_lt
    ((Ratio.refl _).add_lt (Ratio.eps_pos k))⟩,⟨zero,j,Ratio.gap e⟩⟩

theorem split_gap (x : Name) {a b : Ratio} (e : a <ᵣ b) :
    x ≤ₘ exactRatio b ∨ exactRatio a <ₘ x := by
  let i := Ratio.between a b
  rcases Ratio.trichotomy a (x.lo i) with t|t
  · exact .inr ⟨zero,i,t⟩
  exact .inl fun j _ => (x.overlap j i).chain ((x.narrow i).chain
    ((t.add (Ratio.refl _)).chain (Ratio.gap e).le))

def bound (x : Name) := next (x.hi zero).num

theorem bounded (x : Name) (n : Count) : x.hi n ≤ᵣ Ratio.whole (bound x) := by
  have t : x.lo n ≤ᵣ Ratio.whole (x.hi zero).num :=
    (x.overlap _ _).chain (Ratio.upper _)
  have e : (x.hi zero).num +ₙ next zero = bound x :=
    (Arithmetic.move _ _).trans (congrArg next (Arithmetic.end_plus _))
  exact (x.narrow _).chain ((t.add (Ratio.le_one _)).chain
    ((Ratio.plus_whole _ _).1.chain ((Ratio.whole_le _ _).mpr
      ⟨zero,(Arithmetic.end_plus _).trans e⟩)))

end ReasonProblem.Measure.Name
