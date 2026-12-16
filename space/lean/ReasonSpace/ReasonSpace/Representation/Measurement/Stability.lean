import ReasonSpace.Representation.Measurement.SignLaw

namespace ReasonSpace
variable {G R : Type*} [AddCommGroup G] [PartialOrder R]

/-- The reduced, finite form of Stability, with denominators cleared. -/
def OrderModel.Stable (m : OrderModel G R) :=
  ∀ {x y}, x ≠ 0 → m.L x < m.L y →
    ∃ n : ℕ, 0 < n ∧ m.L ((n+1) • x) < m.L (n • y)

namespace OrderModel
variable (m : OrderModel G R)

theorem positive_sign {x : G} (h : x ≠ 0) : ¬ m.B x (-x) := by
  rw [m.flip,sub_self]
  exact (m.positive (m.nonzero h)).not_ge

theorem prefer (a b : G) : m.B (a+b) (b-a) ↔ m.L a ≤ m.L b := by
  unfold B
  rw [show a+b-(b-a) = a+a by abel,show a+b+(b-a) = b+b by abel,m.twice]

theorem along (z t : G) (n : ℕ) (hn : n ≠ 0) (h : m.L (z-n • t) ≤ m.L z) :
    m.B (z-n • t+z) t := by
  rw [← m.prefer,sub_sub_cancel,m.sym,m.natural _ _ hn,m.sym] at h
  exact h

theorem no_peak (z t : G) (p q : ℕ) (hp : p ≠ 0) (hq : q ≠ 0) :
    m.L z ≤ m.L (z-p • t) ∨ m.L z ≤ m.L (z+q • t) := by
  by_cases h : m.L z ≤ m.L (z-p • t)
  · exact .inl h
  have a := m.along z t p hp ((m.total _ _).resolve_right h)
  have d : m.B ((p+q) • t) t := by
    rw [m.natural _ _ (by omega)]
    unfold B
    rw [sub_self]
    exact m.least _
  right
  rw [← m.prefer,add_sub_cancel_left,m.sym,m.natural _ _ hq,m.sym]
  convert m.add a d using 1
  rw [add_smul];abel

theorem move {u : G} (hu : u ≠ 0) {v : G} (h : m.B v u) : m.L v < m.L (v+u) := by
  have d := m.strict_add (m.positive_sign hu) ((m.double v u).mpr h)
  rw [m.flip, show u+(v+v)+u = (v+u)+(v+u) by abel,
    show u+(v+v)-u = v+v by abel,m.twice] at d
  exact lt_of_le_not_ge ((m.total _ _).resolve_right d) d

theorem reach (st : m.Stable) {u v : G} (hu : u ≠ 0) (hv : v ≠ 0) (h : m.B v u) :
    ∃ n : ℕ, m.L v < m.L (n • u) := by
  obtain ⟨n,hn,g⟩ := st hv (m.move hu h)
  have f := m.no_peak (n • (v+u)) (n • u-v) 1 n (by decide) hn.ne'
  rw [one_smul, show n • (v+u)-(n • u-v) = (n+1) • v by rw [smul_add,succ_nsmul];abel,
    show n • (v+u)+n • (n • u-v) = (n+1) • (n • u) by
      rw [smul_add,smul_sub,succ_nsmul];abel] at f
  have k := g.trans_le (f.resolve_left g.not_ge)
  rw [lt_iff_le_not_ge,m.scale _ _ (Nat.succ_ne_zero _),m.scale _ _ (Nat.succ_ne_zero _),
    ← lt_iff_le_not_ge] at k
  exact ⟨n,k⟩

theorem cofinal (st : m.Stable) {u : G} (hu : u ≠ 0) (v : G) :
    ∃ n : ℕ, m.L v < m.L (n • u) := by
  by_cases hv : v = 0
  · exact ⟨1,by rw [hv,one_smul];exact m.positive hu⟩
  rcases m.total (v-u) (v+u) with h|h
  · exact m.reach st hu hv h
  obtain ⟨n,k⟩ := m.reach st (neg_ne_zero.mpr hu) hv ((m.flip v u).mpr h)
  rw [smul_neg,m.even] at k
  exact ⟨n,k⟩

end OrderModel
end ReasonSpace
