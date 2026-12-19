import ReasonSpace.Representation.Comparison.Direction

noncomputable section
namespace ReasonSpace.Paper
open Filter
variable {I : Type*} [Fintype I] {p x y a b : W I} {z u w : G I}

/-- All four shifts of `p` by `±(z-u)` and `±(z+u)` are full lists. -/
structure Box (p : W I) (z u : G I) : Prop where
  lo : Full (atShift p (z-u))
  hi : Full (atShift p (z+u))
  nlo : Full (atShift p (-(z-u)))
  nhi : Full (atShift p (-(z+u)))

/-- None of `z`, `u`, `z-u` and `z+u` is the zero change. -/
structure Guard (z u : G I) : Prop where
  nz : z ≠ 0
  nu : u ≠ 0
  sub : z-u ≠ 0
  add : z+u ≠ 0

theorem Guard.sym (h : Guard z u) : Guard u z :=
  ⟨h.nu,h.nz,by rw [← neg_sub];exact neg_ne_zero.mpr h.sub,by rw [add_comm];exact h.add⟩

theorem Guard.neg (h : Guard z u) : Guard (-z) u :=
  ⟨neg_ne_zero.mpr h.nz,h.nu,by rw [show -z-u = -(z+u) by abel];exact neg_ne_zero.mpr h.add,
   by rw [show -z+u = -(z-u) by abel];exact neg_ne_zero.mpr h.sub⟩

theorem Guard.small (hz : z ≠ 0) (hu : u ≠ 0) :
    ∀ᶠ n in atTop, Guard (cut n z) u := by
  filter_upwards [cut_avoid z hu,cut_avoid z (neg_ne_zero.mpr hu)] with n a b
  exact ⟨cut_ne n hz,hu,sub_ne_zero.mpr a,by rwa [← sub_neg_eq_add,sub_ne_zero]⟩

theorem Box.sym (h : Box p z u) : Box p u z :=
  ⟨by rw [← neg_sub];exact h.nlo,by rw [add_comm];exact h.hi,
    by rw [neg_sub];exact h.lo,by rw [add_comm];exact h.nhi⟩

theorem Box.neg (h : Box p z u) : Box p (-z) u := by
  constructor <;> simp only [show -z-u = -(z+u) by abel,show -z+u = -(z-u) by abel,neg_neg]
  exact h.nhi
  exact h.nlo
  exact h.hi
  exact h.lo

theorem Box.mean (h : Box p z u) : Full (atShift p z) := by
  have e : atShift p z = pair (atShift p (z-u)) (atShift p (z+u)) := by
    simp only [atShift,pair,AddSubgroup.coe_add,AddSubgroup.coe_sub];module
  rw [e]; exact h.lo.left h.hi.toValid

/-- The base is the mean of two opposite full lists. -/
theorem Box.full (h : Box p z u) : Full p := by
  have f := h.mean.left h.neg.mean.toValid
  rwa [show pair (atShift p z) (atShift p (-z)) = p by
    simp only [pair,atShift,AddSubgroup.coe_neg]; module] at f

theorem Box.halve (h : Box p z u) : Box p (half z) u := by
  have e (v w : G I) : atShift p (half v + w) =
      pair (atShift p (v+w)) (atShift p w) := by
    simp only [atShift,pair,half_val,AddSubgroup.coe_add];module
  have t := h.sym.neg.mean
  have k : half (-z) = -half z := by ext1;simp
  constructor
  · rw [sub_eq_add_neg,e,← sub_eq_add_neg];exact h.lo.left t.toValid
  · rw [e];exact h.hi.left h.sym.mean.toValid
  · rw [neg_sub,sub_eq_add_neg,add_comm,← k,e,neg_add_eq_sub,← neg_sub z u]
    exact h.nlo.left h.sym.mean.toValid
  · rw [neg_add,← k,e,← neg_add];exact h.nhi.left t.toValid

theorem Box.cutL (h : Box p z u) (n : ℕ) : Box p (cut n z) u := by
  induction n with
  | zero => exact h
  | succ n ih => rw [cut_succ];exact ih.halve

