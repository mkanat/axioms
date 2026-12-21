import ReasonSpace.Representation.Boundary
import ReasonProblem.Differences.Common

/-! Appendix A.3. The reflection argument of ReasonSpace's Boundary,
with comparisons of ranks throughout. -/
noncomputable section
open ReasonSpace ReasonSpace.Paper Filter
namespace ReasonProblem.Differences
variable {I : Type*} [Fintype I] {s : Laws I} (c : Base s) {t x y : W I}

/-- A change of shares. Only evaluated on valid lists. -/
def delta (t x : W I) : G I := by
  classical
  exact if h : Valid t ∧ Valid x then diff h.2 h.1 else 0

theorem deltaEq (a : Valid t) (b : Valid x) : delta t x = diff b a := by
  unfold delta
  rw [dite_eq_left ⟨a,b⟩]

theorem deltaSelf (t : W I) : delta t t = 0 := by
  by_cases h : Valid t
  · rw [deltaEq h h]
    ext1
    simp [diff_eq]
  unfold delta
  rw [dite_eq_right (fun g => h g.1)]

theorem deltaRev (a : Valid t) (b : Valid x) : delta x t = -delta t x := by
  rw [deltaEq a b, deltaEq b a]
  ext1
  simp [diff_eq]

theorem deltaSub (a : Valid t) (b : Valid x) (d : Valid y) :
    delta t y - delta t x = delta x y := by
  rw [deltaEq a b, deltaEq a d, deltaEq b d]
  ext1
  simp only [diff_eq, AddSubgroup.coe_sub]
  abel

def R (t x : W I) := c.L (delta t x)

theorem tie (a : Valid x) (b : Valid y) : R c (pair x y) x = R c (pair x y) y := by
  have g : delta (pair x y) x = -delta (pair x y) y := by
    rw [deltaEq (a.pairing b) a, deltaEq (a.pairing b) b]
    ext1
    simp only [diff_eq, AddSubgroup.coe_neg, pair]
    module
  unfold R
  rw [g, even]

theorem signAt (a : Valid t) (b : Valid x) (d : Valid y) :
    R c t x ≤ R c t y ↔
    c.model.Sign (c.proj (delta t x + delta t y)) (c.proj (delta x y)) := by
  rw [← deltaSub a b d, map_sub, map_add, c.model.prefer]
  rfl

theorem pred_mix (h : Ask t x y) (n : ℕ) :
    R c (mix t (pair x y) n) x ≤ R c (mix t (pair x y) n) y ↔ R c t x ≤ R c t y := by
  have v := h.subject.mixed (h.first.pairing h.second) n
  have eq : delta (mix t (pair x y) n) x + delta (mix t (pair x y) n) y =
      cut n (delta t x + delta t y) := by
    rw [deltaEq v h.first, deltaEq v h.second, deltaEq h.subject h.first,
      deltaEq h.subject h.second]
    ext1
    simp only [diff_eq, AddSubgroup.coe_add, cut_val, mix, pair]
    module
  rw [signAt c v h.first h.second, signAt c h.subject h.first h.second, eq,
    ← c.model.natural _ _ (show (2^n : ℕ) ≠ 0 by positivity), ← map_nsmul, cut_double]

/-- Reflection at a full subject: when `t`, `x`, `y` and both reflections `2t - x`, `2t - y`
are full, the answer is the comparison of ranks. -/
theorem small (h : Ask t x y) (a : Full t) (b : Full x) (d : Full y)
    (u : Full ((2:ℝ) • t-x)) (v : Full ((2:ℝ) • t-y)) :
    s.r t x y ↔ R c t x ≤ R c t y := by
  let f : Base s := ⟨t,a,c.three⟩
  let i := diff h.first h.subject
  let j := diff h.second h.subject
  have X : atShift t i = x := at_diff ..
  have Y : atShift t j = y := at_diff ..
  have room {w : W I} (hw : Valid w) (g : Full w) (r : Full ((2:ℝ) • t-w)) :
      Room f.p (diff hw h.subject) := by
    refine ⟨by change Full (atShift t _); rwa [at_diff],?_⟩
    change Full (atShift t (-diff hw h.subject))
    rwa [show atShift t (-diff hw h.subject) = (2:ℝ) • t-w by
      simp only [atShift,diff_eq,AddSubgroup.coe_neg];module]
  have k : Room f.p i := room h.first b u
  have l : Room f.p j := room h.second d v
  have g := f.le_iff k l (fun e => h.px (by rw [← X,e,atShift_zero]))
    (fun e => h.py (by rw [← Y,e,atShift_zero])) (fun e => h.xy (by rw [← X,← Y,e]))
  change f.le i j ↔ s.r t (atShift t i) (atShift t j) at g
  rw [X,Y,common f c,← c.L_le] at g
  unfold R
  rw [deltaEq h.subject h.first,deltaEq h.subject h.second]
  exact g.symm

