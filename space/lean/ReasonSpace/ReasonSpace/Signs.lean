import ReasonSpace.Agreement

namespace ReasonSpace.OrderModel
variable {G R : Type*} [AddCommGroup G] [PartialOrder R] (m : OrderModel G R)
variable {x y u : G}

/-- The nonnegative sign in the derived order of §19. -/
def B (x u : G) := m.L (x-u) ≤ m.L (x+u)

theorem flip (x u : G) : m.B x (-u) ↔ m.L (x+u) ≤ m.L (x-u) := by
  simp only [B, neg_neg, sub_eq_add_neg]

theorem sym (x u : G) : m.B x u ↔ m.B u x := by
  unfold B
  rw [← m.even (x-u), neg_sub, add_comm]

theorem center (u : G) : m.B 0 u := by simp [B,m.even]

include m
theorem nonzero (hu : u ≠ 0) : u+u ≠ 0 := by
  intro e
  have h := m.grow hu
  rw [e] at h
  exact h.not_ge (m.least _)

theorem pow_strict (hu : u ≠ 0) :
    StrictMono (fun n : ℕ => m.L ((2^n : ℕ) • u)) := by
  have pos (n : ℕ) : (2^n : ℕ) • u ≠ 0 := by
    induction n with
    | zero => simpa
    | succ n ih => rw [pow_succ', mul_smul,two_nsmul]; exact m.nonzero ih
  apply strictMono_nat_of_lt_succ
  intro n
  rw [pow_succ',mul_smul,two_nsmul]
  exact m.grow (pos n)

theorem torsion_free (hu : u ≠ 0) {n : ℕ} (hn : n ≠ 0) : n • u ≠ 0 := by
  intro h
  have f := (Set.finite_Iio n).image (fun k : ℕ => m.L (k • u))
  apply (Set.infinite_range_of_injective (m.pow_strict hu).injective)
  apply f.subset
  rintro _ ⟨k,rfl⟩
  refine ⟨2^k % n, Nat.mod_lt _ (Nat.pos_of_ne_zero hn), ?_⟩
  dsimp
  conv_rhs => rw [← Nat.mod_add_div (2^k) n,add_smul,mul_comm n,mul_smul,h,smul_zero,add_zero]

theorem distinct (hu : u ≠ 0) {i j : ℕ} (h : i ≠ j) : i • u ≠ j • u := by
  have f {a b : ℕ} (hab : a < b) : a • u ≠ b • u := by
    intro e
    apply m.torsion_free hu (n := b-a) (by omega)
    have k : (b-a) • u + a • u = a • u := by rw [← add_smul,Nat.sub_add_cancel hab.le,← e]
    exact add_right_cancel (k.trans (zero_add _).symm)
  rcases lt_or_gt_of_ne h with e|e
  · exact f e
  · exact (f e).symm

theorem legal_double (hu : u ≠ 0) (a : x ≠ u) (b : x ≠ -u)
    (c : x+x ≠ u) (d : x+x ≠ -u) : m.B (x+x) u ↔ m.B x u := by
  have ne {v w : G} (h : v ≠ w) : v+v ≠ w+w := by
    intro e
    exact m.nonzero (sub_ne_zero.mpr h) (by rw [show v-w+(v-w) = v+v-(w+w) by abel,e,sub_self])
  have h := m.agree hu c d hu.symm (Ne.symm (neg_ne_zero.mpr hu))
    (by rw [add_zero]; exact ne a) (by rw [add_zero,neg_add];exact ne b)
  have k := m.agree (neg_ne_zero.mpr hu) d (by simpa) (Ne.symm (neg_ne_zero.mpr hu))
    (by simpa using hu.symm) (by rw [add_zero]; exact ne b)
    (by rw [add_zero,neg_add,neg_neg];exact ne a)
  constructor
  · intro e
    have g := (h e (m.center _)).1
    rw [add_zero,show x+x-(u+u) = x-u+(x-u) by abel,
      show x+x+(u+u) = x+u+(x+u) by abel,m.twice] at g
    exact g
  · intro e
    rcases m.total (x+x-u) (x+x+u) with f|f
    · exact f
    by_contra z
    have st : m.L (x+x- -u) < m.L (x+x+ -u) := by
      rw [sub_neg_eq_add,← sub_eq_add_neg]; exact lt_of_le_not_ge f z
    have g := (k st.le (m.center _)).2 st
    rw [add_zero,← neg_add,sub_neg_eq_add,← sub_eq_add_neg,
      show x+x-(u+u) = x-u+(x-u) by abel,show x+x+(u+u) = x+u+(x+u) by abel] at g
    exact g.not_ge ((m.twice ..).mpr e)

theorem num_double (hu : u ≠ 0) (i j : ℕ) (hj : j ≠ 0)
    (a : i ≠ j) (b : i+i ≠ j) : m.B ((i+i) • u) (j • u) ↔ m.B (i • u) (j • u) := by
  have f (k : ℕ) : k • u ≠ -(j • u) := by
    intro e
    exact m.torsion_free hu (n := k+j) (by omega) (by rw [add_smul,e,neg_add_cancel])
  rw [add_smul]
  exact m.legal_double (m.torsion_free hu hj) (m.distinct hu a) (f _)
    (by rw [← add_smul];exact m.distinct hu b) (by rw [← add_smul];exact f _)

theorem scale_both (x u : G) : m.B (x+x) (u+u) ↔ m.B x u := by
  unfold B
  rw [show x+x-(u+u) = x-u+(x-u) by abel,show x+x+(u+u) = x+u+(x+u) by abel,m.twice]

/-- The skipped diagonal. If 3u were no larger than u, subjects 4u and
2u would both weakly prefer -8u. But 3u strictly prefers 8u. -/
theorem triple (hu : u ≠ 0) : m.L u < m.L ((3:ℕ) • u) := by
  by_contra h
  have a : m.B ((2:ℕ) • u) (-u) := by
    rw [m.flip,two_nsmul,add_sub_cancel_right,show u+u+u = (3:ℕ) • u by abel]
    rcases m.total u ((3:ℕ) • u) with e|e
    · exact of_not_not (fun g => h (lt_of_le_not_ge e g))
    · exact e
  have f (i j : ℕ) (hj : j ≠ 0) (ij : i ≠ j) (ij' : i+i ≠ j) :
      m.B ((i+i) • u) (-(j • u)) ↔ m.B (i • u) (-(j • u)) := by
    have eq (z v : G) : m.B z (-v) ↔ m.B (-z) v := by
      rw [m.flip]
      unfold B
      rw [show -z-v = -(z+v) by abel,show -z+v = -(z-v) by abel,m.even,m.even]
    rw [eq,eq,← smul_neg,← smul_neg]
    have ne (k : ℕ) : k • (-u) ≠ j • u := by
      rw [smul_neg]
      intro e
      apply m.torsion_free hu (n := k+j) (by omega)
      rw [add_smul,← e,add_neg_cancel]
    rw [add_smul]
    exact m.legal_double (m.torsion_free hu hj) (ne i)
      (by rw [smul_neg];exact neg_injective.ne (m.distinct hu ij))
      (by rw [← add_smul]; exact ne _)
      (by rw [← add_smul,smul_neg];exact neg_injective.ne (m.distinct hu ij'))
  have flip_sym (z v : G) : m.B z (-v) ↔ m.B v (-z) := by
    rw [m.flip,m.flip,add_comm,← m.even (z-v),neg_sub]
  have scale (i j : ℕ) : m.B ((i+i) • u) (-((j+j) • u)) ↔ m.B (i • u) (-(j • u)) := by
    rw [add_smul,add_smul,neg_add,m.scale_both]
  have p : m.B ((4:ℕ) • u) (-((8:ℕ) • u)) := by
    rw [scale 2 4,scale 1 2,one_smul,flip_sym]
    exact a
  have q := (f 2 8 (by decide) (by decide) (by decide)).mp p
  have plus (i j : ℕ) (hj : j ≠ 0) : i • u ≠ -(j • u) := by
    intro e
    exact m.torsion_free hu (n := i+j) (by omega) (by rw [add_smul,e,neg_add_cancel])
  have g := (m.agree (neg_ne_zero.mpr (m.torsion_free hu (n := 8) (by decide)))
    (plus 4 8 (by decide)) (by rw [neg_neg]; exact m.distinct hu (by decide))
    (plus 2 8 (by decide)) (by rw [neg_neg]; exact m.distinct hu (by decide))
    (by rw [← neg_add,← add_smul,← add_smul];exact plus _ _ (by decide))
    (by rw [← neg_add,neg_neg,← add_smul,← add_smul];exact m.distinct hu (by decide)) p q).1
  rw [← add_smul,← neg_add,← add_smul] at g
  have j := (scale 3 8).mp g
  have k := (f 3 8 (by decide) (by decide) (by decide)).mpr j
  have l := (scale 3 4).mp k
  have t := (f 3 4 (by decide) (by decide) (by decide)).mpr l
  have w := (scale 3 2).mp t
  have e := (f 3 2 (by decide) (by decide) (by decide)).mpr w
  have z := (scale 3 1).mp e
  rw [one_smul,m.flip,show (3:ℕ) • u + u = (u+u)+(u+u) by abel,
    show (3:ℕ) • u - u = u+u by abel] at z
  exact (m.grow (m.nonzero hu)).not_ge z

end ReasonSpace.OrderModel
