import GCDOptimum

/-! Two exterior helpers. Positions in these proofs are normalized by AB.
All moves are reflections, including the first placement of each helper.
The integer bracket labels belong to the prescription. -/

namespace GCDMediant

def Fixed (t x : ℝ) := x = 0 ∨ x = t ∨ x = 1

/-- Zero in a helper slot denotes absence before its creation. The W
slot is always negative after creation and the Y slot always above 1. -/
inductive Moves (t : ℝ) : ℝ → ℝ → ℝ → ℝ → Prop where
  | stay (w y : ℝ) : Moves t w y w y
  | wstep {w y p x u : ℝ} : Fixed t p → (Fixed t x ∨ (x = y ∧ 1 < y)) →
      u = 2*p - x → u < 0 → u ≠ w → Moves t w y u y
  | ystep {w y p x u : ℝ} : Fixed t p → (Fixed t x ∨ (x = w ∧ w < 0)) →
      u = 2*p - x → 1 < u → u ≠ y → Moves t w y w u
  | seq {w y w' y' v z : ℝ} : Moves t w y w' y' → Moves t w' y' v z → Moves t w y v z

theorem increase {t w y : ℝ} (ht : 0 < t) (hy : 1 < y) (hw : w ≠ -y) (i : ℕ) :
    ∃ v, Moves t w y v (y+2*i*t) ∧ (i = 0 → v = w) ∧ (0 < i → v = 2*t-(y+2*i*t)) := by
  induction i with
  | zero => exact ⟨w, by simpa using Moves.stay (t:=t) w y, by simp, by simp⟩
  | succ i ih =>
    obtain ⟨v,path,zero,prev⟩ := ih
    let z := y+2*i*t
    have above : 1 < z := by unfold z; nlinarith
    have diff : -z ≠ v := by
      by_cases h : i = 0
      · subst i
        simpa [z,zero rfl] using hw.symm
      · rw [prev (by omega)]
        unfold z
        linarith
    have one : Moves t v z (-z) z := .wstep (p:=0) (x:=z) (by simp [Fixed])
      (.inr ⟨rfl,above⟩) (by ring) (by linarith) diff
    have two : Moves t (-z) z (-z) (2*t+z) := .ystep (p:=t) (x:=-z)
      (by simp [Fixed]) (.inr ⟨rfl,by linarith⟩) (by ring) (by linarith) (by linarith)
    refine ⟨-z, ?_, by simp, ?_⟩
    · rw [show y+2*((i+1:ℕ):ℝ)*t = 2*t+z by unfold z; push_cast; ring]
      exact .seq path (.seq one two)
    · intro _
      unfold z
      push_cast
      ring

theorem decrease {t w y : ℝ} (hw : w ≠ 2-y) (i : ℕ) (hy : 1 < y-2*i) :
    ∃ v, Moves t w y v (y-2*i) ∧ (i = 0 → v = w) ∧ (0 < i → v = -(y-2*i)) := by
  induction i with
  | zero => exact ⟨w, by simpa using Moves.stay (t:=t) w y, by simp, by simp⟩
  | succ i ih =>
    push_cast at hy
    obtain ⟨v,path,zero,prev⟩ := ih (by linarith)
    let z := y-2*i
    have above : 3 < z := by unfold z; linarith
    have diff : 2-z ≠ v := by
      by_cases h : i = 0
      · subst i
        simpa [z,zero rfl] using hw.symm
      · rw [prev (by omega)]
        unfold z
        linarith
    have one : Moves t v z (2-z) z := .wstep (p:=1) (x:=z) (by simp [Fixed])
      (.inr ⟨rfl,by linarith⟩) (by ring) (by linarith) diff
    have two : Moves t (2-z) z (2-z) (z-2) := .ystep (p:=0) (x:=2-z)
      (by simp [Fixed]) (.inr ⟨rfl,by linarith⟩) (by ring) (by linarith) (by linarith)
    refine ⟨2-z, ?_, by simp, ?_⟩
    · rw [show y-2*((i+1:ℕ):ℝ) = z-2 by unfold z; push_cast; ring]
      exact .seq path (.seq one two)
    · intro _
      unfold z
      push_cast
      ring