theorem Full.box (h : Full p) (z u : G I) : ∀ᶠ n in atTop, Box p (cut n z) (cut n u) := by
  filter_upwards [h.shift (z-u),h.shift (z+u),h.shift (-(z-u)),h.shift (-(z+u))] with n a b c d
  simp only [cut_neg,cut_add,cut_sub] at *
  exact ⟨a,b,c,d⟩

theorem sep_slots (z : G I) (h : u ≠ 0) : z-u ≠ z+u := by
  intro e
  have k := add_left_cancel ((sub_eq_add_neg z u).symm.trans e)
  have l : u+u = 0 := by nth_rw 1 [← k];exact neg_add_cancel _
  exact h (by rw [← half_double u,l];ext1;simp)

theorem Box.ask (h : Box p z u) (N : 3 ≤ Fintype.card I) (g : Guard z u) :
    Ask p (atShift p (z-u)) (atShift p (z+u)) :=
  h.full.ask N h.lo.toValid h.hi.toValid (atShift_ne p g.sub).symm (atShift_ne p g.add).symm
    ((atShift_inj p).ne (sep_slots _ g.nu))

namespace Laws
variable (s : Laws I)
theorem refl_aux (hp : Full p) (h : Ask p x y) (k : Ask p a y)
    (e : pair x a = p) : s.r p x y → s.r p a y := by
  intro r
  by_cases xa : a = x
  · rwa [xa]
  have z := hp.ask h.three k.first h.first k.px h.px xa
  exact s.trans (by rw [pair_comm] at e; exact e ▸ s.balance (by rw [e];exact z)) r k

theorem refl_aux' (hp : Full p) (h : Ask p x y) (k : Ask p x b)
    (e : pair y b = p) : s.r p x y → s.r p x b := by
  intro r
  by_cases yb : y = b
  · rwa [← yb]
  have z := hp.ask h.three h.second k.second h.py k.py yb
  exact s.trans r (e ▸ s.balance (by rw [e];exact z)) k

theorem refl_both (hp : Full p) (h : Ask p x y) (k : Ask p a b)
    (e : pair x a = p) (f : pair y b = p) : s.r p x y ↔ s.r p a b := by
  by_cases ay : a = y
  · subst a
    have xb : x = b := by
      apply sub_eq_zero.mp
      calc x-b = (2:ℝ) • (pair x y - pair y b) := by unfold pair;module
           _ = 0 := by rw [e,f,sub_self,smul_zero]
    subst b
    exact iff_of_true (e ▸ s.balance (by rw [e];exact h))
      ((pair_comm y x |>.trans e) ▸ s.balance (by rw [pair_comm,e];exact k))
  have t := hp.ask h.three k.first h.second k.px h.py ay
  exact ⟨(s.refl_aux' hp t k f) ∘ (s.refl_aux hp h t e),
    (s.refl_aux hp t h ((pair_comm ..).trans e)) ∘ (s.refl_aux' hp k t ((pair_comm ..).trans f))⟩

/-- The answer at `p` comparing the shifts by `z-u` and `z+u`. -/
def slot (p : W I) (z u : G I) := s.r p (atShift p (z-u)) (atShift p (z+u))

theorem slot_sym (N : 3 ≤ Fintype.card I) (h : Box p z u) (g : Guard z u) :
    s.slot p z u ↔ s.slot p u z := by
  have t := h.ask N g
  have k := h.sym.ask N g.sym
  have e : pair (atShift p (z-u)) (atShift p (u-z)) = p := by
    simp only [pair,atShift,AddSubgroup.coe_sub];module
  unfold slot
  rw [add_comm u] at k ⊢
  exact ⟨s.refl_aux h.full t k e,s.refl_aux h.full k t ((pair_comm ..).trans e)⟩

theorem slot_neg (N : 3 ≤ Fintype.card I) (h : Box p z u) (g : Guard z u) :
    s.slot p (-z) u ↔ s.r p (atShift p (z+u)) (atShift p (z-u)) := by
  apply s.refl_both h.full (h.neg.ask N g.neg) (h.ask N g).rev <;>
    simp only [pair,atShift,AddSubgroup.coe_add,AddSubgroup.coe_sub,AddSubgroup.coe_neg] <;> module

end Laws
end ReasonSpace.Paper
