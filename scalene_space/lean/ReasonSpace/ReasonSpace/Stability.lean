import ReasonSpace.SignLaw

namespace ReasonSpace
variable {G R : Type*} [AddCommGroup G] [PartialOrder R]

/-- The reduced, finite form of Stability, with denominators cleared. -/
def OrderModel.Stable (m : OrderModel G R) :=
  ∀ {x y}, x ≠ 0 → m.L x < m.L y →
    ∃ n : ℕ, 0 < n ∧ m.L ((n+1) • x) < m.L (n • y)

namespace Stage
variable {P E D : Type*} [LinearOrder D] [OrderBot D] [Nonempty P]
variable (s : Stage P E D)

def approach (o b : Term P) (k : ℕ) := (fun a => Term.joint a b)^[k] o

omit [Nonempty P] in
theorem approach_val (o b : Term P) (k : ℕ) :
    s.val (approach o b k) = (fun z => s.j z (s.val b))^[k] (s.val o) := by
  induction k with
  | zero => rfl
  | succ k ih =>
    unfold approach at *
    rw [Function.iterate_succ_apply',Function.iterate_succ_apply']
    exact congrArg (fun z => s.j z (s.val b)) ih

theorem repeat_double {v : Change P} {n : ℕ} {a o : Term P}
    (h : At v n a o) (k : ℕ) : At ((2^k:ℕ) • v) (n+k) a o := by
  induction k with
  | zero => simpa
  | succ k ih => rw [pow_succ',mul_smul,two_nsmul]; exact ih.double

theorem approach_at {v : Change P} {n : ℕ} {b o : Term P} (h : At v n b o) (k : ℕ) :
    At ((2^k-1:ℕ) • v) (n+k) (approach o b k) o := by
  induction k with
  | zero => simp [At,Represents,approach]
  | succ k ih =>
    have e : (2^k.succ-1:ℕ) = 2^k-1+2^k := by
      rw [pow_succ]
      have : 0 < (2:ℕ)^k := by positivity
      omega
    rw [e,add_smul]
    unfold approach
    rw [Function.iterate_succ_apply']
    exact align ih (repeat_double h k)

theorem stability : s.orderModel.Stable := by
  intro x y
  induction x using QuotientAddGroup.induction_on with
  | _ v =>
  induction y using QuotientAddGroup.induction_on with
  | _ w =>
  intro hx h
  obtain ⟨n,o,a,b,_,_,i,j,_⟩ := chart v w 0
  have ne : s.val o ≠ s.val a := Ne.symm (mt (s.check_zero i).mpr (mt (s.vanishes v).mpr hx))
  have k : s.size a o < s.size b o := by
    rw [lt_iff_le_not_ge,← s.read i j,← s.read j i,← s.L_le,← s.L_le,← lt_iff_le_not_ge]
    exact h
  unfold size at k
  rw [s.symm,s.symm (s.val b)] at k
  obtain ⟨l,hl,hh⟩ := s.stable ne k
  rw [← s.approach_val,s.symm,s.symm (s.val o)] at hh
  have he := repeat_double i l
  have hf := approach_at j l
  have g : s.L ((2^l:ℕ) • v) < s.L ((2^l-1:ℕ) • w) := by
    rw [lt_iff_le_not_ge,s.L_le,s.L_le,s.read he hf,s.read hf he,← lt_iff_le_not_ge]
    exact hh
  have t : (1:ℕ) < 2^l := one_lt_pow₀ (by decide) hl.ne'
  refine ⟨2^l-1, by omega, ?_⟩
  rw [Nat.sub_add_cancel t.le]
  change s.length ((2^l:ℕ) • s.image v) < s.length ((2^l-1:ℕ) • s.image w)
  rw [← map_nsmul,← map_nsmul]
  exact g

end Stage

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