/-- Reset is possible even after a miss on the lower side. -/
def Ready (t w y : ℝ) := (w = 0 ∧ y = 0) ∨ (w < -1 ∧ 1+2*t < y)

noncomputable def position (p q : ℕ) (t : ℝ) := 3+2*(q*t-p)

theorem probe {t w y : ℝ} {p q : ℕ} (ht : 0 < t) (lt : t < 1)
    (hp : 1 ≤ p) (hq : 2 ≤ q) (init : Ready t w y)
    (safe : 1+2*t < position p q t) :
    ∃ v, Moves t w y v (position p q t) ∧ Ready t v (position p q t) ∧
      (1 < p → v = -(position p q t)) := by
  have one : Moves t w y (-1) y := .wstep (p:=0) (x:=1) (by simp [Fixed])
    (.inl (by simp [Fixed])) (by norm_num) (by norm_num) (by rcases init with h|h <;> linarith [h.1])
  have two : Moves t (-1) y (-1) (1+2*t) := .ystep (p:=t) (x:=-1)
    (by simp [Fixed]) (.inr ⟨rfl,by norm_num⟩) (by ring) (by linarith)
    (by rcases init with h|h <;> linarith [h.2])
  obtain ⟨u,add,_,old⟩ := increase ht (y:=1+2*t) (w:=-1) (by linarith) (by linarith) (q-1)
  specialize old (by omega)
  have final : 1+2*t+2*((q-1:ℕ):ℝ)*t-2*((p-1:ℕ):ℝ) = position p q t := by
    rw [Nat.cast_sub hp, Nat.cast_sub (show 1 ≤ q by omega)]
    unfold position
    push_cast
    ring
  obtain ⟨v,sub,zero,prev⟩ := decrease (t:=t) (w:=u)
    (y:=1+2*t+2*((q-1:ℕ):ℝ)*t) (by linarith) (p-1) (by rw [final]; linarith)
  rw [final] at sub prev
  refine ⟨v,.seq one (.seq two (.seq add sub)),.inr ⟨?_,safe⟩, fun h => prev (by omega)⟩
  by_cases h : p=1
  · rw [zero (by omega),old]
    have positive : 0 < ((q-1:ℕ):ℝ) := by exact_mod_cast (show 0 < q-1 by omega)
    nlinarith [mul_pos positive ht]
  · rw [prev (by omega)]
    linarith

end GCDMediant

namespace GCDMediant

theorem finish {t z : ℝ} {k l : ℕ}
    (ht : 0 < t) (lt : t < 1) (hz : 0 < z) (odd : l%2=1) (unit : k*t = (l:ℝ)+z) :
    ∃ v, Moves t (-3) 3 v (1+z) := by
  have kpos : 2 ≤ k := by
    have hl : (1:ℝ) ≤ l := by exact_mod_cast (show 1 ≤ l by omega)
    by_contra! low
    have small : (k:ℝ) ≤ 1 := by exact_mod_cast (show k ≤ 1 by omega)
    nlinarith
  let y := 2+((k%2:ℕ):ℝ)*t
  have start : ∃ w, Moves t (-3) 3 w y ∧ w ≠ -y ∧ 1 < y := by
    rcases (show k%2=0 ∨ k%2=1 by omega) with even|odd
    · simp only [y,even,Nat.cast_zero,zero_mul,add_zero]
      exact ⟨-3, .ystep (p:=1) (x:=0) (by simp [Fixed]) (.inl (by simp [Fixed]))
        (by norm_num) (by norm_num) (by norm_num),by norm_num,by norm_num⟩
    · simp only [y,odd,Nat.cast_one,one_mul]
      have a : Moves t (-3) 3 (-t) 3 := .wstep (p:=0) (x:=t) (by simp [Fixed])
        (.inl (by simp [Fixed])) (by ring) (by linarith) (by linarith)
      have b : Moves t (-t) 3 (-t) (2+t) := .ystep (p:=1) (x:=-t) (by simp [Fixed])
        (.inr ⟨rfl,by linarith⟩) (by ring) (by linarith) (by linarith)
      exact ⟨-t,.seq a b,by linarith,by linarith⟩
  obtain ⟨w,path,diff,above⟩ := start
  obtain ⟨u,add,_,old⟩ := increase ht above diff (k/2)
  specialize old (by omega)
  have last : y+2*((k/2:ℕ):ℝ)*t-2*(((l+1)/2:ℕ):ℝ) = 1+z := by
    have one : ((k%2:ℕ):ℝ)+2*((k/2:ℕ):ℝ) = k := by exact_mod_cast (show k%2+2*(k/2)=k by omega)
    have two : 2*(((l+1)/2:ℕ):ℝ) = l+1 := by exact_mod_cast (show 2*((l+1)/2)=l+1 by omega)
    unfold y
    nlinarith [congrArg (fun r : ℝ => r*t) one]
  obtain ⟨v,sub,_⟩ := decrease (t:=t) (w:=u) (y:=y+2*((k/2:ℕ):ℝ)*t)
    (by linarith) ((l+1)/2) (by rw [last]; linarith)
  rw [last] at sub
  exact ⟨v,.seq path (.seq add sub)⟩

