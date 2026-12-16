import ReasonSpace.Representation.Measurement.Signs

namespace ReasonSpace.OrderModel
variable {G R : Type*} [AddCommGroup G] [PartialOrder R] (m : OrderModel G R)
variable {x y u : G}

theorem positive (hu : u ≠ 0) : m.L 0 < m.L u := by
  by_contra h
  have a := m.grow hu
  have b := m.least u
  have e := le_antisymm (of_not_not (fun k => h (lt_of_le_not_ge b k))) b
  have f := (m.twice u 0).mpr e.le
  rw [add_zero] at f
  exact a.not_ge (f.trans b)

theorem double (x u : G) : m.B (x+x) u ↔ m.B x u := by
  by_cases hu : u = 0
  · simp [hu,B]
  have aux (v : G) (hv : v ≠ 0) : m.B (v+v) v ∧ ¬m.B (v+v) (-v) := by
    rw [m.flip]
    unfold B
    rw [add_sub_cancel_right,show v+v+v = (3:ℕ) • v by abel]
    exact ⟨(m.triple hv).le,(m.triple hv).not_ge⟩
  have diag (v : G) (hv : v ≠ 0) : m.B v v ∧ ¬m.B v (-v) := by
    rw [m.flip]
    unfold B
    rw [sub_self]
    exact ⟨m.least _,(m.positive (m.nonzero hv)).not_ge⟩
  have rev (a b : G) : m.B a (-b) ↔ m.B b (-a) := by
    rw [m.flip,m.flip,add_comm,← m.even (a-b),neg_sub]
  by_cases a : x = u
  · subst x; exact iff_of_true (aux _ hu).1 (diag _ hu).1
  by_cases b : x = -u
  · subst x
    have e := aux _ (neg_ne_zero.mpr hu)
    have f := diag _ (neg_ne_zero.mpr hu)
    rw [neg_neg] at e f
    exact iff_of_false e.2 f.2
  by_cases c : x+x = u
  · subst u
    have hx : x ≠ 0 := by intro e; simp [e] at hu
    rw [m.sym x]
    exact iff_of_true (diag _ hu).1 (aux _ hx).1
  by_cases d : x+x = -u
  · have hx : x ≠ 0 := by intro e; simp [e,hu] at d
    have e : u = -(x+x) := by rw [d,neg_neg]
    rw [e,rev x]
    exact iff_of_false (diag _ (m.nonzero hx)).2 (aux _ hx).2
  exact m.legal_double hu a b c d

theorem right_double (x u : G) : m.B x (u+u) ↔ m.B x u := by
  rw [m.sym,m.double,m.sym]

theorem pow (x u : G) (n : ℕ) : m.B x ((2^n:ℕ) • u) ↔ m.B x u := by
  induction n with
  | zero => simp
  | succ n ih => rw [pow_succ',mul_smul,two_nsmul,m.right_double,ih]

/-- Each of the finitely many forbidden coincidences excludes at most one
scale. Scaling alternatives instead of subjects avoids division on G. -/
theorem add (a : m.B x u) (b : m.B y u) : m.B (x+y) u := by
  classical
  by_cases e : u = 0
  · simp [e,B]
  let f := fun n : ℕ => m.L ((2^n:ℕ) • u)
  have inj : Function.Injective f := (m.pow_strict e).injective
  let bad : Set R := {m.L x,m.L y,m.L (x+y)}
  have fin : bad.Finite := by unfold bad; simp
  obtain ⟨n,hn⟩ : ∃ n, f n ∉ bad ∧ f (n+1) ∉ bad := by
    by_contra! h
    have k := (fin.preimage inj.injOn).union (fin.preimage (inj.comp Nat.succ_injective).injOn)
    apply Set.infinite_univ (α := ℕ)
    apply k.subset
    intro n _
    exact or_iff_not_imp_left.mpr (h n)
  let v := (2^n : ℕ) • u
  have hv : v ≠ 0 := m.torsion_free e (by positivity)
  have X : m.L v ≠ m.L x := fun h => hn.1 (by change m.L v ∈ bad; simp [bad,h])
  have Y : m.L v ≠ m.L y := fun h => hn.1 (by change m.L v ∈ bad; simp [bad,h])
  have Z : m.L (v+v) ≠ m.L (x+y) := by
    intro h
    apply hn.2
    unfold f
    rw [pow_succ',mul_smul,two_nsmul]
    change m.L (v+v) ∈ bad
    simp [bad,h]
  have ne {p q : G} (h : m.L q ≠ m.L p) : p ≠ q ∧ p ≠ -q :=
    ⟨fun k => h (congrArg m.L k.symm),fun k => h (by rw [k,m.even])⟩
  rw [← m.pow _ _ n, ← m.right_double]
  exact (m.agree hv (ne X).1 (ne X).2 (ne Y).1 (ne Y).2 (ne Z).1 (ne Z).2
    ((m.pow ..).mpr a) ((m.pow ..).mpr b)).1

theorem reverse (x u : G) : m.B (-x) u ↔ m.B x (-u) := by
  rw [m.flip]
  unfold B
  rw [show -x-u = -(x+u) by abel,show -x+u = -(x-u) by abel,m.even,m.even]

theorem strict_add (a : ¬m.B x (-u)) (b : m.B y u) : ¬m.B (x+y) (-u) := by
  intro h
  have k := m.add h ((m.reverse y (-u)).mpr (by simpa))
  rw [add_neg_cancel_right] at k
  exact a k

theorem natural (x u : G) {n : ℕ} (hn : n ≠ 0) : m.B (n • x) u ↔ m.B x u := by
  have aux (a b : G) (h : m.B a b) (k : ℕ) : m.B (k • a) b := by
    induction k with
    | zero => rw [zero_smul]; exact m.center _
    | succ k ih => rw [succ_nsmul]; exact m.add ih h
  refine ⟨?_,fun h => aux _ _ h _⟩
  intro h
  by_contra g
  have f := (m.flip x u).mpr ((m.total _ _).resolve_left g)
  cases n with
  | zero => contradiction
  | succ n =>
    rw [succ_nsmul,add_comm] at h
    exact m.strict_add (u := -u) (by simpa using g) (aux _ _ f n) (by simpa using h)

theorem scale (x y : G) {n : ℕ} (hn : n ≠ 0) :
    m.L (n • x) ≤ m.L (n • y) ↔ m.L x ≤ m.L y := by
  have e (a b : G) : m.B (a+b) (b-a) ↔ m.L a ≤ m.L b := by
    unfold B
    rw [show a+b-(b-a) = a+a by abel,show a+b+(b-a) = b+b by abel,m.twice]
  rw [← e,← nsmul_add,← nsmul_sub,m.natural _ _ hn,m.sym,m.natural _ _ hn,m.sym,e]

end ReasonSpace.OrderModel
