import ReasonSpace.Representation.Comparison.LocalSign

noncomputable section
namespace ReasonSpace.Paper
open Filter
variable {I : Type*} [Fintype I] {p q : W I} {z u : G I}

/-- Induction over a finite binary subdivision, with a condition at
the two endpoints which is closed under pairing. -/
theorem chain {C A : W I → Prop} (mid : ∀ {x y}, C x → C y → C (pair x y))
    (l : C p) (r : C q) (v : G I) (e : atShift p v = q) (k : ℕ)
    (step : ∀ {x y}, C x → C y → atShift x (cut k v) = y → (A x ↔ A y)) :
    A p ↔ A q := by
  induction k generalizing p q v with
  | zero => exact step l r e
  | succ k ih =>
    have m := mid l r
    have s : ∀ {x y}, C x → C y → atShift x (cut k (half v)) = y → (A x ↔ A y) := by
      rw [show cut k (half v) = cut (k+1) v from (cut_more k 1 v).symm]
      exact step
    exact (ih l m (half v) (by rw [pair_half,e,pair_comm]) s).trans
      (ih m r (half v) (by rw [← e];simp only [atShift,pair,half_val];module) s)

namespace Laws
variable (s : Laws I)
theorem tiny_move (N : 3 ≤ Fintype.card I) (hp : Full p) (hq : Full q)
    (l : Box p z u) (r : Box q z u) (g : Guard z u) (d : Guard (half z) u)
    (e : atShift p (half z) = q) : s.B p z u ↔ s.B q z u := by
  rw [s.local_read N hp l g,← s.B_cut (z := z) (p := q) 1]
  change _ ↔ s.B q (half z) u
  rw [s.local_read N hq r.halve d]
  have a := l.ask N hp g
  have b := r.halve.ask N hq d
  have x : atShift q (half z-u) = atShift p (z-u) := by
    rw [← e];simp only [atShift,half_val,AddSubgroup.coe_sub];module
  have y : atShift q (half z+u) = atShift p (z+u) := by
    rw [← e];simp only [atShift,half_val,AddSubgroup.coe_add];module
  unfold slot
  rw [x,y] at b ⊢
  apply s.ray a b (by rw [slots_center];exact l.mean) (i := 1) (j := 2)
    (by decide) (by decide)
  rw [slots_center,← e,one_smul,two_nsmul]
  simp only [atShift,half_val];module

theorem move (N : 3 ≤ Fintype.card I) (hp : Full p) (hq : Full q)
    (e : atShift p z = q) (u : G I) : s.B p z u ↔ s.B q z u := by
  by_cases hz : z = 0
  · simp [hz,B]
  by_cases hu : u = 0
  · simp [hu,B]
  have hn : half z ≠ 0 := cut_ne 1 hz
  obtain ⟨i,g,d⟩ := ((Guard.small hu hz).and (Guard.small hu hn)).exists
  obtain ⟨k,l,r⟩ := ((hp.box z (cut i u)).and (hq.box z (cut i u))).exists
  let C := fun t => Full t ∧ Box t (cut k z) (cut k (cut i u))
  have m : ∀ {x y}, C x → C y → C (pair x y) :=
    fun a b => ⟨a.1.left b.1.toValid,a.2.move b.2⟩
  refine chain (C := C) (A := fun t => s.B t z u) m ⟨hp,l⟩ ⟨hq,r⟩ z e (k+1) ?_
  intro x y a b f
  have t := d.sym.both k
  rw [show cut k (half z) = half (cut k z) from
    (cut_more k 1 z).symm.trans (cut_succ k z)] at t
  have reduce (j : W I) (hj : Full j) : s.B j z u ↔ s.B j (cut k z) (cut k (cut i u)) := by
    rw [s.B_cut,s.B_cut₂ N hj,s.B_cut₂ N hj]
  exact (reduce x a.1).trans ((s.tiny_move N a.1 b.1 a.2 b.2 (g.sym.both k) t
    (by rw [cut_succ] at f;exact f)).trans (reduce y b.1).symm)

theorem move₂ (N : 3 ≤ Fintype.card I) (hp : Full p) (hq : Full q)
    (e : atShift p u = q) (z : G I) : s.B p z u ↔ s.B q z u := by
  rw [s.B_sym N hp,s.move N hp hq e,s.B_sym N hq]

theorem detour (N : 3 ≤ Fintype.card I) (hp : Full p) (hq : Full q)
    (e : atShift p (z+u) = q) : s.B p z u ↔ s.B q z u := by
  obtain ⟨k,a,b⟩ := ((hp.shift z).and (hq.shift z)).exists
  let C := fun t => Full t ∧ Full (atShift t (cut k z))
  have m : ∀ {x y}, C x → C y → C (pair x y) := by
    intro x y l r
    exact ⟨l.1.left r.1.toValid,by
      rw [show atShift (pair x y) (cut k z) = pair (atShift x (cut k z))
        (atShift y (cut k z)) by unfold atShift pair;module]
      exact l.2.left r.2.toValid⟩
  refine chain (C := C) (A := fun t => s.B t z u) m ⟨hp,a⟩ ⟨hq,b⟩ _ e k ?_
  intro x y l r h
  rw [cut_add,← at_add] at h
  rw [← s.B_cut (p := x) k,s.move N l.1 l.2 rfl,s.B_cut,
    ← s.B_cut₂ N l.2 k,s.move₂ N l.2 r.1 h,s.B_cut₂ N r.1]
end Laws
end ReasonSpace.Paper
