import ReasonSpace.Representation.Measurement.CommonOrder
import ReasonProblem.Differences.Order

/-! Appendix A.2. Transfer comparisons by separating ranks, using the
null-change detour of ReasonSpace's CommonOrder. -/
noncomputable section
open ReasonSpace ReasonSpace.Paper Filter
namespace ReasonProblem.Differences
variable {I : Type*} [Fintype I] {s : Laws I} {e : G I} (c d : Base s)

private theorem transfer (h : c.proj e ≠ 0)
    (g : ∀ x, c.le x e ↔ d.le x e) (x y : G I) (w : d.le x y) : c.le x y := by
  by_contra bad
  obtain ⟨n,k,hk,l,r⟩ := straddle c (strictOf c (mt (c.L_le ..).mp bad)) h
  have a := (d.L_le ..).mpr ((g _).mp ((c.L_le ..).mp l.le))
  have b := (mult d _ _ hk).mpr ((scale d _ _ n).mpr ((d.L_le ..).mpr w))
  exact r.not_ge ((c.L_le ..).mpr ((g _).mpr ((d.L_le ..).mp (b.trans a))))

private theorem cross (hs : atShift c.p e = d.p) (h : c.proj e ≠ 0) (x y : G I) :
    c.le x y ↔ d.le x y := by
  have g := c.shift_eq d hs
  exact ⟨transfer d c ((c.active d hs).mp h) (fun x => (g x).symm) x y,
    transfer c d h g x y⟩

/-- Two full bases compare changes alike when some change is non-null at the first. -/
theorem across (u : G I) (hu : c.proj u ≠ 0) (x y : G I) : c.le x y ↔ d.le x y := by
  let w := diff d.hp.toValid c.hp.toValid
  have k : atShift c.p w = d.p := at_diff ..
  by_cases h : c.proj w = 0
  · obtain ⟨n,hn⟩ := (d.hp.shift u).exists
    let f : Base s := ⟨_,hn,c.three⟩
    have e : atShift c.p (w+cut n u) = f.p := by rw [← atShift_add,k]
    have a := cutActive c hu n
    have b : c.proj (w + cut n u) ≠ 0 := by rw [map_add,h,zero_add];exact a
    have m : f.proj (cut n u) ≠ 0 := by
      rw [Ne, f.vanishes,← f.null,← cross c f e b,c.null,← c.vanishes]
      exact a
    have j : atShift d.p (cut n u) = f.p := rfl
    exact (cross c f e b x y).trans
      (cross d f j ((d.active f j).mpr m) x y).symm
  exact cross c d k h x y

/-- §21. Any two full bases rank every pair of changes alike. No comparability across
subjects is assumed. -/
theorem common (x y : G I) : c.le x y ↔ d.le x y := by
  by_cases h : c.proj x = 0
  · by_cases k : d.proj x = 0
    · apply iff_of_true
      · apply (c.rank_le ..).mp; rw [h];exact c.model.least (c.proj y)
      · apply (d.rank_le ..).mp; rw [k];exact d.model.least (d.proj y)
    exact (across d c x k x y).symm
  exact across c d x h x y

end ReasonProblem.Differences
