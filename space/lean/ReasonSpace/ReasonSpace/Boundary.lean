import ReasonSpace.Coordinates

/-! §23. Recovery when one or both alternatives have full support. -/
noncomputable section
namespace ReasonSpace.Paper
open Filter
universe u
variable {I V : Type u} [Fintype I] {s : Laws I} {c : Base s}
  [NormedAddCommGroup V] [InnerProductSpace ℝ V] {p : I → V}
  {t x y q : W I}

def Predict (p : I → V) (t x y : W I) :=
  dist (mark p t) (mark p x) ≤ dist (mark p t) (mark p y)

theorem tie_mid (p : I → V) (x y : W I) :
    dist (mark p (pair x y)) (mark p x) = dist (mark p (pair x y)) (mark p y) := by
  rw [mark_pair]
  have l := mid_dist (mark p x) (mark p y) (mark p x)
  have r := mid_dist (mark p x) (mark p y) (mark p y)
  rw [midpoint_self,midpoint_comm,dist_comm] at l
  rw [midpoint_self] at r
  exact l.trans r.symm

theorem pred_mix (p : I → V) (t x y : W I) (n : ℕ) :
    Predict p (mix t (pair x y) n) x y ↔ Predict p t x y := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [mix_succ,← ih]
    unfold Predict
    rw [mark_pair,← dist_sq_le,← dist_sq_le (a := mark p (mix t (pair x y) n)),
      median,median,tie_mid p x y]
    constructor <;> intro h <;> linarith

theorem near_reflect (a : Full y) (h : Ask t x y) :
    ∀ᶠ k in atTop, Full ((2:ℝ) • mix t (pair x y) k - x) := by
  let m := pair x y
  let v := diff h.subject (h.first.pairing h.second)
  filter_upwards [a.shift (v+v)] with k g
  have e : (2:ℝ) • mix t (pair x y) k - x = atShift y (cut k (v+v)) := by
    simp only [mix,pair,atShift,v,cut_val,AddSubgroup.coe_add,diff_eq];module
  rwa [e]

theorem near_ask (f : Full (pair x y)) (h : Ask t x y) :
    ∀ᶠ k in atTop, Ask (mix t (pair x y) k) x y := by
  simpa only [mix,atShift,cut_val,diff_eq] using
    f.available (ask_center h f) (diff h.subject f.toValid)

namespace Base.Encodes
variable (H : c.Encodes p)
include H

theorem small (h : Ask t x y) (a : Full t) (b : Full x) (d : Full y)
    (u : Full ((2:ℝ) • t-x)) (v : Full ((2:ℝ) • t-y)) :
    s.r t x y ↔ Predict p t x y := by
  let f : Base s := ⟨t,a,c.N⟩
  let i := diff h.first h.subject
  let j := diff h.second h.subject
  have X : atShift t i = x := at_diff ..
  have Y : atShift t j = y := at_diff ..
  have k : Room f.p i := ⟨X.symm ▸ b,by
    change Full (atShift t (-i))
    rw [show atShift t (-i) = (2:ℝ) • t-x by
      simp only [atShift,i,diff_eq,AddSubgroup.coe_neg];module]
    exact u⟩
  have l : Room f.p j := ⟨Y.symm ▸ d,by
    change Full (atShift t (-j))
    rw [show atShift t (-j) = (2:ℝ) • t-y by
      simp only [atShift,j,diff_eq,AddSubgroup.coe_neg];module]
    exact v⟩
  have g := f.read k l (fun e => h.px (by rw [← X,e,at_zero]))
    (fun e => h.py (by rw [← Y,e,at_zero])) (fun e => h.xy (by rw [← X,← Y,e]))
  change f.le i j ↔ s.r t (atShift t i) (atShift t j) at g
  rw [X,Y,f.common c,H h.first h.subject h.second h.subject,dist_comm _ (mark p t),
    dist_comm (mark p y)] at g
  exact g.symm

theorem full (h : Ask t x y) (a : Full x) (b : Full y) :
    s.r t x y ↔ Predict p t x y := by
  have f := a.left h.second
  have g := near_reflect a h.rev
  rw [pair_comm y x] at g
  obtain ⟨n,j,k,l,m⟩ := ((near_ask f h).and
    ((f.back h.subject).and ((near_reflect b h).and g))).exists
  exact (s.along h f n j).trans ((H.small j k a b l m).trans (pred_mix ..))

theorem right (h : Ask t x y) (b : Full y) : s.r t x y ↔ Predict p t x y := by
  have f := b.right h.first
  by_cases d : t = pair x y
  · subst t; exact iff_of_true (s.balance h) (tie_mid ..).le
  obtain ⟨n,j,k,l⟩ := ((near_ask f h).and ((f.back h.subject).and (near_reflect b h))).exists
  let m := mix t (pair x y) n
  let z := (2:ℝ) • m - x
  have mid : pair x z = m := by unfold z pair;module
  have zy : z ≠ y := by
    intro e
    have eq : m = pair x y := mid.symm.trans (by rw [e])
    have u : share n • (t-pair x y) = 0 := add_left_cancel (eq.trans (add_zero _).symm)
    exact smul_ne_zero (by unfold share;positivity : share n ≠ 0) (sub_ne_zero.mpr d) u
  have mz : m ≠ z := by
    intro e
    exact j.px (by calc m = (2:ℝ) • m - z := by rw [← e];module
                        _ = x := by unfold z;module)
  have g := k.ask c.N l.toValid h.second mz j.py zy
  have e : s.r m x y ↔ s.r m z y :=
    ⟨s.refl_aux k j g mid,s.refl_aux k g j ((pair_comm ..).trans mid)⟩
  have a := tie_mid p x z
  rw [mid] at a
  refine (s.along h f n j).trans (e.trans ((H.full g l b).trans ?_))
  change Predict p m z y ↔ _
  unfold Predict
  rw [← a]
  exact pred_mix ..

theorem left (h : Ask t x y) (a : Full x) : s.r t x y ↔ Predict p t x y := by
  have f := a.left h.second
  by_cases d : t = pair x y
  · subst t; exact iff_of_true (s.balance h) (tie_mid ..).le
  have w := near_reflect a h.rev
  rw [pair_comm y x] at w
  obtain ⟨n,j,k,l⟩ := ((near_ask f h).and ((f.back h.subject).and w)).exists
  let m := mix t (pair x y) n
  let z := (2:ℝ) • m - y
  have mid : pair y z = m := by unfold z pair;module
  have xz : x ≠ z := by
    intro e
    have eq : m = pair x y := mid.symm.trans (by rw [← e,pair_comm])
    have u : share n • (t-pair x y) = 0 := add_left_cancel (eq.trans (add_zero _).symm)
    exact smul_ne_zero (by unfold share;positivity : share n ≠ 0) (sub_ne_zero.mpr d) u
  have mz : m ≠ z := by
    intro e
    exact j.py (by calc m = (2:ℝ) • m - z := by rw [← e];module
                        _ = y := by unfold z;module)
  have g := k.ask c.N h.first l.toValid j.px mz xz
  have e : s.r m x y ↔ s.r m x z :=
    ⟨s.refl_aux' k j g mid,s.refl_aux' k g j ((pair_comm ..).trans mid)⟩
  have b := tie_mid p y z
  rw [mid] at b
  refine (s.along h f n j).trans (e.trans ((H.full g a l).trans ?_))
  change Predict p m x z ↔ _
  unfold Predict
  rw [← b]
  exact pred_mix ..
end Base.Encodes
end ReasonSpace.Paper
