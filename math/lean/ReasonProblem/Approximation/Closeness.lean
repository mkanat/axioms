import ReasonProblem.Approximation.Reciprocal

/-! An error estimate is exactly a family of inequalities between
finite replies. -/
namespace ReasonProblem.Measure.Name
open Current CollectionRatioSyntax MeasureNotation
variable {x y z : Name} {a b : Ratio}

def Within (x y : Name) (a : Ratio) := x ≤ₘ y +ₘ exactRatio a

theorem Within.reply (h : Within x y a) (i j : Count) : x.lo i ≤ᵣ y.hi j +ᵣ a :=
  (exact_le _ _).mp ((low_bound x i).chain (Le.chain h
    (((high_bound y j).add (refl _)).chain (exact_add _ _).1)))

theorem within (h : ∀ i j, x.lo i ≤ᵣ y.hi j +ᵣ a) : Within x y a :=
  fun i j => h i (Ratio.half j)

theorem Within.compose (h : Within x y a) (k : Within y z b) : Within x z (b +ᵣ a) :=
  Le.chain h ((Le.add k (refl _)).chain ((assoc_add _ _ _).1.chain
    ((refl _).add (exact_add _ _).1)))

theorem Within.relax (h : Within x y a) (e : a ≤ᵣ b) : Within x y b :=
  Le.chain h ((refl _).add ((exact_le _ _).mpr e))

theorem from_errors (h : ∀ n, Within x y (Ratio.eps n)) : x ≤ₘ y :=
  fun i j => Ratio.close (fun n => (h n).reply i j)

theorem Within.twice {n : Count} (h : Within x y (Ratio.eps (Ratio.half n)))
    (k : Within y z (Ratio.eps (Ratio.half n))) : Within x z (Ratio.eps n) :=
  (h.compose k).relax (Ratio.two_parts _).1

theorem Within.self (x : Name) (a : Ratio) : Within x x a := grow _ _

def Close (x y : Name) (n : Count) :=
  Within x y (Ratio.eps n) ∧ Within y x (Ratio.eps n)

theorem Close.flip {n : Count} (h : Close x y n) : Close y x n := ⟨h.2,h.1⟩
theorem Close.twice {n : Count} (h : Close x y (Ratio.half n)) (e : Close y z (Ratio.half n)) :
    Close x z n := ⟨h.1.twice e.1,e.2.twice h.2⟩

theorem exact_of_close (h : ∀ n, Close x y n) : x ≃ₘ y :=
  ⟨from_errors (fun n => (h n).1),from_errors (fun n => (h n).2)⟩

end ReasonProblem.Measure.Name
