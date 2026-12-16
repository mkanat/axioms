import Dyadic

/-! Affine comparisons. All integer labels in the constructions below
are part of the prescription. No runtime access to the ratio is used. -/

namespace GCDDyadic
noncomputable section

def wide (d i j : ℕ) (t : ℝ) := 1+2*((2:ℝ)^d+i*t-j)

theorem wide_bits {t : ℝ} (ht : 0 < t) (lt : t < 1)
    (d i j : ℕ) (bi : i < 2^d) (bj : j < 2^d) :
    ∃ v m, Path t (-1) 3 v (wide d i j t) m ∧ Safe v (wide d i j t) ∧ m ≤ 5*d ∧
      (i%2+j%2 ≠ 0 → v < -1) := by
  induction d generalizing i j with
  | zero =>
    rw [pow_zero] at bi bj
    rw [show i=0 by omega,show j=0 by omega]
    exact ⟨-1,0,by norm_num [wide];exact .nil _ _,by norm_num [wide,Safe],le_rfl,by simp⟩
  | succ d ih =>
    have h : (j:ℝ)<2^(d+1) := by exact_mod_cast bj
    have above : 1 < wide (d+1) i j t := by
      unfold wide
      have : 0 ≤ (i:ℝ)*t := by positivity
      linarith
    rw [pow_succ] at bi bj
    obtain ⟨v,m,path,safe,price,_⟩ := ih (i/2) (j/2) (by omega) (by omega)
    have eq : 2*wide d (i/2) (j/2) t-1+2*(i%2:ℕ)*t-2*(j%2:ℕ) = wide (d+1) i j t := by
      unfold wide
      rw [pow_succ]
      linear_combination -2*t*(split i) + 2*(split j)
    obtain ⟨u,more,done,last⟩ := step ht lt safe (s:=1) (by simp [Fixed]) (i%2) (j%2)
      (by omega) (by rw [eq];exact above)
    rw [eq] at more done
    exact ⟨u,_,.seq path more,done,by omega,last⟩

/-- After the first bisection the replaced slot is larger at every step. -/
theorem shrink {t w y : ℝ} (hy : 1 < y) (hw : w < 0 ∨ y < w) (d : ℕ) :
    ∃ v, Path t w y v (1+(y-1)/2^d) d ∧
      1 < 1+(y-1)/2^d ∧ (d ≠ 0 → 1+(y-1)/2^d < v) ∧ (d = 0 → v=w) := by
  induction d generalizing w y with
  | zero => exact ⟨w, by simpa using Path.nil (t:=t) w y,by simpa using hy,by simp,by simp⟩
  | succ d ih =>
    have a : Path t w y y ((y+1)/2) 1 := .half rfl (by linarith)
      (by rcases hw with h|h <;> linarith) (by linarith)
    obtain ⟨v,path,above,last,zero⟩ := ih (w:=y) (y:=(y+1)/2) (by linarith) (.inr (by linarith))
    rw [show 1+(y-1)/2^(d+1)=1+((y+1)/2-1)/2^d by rw [pow_succ];ring]
    refine ⟨v,by rw [Nat.add_comm]; exact .seq a path,above,?_,by simp⟩
    intro _
    by_cases e : d=0
    · subst d
      rw [zero rfl]
      norm_num
      linarith
    exact last e

def target (d p q : ℕ) (t : ℝ) := 3+2*(q*t-p)/2^d

/-- One test at any reduced ratio, safe even for unscored inputs far
from the requested pivot. Inputs w = y = 0 mean no slots created yet. -/
theorem wide_probe {w y t : ℝ} {p q d : ℕ} (ht : 0 < t) (lt : t < 1)
    (hy : y = 0 ∨ 1 < y) (hw : w ≠ -1) (h : y ≠ 3) (cop : p.Coprime q)
    (pq : p < q) (size : q < 2^d) :
    ∃ v m, Path t w y v (target d p q t) m ∧ 1 < target d p q t ∧
       target d p q t < v ∧ m ≤ 2+6*d := by
  have dp : d ≠ 0 := by intro e;rw [e,pow_zero] at size;omega
  have odd : q%2+p%2 ≠ 0 := by
    intro both
    have a : 2 ∣ p := Nat.dvd_of_mod_eq_zero (by omega)
    have b : 2 ∣ q := Nat.dvd_of_mod_eq_zero (by omega)
    have := Nat.dvd_gcd a b
    rw [cop] at this
    omega
  obtain ⟨v,m,path,safe,price,last⟩ := wide_bits ht lt d q p size (pq.trans size)
  obtain ⟨u,more,above,done,_⟩ := shrink (t:=t) (w:=v) safe.1 (.inl (by linarith [last odd])) d
  have eq : 1+(wide d q p t-1)/2^d = target d p q t := by
    unfold wide target
    field_simp
    ring
  rw [eq] at more above done
  exact ⟨u,_,.seq (.seq (reset hy hw h) path) more,above,done dp,by omega⟩

/-- The only branching observation. Since Y > 1, BY = Y - 1. -/
theorem observation (d p q : ℕ) (t : ℝ) :
    (target d p q t-1 < 2 ↔ q*t < p) ∧
    (target d p q t-1 = 2 ↔ q*t = p) ∧
    (2 < target d p q t-1 ↔ p < q*t) := by
  have h : (0:ℝ) < 2^d := by positivity
  unfold target
  refine ⟨?_,?_,?_⟩ <;> constructor <;> intro e
  all_goals
    field_simp at *
    linarith