/-- §23 Step 1. When both alternatives are full, the answer is the comparison of ranks. -/
theorem full (h : Ask t x y) (a : Full x) (b : Full y) :
    s.r t x y ↔ R c t x ≤ R c t y := by
  have f := a.left h.second
  have g := near_reflect a h.rev
  rw [pair_comm y x] at g
  obtain ⟨n,j,k,l,m⟩ := ((near_ask f h).and
    ((f.back h.subject).and ((near_reflect b h).and g))).exists
  exact (s.along h f n j).trans ((small c j k a b l m).trans (pred_mix c h n))

/-- §23 Step 2 for both answers. When the second alternative `y` is full, move the
subject toward `pair x y` and reflect `x` through it. The two ranks determine both weak answers. -/
private theorem full_right (h : Ask t x y) (b : Full y) :
    (s.r t x y ↔ R c t x ≤ R c t y) ∧ (s.r t y x ↔ R c t y ≤ R c t x) := by
  have f := b.right h.first
  by_cases d : t = pair x y
  · subst t
    exact ⟨iff_of_true (s.balance h) (tie c h.first h.second).le,iff_of_true
      (by rw [pair_comm]; exact s.balance (by rw [pair_comm]; exact h.rev)) (tie c h.first h.second).ge⟩
  obtain ⟨n,j,k,l⟩ := ((near_ask f h).and ((f.back h.subject).and (near_reflect b h))).exists
  let m := mix t (pair x y) n
  let z := (2:ℝ) • m - x
  have mid : pair x z = m := by unfold z pair;module
  have zy : z ≠ y := by
    intro eq
    have away := atShift_ne (pair x y) (cut_ne n (show diff h.subject f.toValid ≠ 0 from
      fun e => d (by simpa only [e,atShift_zero] using (at_diff h.subject f.toValid).symm)))
    rw [atShift_cut,at_diff] at away
    exact away (mid.symm.trans (congrArg (pair x) eq))
  have mz : m ≠ z := fun e => j.px (by
    have t : pair x m = m := by rw [← e] at mid; exact mid
    by_contra ne
    exact right_ne (Ne.symm ne) t)
  have g := k.ask c.three l.toValid h.second mz j.py zy
  have a := tie c h.first l.toValid
  rw [mid] at a
  have along : s.r t y x ↔ s.r m y x := by
    have e := s.along h.rev (by rw [pair_comm]; exact f) n (by rw [pair_comm]; exact j.rev)
    rwa [pair_comm y x] at e
  have pred : R c m y ≤ R c m x ↔ R c t y ≤ R c t x := by
    have e := pred_mix c h.rev n
    rwa [pair_comm y x] at e
  constructor
  · have e : s.r m x y ↔ s.r m z y :=
      ⟨s.refl_aux k j g mid,s.refl_aux k g j ((pair_comm ..).trans mid)⟩
    refine (s.along h f n j).trans (e.trans ((full c g l b).trans ?_))
    change R c m z ≤ R c m y ↔ _
    rw [← a]
    exact pred_mix c h n
  · have e : s.r m y x ↔ s.r m y z :=
      ⟨s.refl_aux' k j.rev g.rev mid,s.refl_aux' k g.rev j.rev ((pair_comm ..).trans mid)⟩
    refine along.trans (e.trans ((full c g.rev b l).trans ?_))
    change R c m y ≤ R c m z ↔ _
    rw [← a]
    exact pred

/-- §23 Step 2. When the second alternative `y` is full, the answer is the rank
comparison. -/
theorem right (h : Ask t x y) (b : Full y) : s.r t x y ↔ R c t x ≤ R c t y :=
  (full_right c h b).1

/-- §23 Step 2, reversed. When the first alternative `x` is full, the answer is the
rank comparison. -/
theorem left (h : Ask t x y) (a : Full x) : s.r t x y ↔ R c t x ≤ R c t y :=
  (full_right c h.rev a).2
end ReasonProblem.Differences