theorem denom_bound {a b c d m n : ℕ} (adj : b*c=a*d+1)
    (left : a*n < m*b) (right : m*d < c*n) : b+d ≤ n := by
  have h₁ := Nat.mul_le_mul_left d left
  have h₂ := Nat.mul_le_mul_left b right
  have h₃ := congrArg (fun x : ℕ => x*n) adj
  nlinarith

theorem safe_probe {a b p q : ℕ} {t : ℝ} (hb : a < b) (hq : 2 ≤ q)
    (adj : b*p=a*q+1) (left : (a:ℝ)<t*b) :
    1+2*t < position p q t := by
  have h₁ : (a:ℝ)+1 ≤ b := by exact_mod_cast hb
  have h₂ : (b:ℝ)*p = a*(q:ℝ)+1 := by exact_mod_cast adj
  have h₃ : (2:ℝ) ≤ q := by exact_mod_cast hq
  unfold position
  by_contra! bad
  have pos : (0:ℝ)<b := by linarith [Nat.cast_nonneg (α:=ℝ) a]
  nlinarith [mul_le_mul_of_nonneg_right bad pos.le,
    mul_lt_mul_of_pos_right left (by linarith : 0 < (q:ℝ)-1)]

/-- A branch compares YB with twice BA, then either recurs on
one bracket or reports AX or BY. No oracle for the ratio is used. -/
inductive Complete (t : ℝ) (n : ℕ) :
    ℕ → ℕ → ℕ → ℕ → ℝ → ℝ → Prop where
  | low {a b c d : ℕ} {w y u : ℝ} :
    Moves t w y u (position (a+c) (b+d) t) →
    1 < position (a+c) (b+d) t → position (a+c) (b+d) t - 1 < 2 →
    Complete t n a b (a+c) (b+d) u (position (a+c) (b+d) t) →
    Complete t n a b c d w y
  | high {a b c d : ℕ} {w y u : ℝ} :
    Moves t w y u (position (a+c) (b+d) t) →
    1 < position (a+c) (b+d) t → 2 < position (a+c) (b+d) t - 1 →
    Complete t n (a+c) (b+d) c d u (position (a+c) (b+d) t) →
    Complete t n a b c d w y
  | hit {a b c d : ℕ} {w y u : ℝ} :
    Moves t w y u (position (a+c) (b+d) t) → position (a+c) (b+d) t = 3 →
    ((a+c=1 ∧ t=1/n) ∨ (1<a+c ∧ ∃ v, Moves t u 3 v (1+1/n))) →
    Complete t n a b c d w y