/-- Moving from a normalized tie to the input of the unit construction. -/
theorem wide_finish {v : ℝ} {p q d : ℕ} (cop : p.Coprime q)
    (pos : 0 < p) (pq : p < q) (large : 3 < v) (size : q < 2^(d+1)) :
    ∃ u m, Path (p/q:ℝ) v 3 u (1+1/(q:ℝ)) m ∧ m ≤ 7*(d+1)+3 := by
  have a : Path (p/q:ℝ) v 3 (-1) 3 1 := .left (a:=0) (b:=1) (by simp [Fixed])
    (.inl (by simp [Fixed])) (by norm_num) (.inl (by norm_num)) (by linarith) (by norm_num)
  obtain ⟨u,m,path,price⟩ := finish cop pos pq (w:=-1) (by norm_num [Safe]) size
  exact ⟨u,_,.seq a path,by omega⟩

/-- At an affine read an isolated zero is unique unless the whole gap vanishes. -/
theorem unique_cut {a b x y : ℝ} (aff : a ≠ 0 ∨ b ≠ 0)
    (hx : a*x+b=0) (hy : a*y+b=0) : x=y := by
  have ha : a ≠ 0 := by
    intro h
    rw [h] at hx
    rcases aff with u|u
    · contradiction
    · apply u;linarith
  exact (mul_left_cancel₀ ha (by linarith))

/-- Capacity counts all histories with two continuing strict groups
and at most one isolated tie. -/
inductive Cuts : ℕ → ℕ → Prop where
  | empty (r : ℕ) : Cuts r 0
  | fork {r l u e : ℕ} : Cuts r l → Cuts r u → e ≤ 1 → Cuts (r+1) (l+u+e)

theorem capacity {r n : ℕ} (tree : Cuts r n) : n < 2^r := by
  induction tree with
  | empty => exact pow_pos (by decide) _
  | fork _ _ h l u => rw [pow_succ];omega

theorem medians (r n : ℕ) (b : n < 2^r) : Cuts r n := by
  induction r generalizing n with
  | zero => rw [pow_zero] at b;rw [show n=0 by omega];exact .empty _
  | succ r ih =>
    rw [pow_succ] at b
    by_cases e : n=0
    · subst n;exact .empty _
    have tree := Cuts.fork (ih (n/2) (by omega)) (ih ((n-1)/2) (by omega)) (e:=1) le_rfl
    rwa [show n/2+(n-1)/2+1=n by omega] at tree

theorem exact_capacity (r n : ℕ) : Cuts r n ↔ n < 2^r := ⟨capacity,medians r n⟩


/-- Guided search uses an ordinary comparison at offset two. -/
theorem guided_start {t : ℝ} (ht : 0 < t) (lt : t < 1) :
    Path t 0 0 (-1) (1+2*t) 2 ∧ Safe (-1) (1+2*t) ∧ 1+2*t<3 ∧
    Path t (-1) (1+2*t) (-1) 3 1 := by
  have a : Path t 0 0 (-1) 0 1 := .left (a:=0) (b:=1) (by simp [Fixed])
    (.inl (by simp [Fixed])) (by norm_num) (.inl (by norm_num)) (by norm_num) (by norm_num)
  have b : Path t (-1) 0 (-1) (1+2*t) 1 := .right (a:=t) (b:=-1) (by simp [Fixed])
    (.inr rfl) (by ring) (.inr (by linarith)) (by linarith) (by linarith)
  exact ⟨.seq a b,⟨by linarith,.inl le_rfl⟩,by linarith,
    .right (a:=1) (b:=-1) (by simp [Fixed]) (.inr rfl) (by norm_num)
      (.inr (by norm_num)) (by norm_num) (by linarith)⟩

theorem guided_transitions {w y t : ℝ} (safe : Safe w y) (big : y < 3) :
    (y < 2 → Path t w y y (2*y-1) 1 ∧ Safe y (2*y-1) ∧ 2*y-1 < 3 ∧ y ≠ -1) ∧
    (y = 2 → Path t w y y 3 1 ∧ Safe y 3) ∧
    (2 < y → ∃ v, Path t w y v (2*y-3) 3 ∧ Safe v (2*y-3) ∧ 2*y-3 < 3 ∧ v ≠ -1) := by
  obtain ⟨path,next⟩ := lower (t:=t) safe
  refine ⟨fun h => ⟨path,next,by linarith,by linarith [safe.1]⟩,?_,?_⟩
  · intro e
    rw [show 2*y-1=3 by linarith] at path next
    exact ⟨path,next⟩
  · intro h
    obtain ⟨v,more,_,last⟩ := subtract (t:=t) (w:=y) (y:=2*y-1)
      (by linarith) 1 (by norm_num;linarith)
    specialize last (by decide)
    norm_num at more last
    rw [show 2*y-1-2=2*y-3 by ring] at more
    exact ⟨v,.seq path more,⟨by linarith,.inl (by linarith)⟩,by linarith,by linarith⟩

/-- If the cheap pivot overfills a child, the median alternative still fits. -/
theorem choose_cut (l u e r : ℕ) (room : l+u+e < 2^(r+1)) :
    if max l u < 2^r then (Cuts r l ∧ Cuts r u) else Cuts (r+1) (l+u+e) := by
  split
  · next h => exact ⟨medians _ _ (lt_of_le_of_lt (le_max_left _ _) h),
                       medians _ _ (lt_of_le_of_lt (le_max_right _ _) h)⟩
  · exact medians _ _ room

end
end GCDDyadic
