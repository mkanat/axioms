import ReasonProblem.Differences.Ends

/-! §3. Reading both parts of a stick by asking its two ends. -/
noncomputable section
open ReasonSpace ReasonSpace.Paper
namespace ReasonProblem.Differences
variable {I : Type*} [Fintype I] {s : Laws I} {a b d e f g : I}

abbrev changeOf (a d : I) := delta (atom a) (atom d)

/-- A dyadic share is realized by a finite Collection of the two ends. -/
private theorem shares (ad : a ≠ d) {n k : ℕ} (l : 0 < k) (r : k < 2^n) :
    ∃ t, Edge a d t ∧ delta (atom a) t = k • cut n (changeOf a d) ∧
      delta (atom d) t = -((2^n-k) • cut n (changeOf a d)) := by
  classical
  let w := changeOf a d
  let v := k • cut n w
  let t := atShift (atom a) v
  have eq : t = atom a + (share n * k) • (atom d - atom a) := by
    simp only [t,atShift,v,w,deltaEq (atom_valid a) (atom_valid d),
      AddSubgroup.coe_nsmul,cut_val,diff_eq,← Nat.cast_smul_eq_nsmul ℝ,smul_smul,mul_comm]
  have p : 0 < share n * k := mul_pos (share_pos n) (by exact_mod_cast l)
  have q : share n * k < 1 := by
    rw [share,inv_pow,inv_mul_lt_iff₀ (by positivity),mul_one]
    exact_mod_cast r
  have z : Valid t := by
    refine ⟨(tally I).add_mem (atom_valid a).count v.property.1,
      by simp [t,atShift,Finset.sum_add_distrib,v.property.2],fun i => ?_⟩
    rw [eq]
    change 0 ≤ atom a i + share n * k * (atom d i - atom a i)
    linarith [mul_nonneg (sub_nonneg.mpr q.le) ((atom_valid a).nn i),
      mul_nonneg p.le ((atom_valid d).nn i)]
  have h : Edge a d t := by
    refine ⟨z,?_,?_,?_⟩
    · rw [eq]; simp [ad.symm]; linarith
    · rw [eq]; simpa [ad] using p
    · intro i hi
      by_contra! no
      simp [eq,no.1.symm,no.2.symm] at hi
  have m : delta (atom a) t = v := by
    rw [deltaEq (atom_valid a) z]
    ext1
    simp [diff_eq,t,atShift]
  refine ⟨t,h,m,?_⟩
  rw [← deltaSub (atom_valid a) (atom_valid d) z,m]
  change v - w = -((2^n-k) • cut n w)
  have id : v + (2^n-k) • cut n w = w := by
    unfold v
    rw [← add_smul,Nat.add_sub_of_le r.le,cut_double]
  apply sub_eq_iff_eq_add.mpr
  rw [neg_add_eq_sub, eq_sub_iff_add_eq]
  exact id

variable (c : Base s)
abbrev degree (a d : I) := c.L (changeOf a d)
abbrev part (n k : ℕ) (a d : I) := c.L (k • cut n (changeOf a d))

theorem reverse (a b : I) : degree c b a = degree c a b :=
  flipRank c (atom_valid _) (atom_valid _)

theorem table (h : Stick s a b d) {n k : ℕ} (l : 0 < k) (r : k < 2^n) :
    (degree c a b < part c n k a d → part c n (2^n-k) a d < degree c b d) ∧
    (part c n k a d < degree c a b → degree c b d < part c n (2^n-k) a d) := by
  obtain ⟨t,i,j,m⟩ := shares h.ad l r
  have w := opposite c h i
  rw [flipRank c (atom_valid b) (atom_valid d)] at w
  unfold R at w
  rw [j,m,even] at w
  exact w

theorem proper (h : Stick s a b d) : degree c a b < degree c a d := by
  obtain ⟨n,p,q⟩ := ((tiny c (distinct c h.bd) (changeOf a d)).and
    (Filter.eventually_ge_atTop 1)).exists
  have m : 1 < 2^n := one_lt_pow₀ (by decide) (by omega)
  have z := table c h (show 0 < 2^n-1 by omega) (show 2^n-1 < 2^n by omega)
  apply strictOf c
  intro bad
  have k := trimLt c (distinct c h.ad) n
  rw [trimEq] at k
  have b := z.2 (k.trans_le bad)
  unfold part at b
  rw [show 2^n-(2^n-1) = 1 by omega,one_smul] at b
  exact b.not_ge p.le

theorem partLt {n k : ℕ} (p : 0 < k) (h : degree c a d < degree c e g) :
    part c n k a d < part c n k e g :=
  (multLt c _ _ p).mpr ((scaleLt c _ _ n).mpr h)

theorem partEq (n k : ℕ) (p : 0 < k) (h : degree c a d = degree c e g) :
    part c n k a d = part c n k e g := by
  apply le_antisymm
  · exact (mult c _ _ p).mpr ((scale c _ _ n).mpr h.le)
  · exact (mult c _ _ p).mpr ((scale c _ _ n).mpr h.ge)

theorem belowOne {n k : ℕ} (ad : a ≠ d) (h : part c n k a d < degree c a d) :
    k < 2^n := by
  apply (ray c (cutActive c (distinct c ad) n)).lt_iff_lt.mp
  rw [cut_double]
  exact h

theorem longer (p : Stick s a b d) (q : Stick s e f g)
    (h : degree c a b = degree c e f) (w : degree c a d < degree c e g) :
    degree c b d < degree c f g := by
  obtain ⟨n,k,hk,l,r⟩ := straddle c w (distinct c p.ab)
  have m := belowOne c p.ad (l.trans (proper c p))
  apply ((table c p hk m).2 l).trans
  apply (partLt c (show 0 < 2^n-k by omega) w).trans
  exact (table c q hk m).1 (h.ge.trans_lt r)

/-- Equal wholes rule out unequal first parts if the second parts agree. -/
theorem tied (p : Stick s a b d) (q : Stick s e f g)
    (w : degree c a d = degree c e g) (h : degree c b d = degree c f g) :
    degree c a b ≤ degree c e f := by
  by_contra bad
  obtain ⟨n,k,hk,l,r⟩ := grid c (strictOf c bad) (distinct c p.ad)
  have m := belowOne c p.ad (r.trans (proper c p))
  have i := (table c p hk m).2 r
  have j := (table c q hk m).1 (l.trans_le (partEq c n k hk w).le)
  rw [partEq c n _ (by omega) w,h] at i
  exact j.not_ge i.le

theorem compareRanks (p : Stick s a b d) (q : Stick s e f g)
    (h : degree c a b = degree c e f) :
    degree c a d ≤ degree c e g ↔ degree c b d ≤ degree c f g := by
  constructor
  · intro w
    rcases w.eq_or_lt with z|z
    · rw [reverse c d b,reverse c g f]
      apply tied c p.rev q.rev
      · rw [reverse c a d,reverse c e g,z]
      · rw [reverse c a b,reverse c e f,h]
    exact (longer c p q h z).le
  · intro w
    by_contra bad
    exact (longer c q p h.symm (strictOf c bad)).not_ge w

end ReasonProblem.Differences