theorem bracket {m n : ℕ} (cop : m.Coprime n) (mn : m < n) (pos : 0 < m)
    (a b c d : ℕ) (w y : ℝ) (ab : a < b) (cd : c ≤ d)
    (adj : b*c=a*d+1) (left : a*n < m*b) (right : m*d < c*n)
    (init : Ready (m/n:ℝ) w y) :
    Complete (m/n:ℝ) n a b c d w y := by
  have limit := denom_bound adj left right
  have cpos : 0 < c := Nat.pos_of_ne_zero (by intro h; simp [h] at right)
  have bp : 0 < b := by omega
  have dp : 0 < d := by omega
  have np : (0:ℝ)<n := by exact_mod_cast (show 0 < n by omega)
  have tp : (0:ℝ)<m/n := div_pos (by exact_mod_cast pos) np
  have lt : (m/n:ℝ)<1 := by rw [div_lt_iff₀ np,one_mul];exact_mod_cast mn
  have L : b*(a+c)=a*(b+d)+1 := by nlinarith
  have R : (b+d)*c=(a+c)*d+1 := by nlinarith
  have safe := safe_probe ab (by omega : 2≤b+d) L (t:=(m/n:ℝ)) (by
    rw [div_mul_eq_mul_div,lt_div_iff₀ np]
    exact_mod_cast left)
  obtain ⟨u,path,ready,last⟩ := probe tp lt (by omega : 1≤a+c) (by omega : 2≤b+d) init safe
  rcases lt_trichotomy (m*(b+d)) ((a+c)*n) with lo|eq|hi
  · have sign : ↑(b+d:ℕ)*(m/n:ℝ) < ↑(a+c:ℕ) := by
      rw [← mul_div_assoc,div_lt_iff₀ np,mul_comm]
      exact_mod_cast lo
    exact .low path (by linarith) (by unfold position;linarith)
      (bracket cop mn pos a b (a+c) (b+d) u _ ab (by omega) L left lo ready)
  · have div : n ∣ b+d := cop.symm.dvd_of_dvd_mul_left ⟨a+c, by nlinarith⟩
    have q : b+d=n := le_antisymm limit (Nat.le_of_dvd (by omega) div)
    have p : a+c=m := by rw [q,mul_comm m] at eq; nlinarith
    have Z : position (a+c) (b+d) (m/n:ℝ)=3 := by
      unfold position
      rw [p,q,mul_div_cancel₀ _ np.ne']
      ring
    refine .hit path Z ?_
    by_cases one : a+c=1
    · exact .inl ⟨one,by rw [← p,one]; norm_num⟩
    have gt : 1 < a+c := by omega
    specialize last gt
    rw [Z] at last
    rw [last]
    refine .inr ⟨gt,?_⟩
    obtain ⟨k,l,odd,det⟩ : ∃ k l : ℕ, l%2=1 ∧ k*m=l*n+1 := by
      rw [p,q] at L
      by_cases odd : a%2=1
      · exact ⟨b,a,odd,L⟩
      have mp : m%2=1 := by
        by_contra even
        have z := congrArg (fun i : ℕ => i%2) L
        change (b*m)%2 = (a*n+1)%2 at z
        rw [Nat.add_mod (a*n) 1, Nat.mul_mod b m, Nat.mul_mod a n,
          show m%2=0 by omega, show a%2=0 by omega] at z
        norm_num at z
      exact ⟨b+n,a+m,by omega,by nlinarith⟩
    refine finish (k:=k) (l:=l) tp lt (by positivity) odd ?_
    field_simp
    rw [Nat.mul_comm l n] at det
    exact_mod_cast det
  · have sign : ↑(a+c:ℕ) < ↑(b+d:ℕ)*(m/n:ℝ) := by
      rw [← mul_div_assoc,lt_div_iff₀ np,mul_comm (↑(b+d:ℕ):ℝ)]
      exact_mod_cast hi
    exact .high path (by linarith) (by unfold position;linarith)
      (bracket cop mn pos (a+c) (b+d) c d u _ (by omega) cd R hi right ready)
termination_by n+1-(b+d)
decreasing_by all_goals omega

theorem two_helpers {m n : ℕ} (cop : m.Coprime n) (mn : m<n) (pos : 0<m) :
    Complete (m/n:ℝ) n 0 1 1 1 0 0 :=
  bracket cop mn pos 0 1 1 1 0 0 (by decide) (by decide) (by decide)
    (by simpa) (by simpa) (.inl ⟨rfl,rfl⟩)

end GCDMediant
