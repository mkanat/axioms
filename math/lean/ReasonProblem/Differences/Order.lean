import ReasonSpace.Representation.Measurement.LocalMeasure

/-! Appendix A.1–2. An order on changes, with no choice of unit.
Use the order lemmas in ReasonSpace directly. ProblemAudit checks that
no numerical measure from the same files enters the proof. -/
noncomputable section
open ReasonSpace ReasonSpace.Paper Filter
namespace ReasonProblem.Differences
variable {I : Type*} [Fintype I] {s : Laws I} {x y : G I} (c : Base s)

theorem total (x y : G I) : c.L x ≤ c.L y ∨ c.L y ≤ c.L x :=
  c.model.total (c.proj x) (c.proj y)

theorem strictOf (h : ¬ c.L y ≤ c.L x) : c.L x < c.L y :=
  lt_of_le_not_ge ((total c x y).resolve_right h) h

theorem bottom (x : G I) : c.L 0 ≤ c.L x := (c.L_le ..).mpr (c.least x)

theorem activeOf (h : c.L x < c.L y) : c.proj y ≠ 0 := by
  intro e
  apply h.not_ge
  change c.model.L (c.proj y) ≤ _
  rw [e]
  exact c.model.least (c.proj x)

theorem pos (h : c.proj x ≠ 0) : c.L 0 < c.L x := c.model.positive h

theorem even (x : G I) : c.L (-x) = c.L x := by
  change c.model.L (c.proj (-x)) = _
  rw [map_neg]
  exact c.model.even _

theorem mult (x y : G I) {n : ℕ} (hn : 0 < n) :
    c.L (n • x) ≤ c.L (n • y) ↔ c.L x ≤ c.L y := by
  have g := c.model.scale (c.proj x) (c.proj y) hn.ne'
  rw [← map_nsmul, ← map_nsmul] at g
  exact g

theorem multLt (x y : G I) {n : ℕ} (hn : 0 < n) :
    c.L (n • x) < c.L (n • y) ↔ c.L x < c.L y := by
  rw [lt_iff_le_not_ge, mult c _ _ hn, mult c _ _ hn, ← lt_iff_le_not_ge]

theorem scale (x y : G I) (n : ℕ) :
    c.L (cut n x) ≤ c.L (cut n y) ↔ c.L x ≤ c.L y := by
  rw [c.L_le, c.L_le, c.scale]

theorem scaleLt (x y : G I) (n : ℕ) :
    c.L (cut n x) < c.L (cut n y) ↔ c.L x < c.L y := by
  rw [lt_iff_le_not_ge, scale, scale, ← lt_iff_le_not_ge]

theorem cutActive (h : c.proj x ≠ 0) (n : ℕ) : c.proj (cut n x) ≠ 0 := by
  intro e
  apply h
  rw [← cut_double n x, map_nsmul, e, smul_zero]

theorem ray (h : c.proj x ≠ 0) : StrictMono (fun k : ℕ => c.L (k • x)) := by
  intro i j ij
  have g := c.model.ray h ij
  simp only [← map_nsmul] at g
  exact g

theorem bound (hx : c.proj x ≠ 0) (y : G I) : ∃ n : ℕ, c.L y < c.L (n • x) := by
  obtain ⟨n,h⟩ := c.model.cofinal c.stable hx (c.proj y)
  rw [← map_nsmul] at h
  exact ⟨n,h⟩

theorem tiny (hx : c.proj x ≠ 0) (y : G I) :
    ∀ᶠ n in atTop, c.L (cut n y) < c.L x := by
  obtain ⟨m,hm⟩ := bound c hx y
  filter_upwards [eventually_ge_atTop m] with n hn
  have g := hm.trans_le ((ray c hx).monotone (show m ≤ 2^n by
    exact hn.trans (Nat.lt_two_pow_self).le))
  apply (multLt c _ _ (show 0 < 2^n by positivity)).mp
  rwa [cut_double]

theorem trimEq (x : G I) (j : ℕ) : x - cut j x = (2^j-1 : ℕ) • cut j x := by
  symm
  apply eq_sub_iff_add_eq.mpr
  rw [← succ_nsmul,Nat.sub_add_cancel (by positivity : 0 < 2^j),cut_double]

theorem trimLt (h : c.proj x ≠ 0) (j : ℕ) : c.L (x - cut j x) < c.L x := by
  rw [trimEq]
  have g := ray c (cutActive c h j) (show 2^j-1 < 2^j from Nat.sub_lt (by positivity) (by decide))
  simpa only [cut_double] using g

