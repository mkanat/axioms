import ReasonSpace.Representation.Comparison.Shifts

/-! §15. Halving the subject toward the mean of the alternatives. -/
noncomputable section
namespace ReasonSpace.Paper
open Filter
variable {I : Type*} [Fintype I] {p q x y m : W I}

namespace Laws
variable (s : Laws I)

/-- Averaging the subject with one that ties the alternatives preserves the answer, when the
question stays permissible. -/
theorem pull (a : Ask p x y) (c : Ask (pair p q) x y)
    (u : s.r q x y) (v : s.r q y x) : s.r p x y ↔ s.r (pair p q) x y := by
  refine ⟨fun h => (s.agree h u c).1,fun h => ?_⟩
  by_contra n
  exact (s.agree ((s.total a).resolve_left n) v c.rev).2 n h

/-- Averaging the subject with the mean of the alternatives preserves the answer (§15). -/
theorem halve (a : Ask p x y) (m : Ask (pair x y) x y)
    (b : Ask (pair p (pair x y)) x y) : s.r p x y ↔ s.r (pair p (pair x y)) x y :=
  s.pull a b (s.balance m) (by rw [pair_comm x y]; exact s.balance (by rw [pair_comm];exact m.rev))

/-- A skipped comparison at the first halving. When halving the subject toward the mean
lands exactly on `x`, that question is unavailable. The answers at `p` then agree in both
directions with the answers at `pair x (pair x y)`, which is a permissible subject. The
auxiliary subjects lie at offsets 2, 1/2, -1/2, 1/4, 3/4 and 3/8 times the offset of x
from the mean. -/
theorem skip (a : Ask p x y) (f : Full (pair x y)) (e : pair p (pair x y) = x) :
    (s.r p x y ↔ s.r (pair x (pair x y)) x y) ∧
    (s.r p y x ↔ s.r (pair x (pair x y)) y x) ∧ Ask (pair x (pair x y)) x y := by
  let m := pair x y
  let u := pair x m
  let v := pair y m
  let w := pair u m
  let z := pair p v
  have N := a.three
  have am := ask_center a f
  have eq : p = (2:ℝ) • x - pair x y := by
    calc p = (2:ℝ) • pair p (pair x y) - pair x y := by unfold pair;module
         _ = _ := by rw [e]
  have off {c d : W I} (r : ℝ) (hr : r ≠ 0) (h : c - d = r • (x-y)) : c ≠ d :=
    fun e => smul_ne_zero hr (sub_ne_zero.mpr a.xy) (h ▸ sub_eq_zero.mpr e)
  have fu : Full u := f.right a.first
  have fv : Full v := f.right a.second
  have fw : Full w := fu.left am.subject
  have fz : Full z := fv.right a.subject
  have au : Ask u x y := fu.ask N a.first a.second
    (left_ne (left_ne a.xy).symm)
    (off (3/4) (by norm_num) (by unfold u m pair;module)) a.xy
  have av : Ask v x y := fv.ask N a.first a.second
    (off (-3/4) (by norm_num) (by unfold v m pair;module)) (left_ne (right_ne a.xy).symm) a.xy
  have aw : Ask w x y := fw.ask N a.first a.second
    (off (-3/8) (by norm_num) (by unfold w u m pair;module))
    (off (5/8) (by norm_num) (by unfold w u m pair;module)) a.xy
  have az : Ask z x y := fz.ask N a.first a.second
    (off (-1/8) (by norm_num) (by unfold z v m;rw [eq];unfold pair;module))
    (off (7/8) (by norm_num) (by unfold z v m;rw [eq];unfold pair;module)) a.xy
  have id : pair u w = pair z m := by unfold z w v u m;rw [eq];unfold pair;module
  have ac : Ask (pair u w) x y := (fu.left fw.toValid).ask N a.first a.second
    (off (-5/16) (by norm_num) (by unfold w u m pair;module))
    (off (11/16) (by norm_num) (by unfold w u m pair;module)) a.xy
  have tr := s.halve az am (id ▸ ac : Ask (pair z m) x y)
  have op := s.opposite au av (by unfold u v m pair;module)
  have op' := s.opposite av au (by unfold u v m pair;module)
  have hu := s.halve au am aw
  refine ⟨?fwd,?bwd,au⟩
  case bwd =>
    have transfer := s.halve az.rev (by rw [pair_comm];exact am.rev)
      (by rw [pair_comm y x];exact (id ▸ ac.rev : Ask (pair z m) y x))
    rw [pair_comm y x] at transfer
    have step := s.halve au.rev (by rw [pair_comm];exact am.rev)
      (by rw [pair_comm y x];exact aw.rev)
    rw [pair_comm y x] at step
    constructor
    · intro g
      by_contra h
      have gv := (s.total av).resolve_left (mt op'.mp h)
      have gu := (s.total au).resolve_right h
      have gw := (s.total aw).resolve_right (mt step.mpr h)
      have gz := transfer.mp (s.agree g gv az.rev).1
      rw [← id] at gz
      exact (s.agree gu gw ac).2 h gz
    · intro g
      by_contra h
      have gz := (s.agree ((s.total a).resolve_right h) (op'.mpr g) az).2 h
      apply gz
      apply transfer.mpr
      rw [← id]
      exact (s.agree g (step.mp g) ac.rev).1
  change s.r p x y ↔ s.r u x y
  constructor
  · intro g
    by_contra h
    have gv := (s.total av).resolve_right (mt op.mpr h)
    have gu := (s.total au).resolve_left h
    have gw := (s.total aw).resolve_left (mt hu.mpr h)
    have gz := tr.mp (s.agree g gv az).1
    rw [← id] at gz
    exact (s.agree gu gw ac.rev).2 h gz
  · intro g
    by_contra h
    have gz := (s.agree ((s.total a).resolve_left h) (op.mp g) az.rev).2 h
    apply gz
    apply tr.mpr
    rw [← id]
    exact (s.agree g (hu.mp g) ac).1

end Laws
end ReasonSpace.Paper
