import ReasonSpace.Changes

noncomputable section
namespace ReasonSpace
variable {P E D : Type*} [LinearOrder D] [OrderBot D] [Nonempty P]
variable {v w : Change P} {n : ℕ} {a b c d : Term P}

abbrev At (v : Change P) := Represents v.val

theorem At.sub (h : At v n a c) (k : At w n b c) : At (v-w) n a b := by
  change _ = v.val - w.val
  unfold At Represents at *
  rw [← h, ← k]
  module

theorem At.pad (h : At v n a b) (c : Term P) : At v (n+1) (.joint a c) (.joint b c) :=
  reduce h c

theorem At.left (h : At v n a b) (c : Term P) : At v (n+1) (.joint c a) (.joint c b) := by
  unfold At Represents at *
  rw [← h,fork,fork,pow_succ]
  module

theorem At.neg (h : At v n a b) : At (-v) n b a := by
  change _ = -v.val
  unfold At Represents at *
  rw [← h, ← smul_neg, neg_sub]

theorem At.double (h : At v n a b) : At (v+v) (n+1) a b := by
  change _ = v.val + v.val
  unfold At Represents at *
  rw [← h,pow_succ]
  module

/-- Simultaneous translation and reduction to a common base. -/
theorem chart (x y u : Change P) :
    ∃ n o a b c d, At x n a o ∧ At y n b o ∧ At u n c o ∧ At (-u) n d o := by
  obtain ⟨k,h⟩ := x.property
  obtain ⟨l,g⟩ := y.property
  obtain ⟨m,f⟩ := u.property
  obtain ⟨a,b,e⟩ := h (k+l+m) (by omega)
  obtain ⟨c,d,r⟩ := g (k+l+m) (by omega)
  obtain ⟨i,j,t⟩ := f (k+l+m) (by omega)
  exact ⟨_,_,_,_,_,_,(At.pad e d).pad (.joint j i),(At.left r b).pad (.joint j i),
    (At.pad t i).left (.joint b d),((At.neg t).left j).left (.joint b d)⟩

namespace Stage
variable (s : Stage P E D)
theorem zero_at (n : ℕ) (a : Term P) : At 0 n a a := by simp [At,Represents]

theorem check_zero (h : At v n a b) : s.L v = s.L 0 ↔ s.val a = s.val b := by
  rw [le_antisymm_iff,s.L_le,s.L_le,s.read h (zero_at n a),s.read (zero_at n a) h,
    ← le_antisymm_iff]
  unfold size
  rw [(s.same _ _).mpr rfl,s.same]

theorem check_diff (h : At v n a c) (k : At w n b c) :
    s.L (v-w) = s.L 0 ↔ s.val a = s.val b := s.check_zero (h.sub k)

theorem le_all (v : Change P) : s.L 0 ≤ s.L v := by
  obtain ⟨_,_,_,b,_,_,_,hv,_⟩ := chart 0 v 0
  rw [s.L_le,s.read (zero_at _ b) hv]
  unfold size
  rw [(s.same _ _).mpr rfl]
  exact bot_le

theorem even (v : Change P) : s.L (-v) = s.L v := by
  obtain ⟨_,_,_,_,_,_,h,_⟩ := chart v 0 0
  rw [le_antisymm_iff,s.L_le,s.L_le,s.read h.neg h,s.read h h.neg,← le_antisymm_iff]
  exact s.symm _ _

theorem twice (v w : Change P) : s.L (v+v) ≤ s.L (w+w) ↔ s.L v ≤ s.L w := by
  obtain ⟨_,_,_,_,_,_,h,k,_⟩ := chart v w 0
  rw [s.L_le,s.L_le,s.read h.double k.double,s.read h k]

theorem grow {v : Change P} (h : s.L v ≠ s.L 0) : s.L v < s.L (v+v) := by
  obtain ⟨_,o,a,_,_,_,e,_⟩ := chart v 0 0
  rw [lt_iff_le_not_ge,s.L_le,s.L_le,s.read (e.pad o) e.double,s.read e.double (e.pad o),
    ← lt_iff_le_not_ge]
  change s.d (s.j (s.val a) (s.val o)) (s.j (s.val o) (s.val o)) < s.d _ _
  rw [s.halve]
  exact s.smaller (mt (s.check_zero e).mpr h)

theorem eq_of_null (h : s.L (v-w) = s.L 0) : s.L v = s.L w := by
  obtain ⟨_,_,_,_,_,_,e,k,_⟩ := chart v w 0
  rw [le_antisymm_iff,s.L_le,s.L_le,s.read e k,s.read k e,← le_antisymm_iff]
  unfold size
  rw [(s.check_diff e k).mp h]

def kernel : AddSubgroup (Change P) where
  carrier := {x | s.L x = s.L 0}
  zero_mem' := rfl
  neg_mem' := fun {x} h => (s.even x).trans h
  add_mem' := by
    intro x y hx hy
    have e := s.eq_of_null (v := x+y) (w := y) (by rw [add_sub_cancel_right]; exact hx)
    exact e.trans hy

abbrev G := Change P ⧸ s.kernel

def length : s.G → Set (Change P) := Quotient.lift s.L (by
  intro x y h
  have he : s.L (-x+y) = s.L 0 := (QuotientAddGroup.eq (s := s.kernel)).mp (Quotient.sound h)
  rw [add_comm,← sub_eq_add_neg] at he
  exact (s.eq_of_null he).symm)

abbrev image : Change P →+ s.G := QuotientAddGroup.mk' s.kernel

theorem vanishes (x : Change P) : s.image x = 0 ↔ s.L x = s.L 0 := by
  rw [← map_zero s.image]
  change ((x : s.G) = ((0 : Change P) : s.G)) ↔ _
  rw [QuotientAddGroup.eq,add_zero]
  change s.L (-x) = s.L 0 ↔ _
  rw [s.even]

theorem separate (x : s.G) : s.length x = s.length 0 ↔ x = 0 := by
  refine QuotientAddGroup.induction_on x (fun v => ?_)
  exact (s.vanishes v).symm

end Stage
end ReasonSpace