theorem shrink (h : c.L x < c.L y) :
    ∃ j : ℕ, 0 < j ∧ c.L x < c.L (y - cut j y) := by
  by_cases z : c.proj x = 0
  · refine ⟨1, by decide, ?_⟩
    rw [trimEq, show (2^1-1:ℕ) = 1 by decide, one_smul]
    change c.model.L (c.proj x) < _
    rw [z]
    exact c.model.positive (cutActive c (activeOf c h) 1)
  -- Stability gives (m+1)x < my. Choose a power of two at least m+1.
  obtain ⟨m,_,g⟩ := c.stable_raw z (mt (c.L_le ..).mpr h.not_ge)
  let j := m+1
  have big : m+1 ≤ 2^j := Nat.lt_two_pow_self.le
  refine ⟨j,Nat.succ_pos _,(multLt c _ _ (Nat.succ_pos m)).mp ?_⟩
  apply (strictOf c (mt (c.L_le ..).mp g)).trans_le
  rw [trimEq,smul_smul]
  have eq : m • y = (m*2^j) • cut j y := by rw [← smul_smul,cut_double]
  rw [eq]
  apply (ray c (cutActive c (activeOf c h) j)).monotone
  rw [Nat.mul_sub,Nat.mul_one,Nat.succ_mul]
  omega

/-- The first step on a sufficiently fine grid that clears x still lies below y. -/
theorem grid {u : G I} (h : c.L x < c.L y) (hu : c.proj u ≠ 0) :
    ∃ n k : ℕ, 0 < k ∧ c.L x < c.L (k • cut n u) ∧ c.L (k • cut n u) < c.L y := by
  classical
  obtain ⟨j,hj,hg⟩ := shrink c h
  obtain ⟨n,hn⟩ := (tiny c (cutActive c (activeOf c h) j) u).exists
  let d := cut n u
  have hd := cutActive c hu n
  have ex : ∃ k : ℕ, c.L x < c.L (k • d) := bound c hd x
  let k := Nat.find ex
  have hk : c.L x < c.L (k • d) := Nat.find_spec ex
  have kp : 0 < k := Nat.pos_of_ne_zero fun e => hk.not_ge (by rw [e,zero_smul]; exact bottom c _)
  refine ⟨n,k,kp,hk,strictOf c ?_⟩
  intro bad
  let m := 2^j
  have hm : 1 < m := one_lt_pow₀ (by decide) hj.ne'
  have small : c.L (m • d) < c.L y := by
    have a := (multLt c _ _ (show 0 < 2^j by positivity)).mpr hn
    rwa [cut_double] at a
  have mk : m < k := (ray c hd).lt_iff_lt.mp (small.trans_le bad)
  apply Nat.find_min ex (show k-1 < k by omega)
  apply hg.trans
  apply (multLt c _ _ (show 0 < m by omega)).mp
  have eq : m • (y - cut j y) = (m-1) • y := by
    rw [trimEq, smul_comm, cut_double]
  rw [eq]
  apply ((mult c _ _ (show 0 < m-1 by omega)).mpr bad).trans_lt
  rw [smul_smul,smul_smul]
  apply ray c hd
  rw [Nat.sub_mul,Nat.mul_sub,one_mul,mul_one]
  have : k ≤ m*k := Nat.le_mul_of_pos_left k (by omega)
  omega

/-- One scale separates two ranks on opposite sides of an arbitrary positive rank. -/
theorem straddle {u : G I} (h : c.L x < c.L y) (hu : c.proj u ≠ 0) :
    ∃ n k : ℕ, 0 < k ∧ c.L (k • cut n x) < c.L u ∧ c.L u < c.L (k • cut n y) := by
  by_cases z : c.proj x = 0
  · obtain ⟨k,hk⟩ := bound c (activeOf c h) u
    refine ⟨0,k,Nat.pos_of_ne_zero (fun e => hk.not_ge (by rw [e,zero_smul]; exact bottom c _)),?_,hk⟩
    change c.model.L (c.proj (k • x)) < _
    rw [map_nsmul,z,smul_zero]
    exact c.model.positive hu
  obtain ⟨j,hj,hg⟩ := shrink c h
  obtain ⟨n,k,hk,a,b⟩ := grid c (trimLt c hu j) z
  refine ⟨n,k,hk,b,?_⟩
  have e := a.trans ((multLt c _ _ hk).mpr ((scaleLt c _ _ n).mpr hg))
  have m : 1 < 2^j := one_lt_pow₀ (by decide) hj.ne'
  rw [trimEq,trimEq,cut_nat,smul_comm k,cut_cut,Nat.add_comm n j,← cut_cut,← cut_nat j k,
    multLt c _ _ (show 0 < 2^j-1 by omega),scaleLt] at e
  exact e

end ReasonProblem.Differences
