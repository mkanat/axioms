import GCDOptimum

/-! Binary probes on the input line. The active and idle roles can be
exchanged after a placement. Every constructor below either installs a
reflection in a vacant slot or takes the midpoint with B. -/

namespace GCDDyadic
noncomputable section

def Fixed (t x : ℝ) := x = 0 ∨ x = t ∨ x = 1
def Safe (w y : ℝ) := 1 < y ∧ (w ≤ -1 ∨ (1 < w ∧ w < y))
def Exterior (x : ℝ) := x < 0 ∨ 1 < x

/-- The initial zeroes stand for empty slots. Count placements, including
both creations. In 'double' and 'half' the previous active slot becomes idle. -/
inductive Path (t : ℝ) : ℝ → ℝ → ℝ → ℝ → ℕ → Prop where
  | nil (w y : ℝ) : Path t w y w y 0
  | left {w y x a b : ℝ} : Fixed t a → (Fixed t b ∨ b = y) →
      x = 2*a-b → Exterior x → x ≠ w → x ≠ y → Path t w y x y 1
  | right {w y x a b : ℝ} : Fixed t a → (Fixed t b ∨ b = w) →
      x = 2*a-b → Exterior x → x ≠ w → x ≠ y → Path t w y w x 1
  | double {w y x b : ℝ} : Fixed t b → x = 2*y-b → 1 < x →
      x ≠ w → x ≠ y → Path t w y y x 1
  | half {w y x : ℝ} : x = (y+1)/2 → 1 < x → x ≠ w → x ≠ y → Path t w y y x 1
  | seq {w y u z v x : ℝ} {m n : ℕ} : Path t w y u z m → Path t u z v x n →
      Path t w y v x (m+n)

theorem reset {w y t : ℝ} (hy : y = 0 ∨ 1 < y) (hw : w ≠ -1) (h : y ≠ 3) :
    Path t w y (-1) 3 2 := by
  have a : Path t w y (-1) y 1 := .left (a:=0) (b:=1) (by simp [Fixed])
    (.inl (by simp [Fixed])) (by norm_num) (.inl (by norm_num)) hw.symm
    (by rcases hy with e|e <;> linarith)
  have b : Path t (-1) y (-1) 3 1 := .right (a:=1) (b:=-1) (by simp [Fixed])
    (.inr rfl) (by norm_num) (.inr (by norm_num)) (by norm_num) h.symm
  exact .seq a b

theorem start {t : ℝ} (ht : 0 < t) :
    Path t 0 0 (-(1+2*t)) (1+4*t) 4 ∧ Safe (-(1+2*t)) (1+4*t) := by
  have a : Path t 0 0 (-1) 0 1 := .left (a:=0) (b:=1) (by simp [Fixed])
    (.inl (by simp [Fixed])) (by norm_num) (.inl (by norm_num)) (by norm_num) (by norm_num)
  have b : Path t (-1) 0 (-1) (1+2*t) 1 := .right (a:=t) (b:=-1) (by simp [Fixed])
    (.inr rfl) (by ring) (.inr (by linarith)) (by linarith) (by linarith)
  have c : Path t (-1) (1+2*t) (-(1+2*t)) (1+2*t) 1 :=
    .left (a:=0) (b:=1+2*t) (by simp [Fixed]) (.inr rfl) (by ring)
      (.inl (by linarith)) (by linarith) (by linarith)
  have d : Path t (-(1+2*t)) (1+2*t) (-(1+2*t)) (1+4*t) 1 :=
    .right (a:=t) (b:=-(1+2*t)) (by simp [Fixed]) (.inr rfl) (by ring)
      (.inr (by linarith)) (by linarith) (by linarith)
  exact ⟨.seq (.seq a b) (.seq c d), ⟨by linarith,.inl (by linarith)⟩⟩

/-- An arbitrary number of legal two-reflection decrements. -/
theorem subtract {w y t : ℝ} (h : w ≠ 2-y) (n : ℕ) (bound : 1 < y-2*n) :
    ∃ v, Path t w y v (y-2*n) (2*n) ∧ (n = 0 → v = w) ∧ (n ≠ 0 → v = -(y-2*n)) := by
  induction n with
  | zero => exact ⟨w, by simpa using Path.nil (t:=t) w y, by simp, by simp⟩
  | succ n ih =>
    push_cast at bound
    obtain ⟨v,path,zero,nonzero⟩ := ih (by linarith)
    let z := y-2*n
    have big : 3 < z := by unfold z; linarith
    have diff : 2-z ≠ v := by
      by_cases e : n = 0
      · simpa [z,e,zero e] using h.symm
      · rw [nonzero e]; unfold z; linarith
    have a : Path t v z (2-z) z 1 := .left (a:=1) (b:=z) (by simp [Fixed]) (.inr rfl)
      (by ring) (.inl (by linarith)) diff (by linarith)
    have b : Path t (2-z) z (2-z) (z-2) 1 := .right (a:=0) (b:=2-z) (by simp [Fixed])
      (.inr rfl) (by ring) (.inr (by linarith)) (by linarith) (by linarith)
    refine ⟨2-z, ?_, by simp, ?_⟩
    · rw [show y-2*((n+1:ℕ):ℝ) = z-2 by unfold z; push_cast; ring, Nat.mul_succ]
      exact .seq path (.seq a b)
    · intro _
      unfold z; push_cast; ring

/-- One binary digit. 'bit' selects a translation by twice AX. -/
theorem step {t w y s : ℝ} (ht : 0 < t) (lt : t < 1) (safe : Safe w y)
    (src : Fixed t s) (bit n : ℕ) (small : bit ≤ 1)
    (endpt : 1 < 2*y-s+2*bit*t-2*n) :
    ∃ v, Path t w y v (2*y-s+2*bit*t-2*n) (1+2*bit+2*n) ∧
      Safe v (2*y-s+2*bit*t-2*n) ∧ (bit+n ≠ 0 → v < -1) := by
  have above := safe.1
  have sl : s ≤ 1 := by rcases src with e|e|e <;> linarith
  let z := 2*y-s
  have zy : y < z := by unfold z; linarith
  have d : Path t w y y z 1 := .double src rfl (by linarith)
    (by rcases safe.2 with a|⟨_,a⟩ <;> linarith) (by linarith)
  have mid : ∃ u, Path t y z u (z+2*bit*t) (2*bit) ∧
      (bit=0 → u=y) ∧ (bit≠0 → u= -z) := by
    interval_cases bit
    · exact ⟨y,by simpa using Path.nil (t:=t) y z, by simp, by simp⟩
    · have a : Path t y z (-z) z 1 := .left (a:=0) (b:=z) (by simp [Fixed])
        (.inr rfl) (by ring) (.inl (by linarith)) (by linarith) (by linarith)
      have b : Path t (-z) z (-z) (z+2*t) 1 := .right (a:=t) (b:=-z) (by simp [Fixed])
        (.inr rfl) (by ring) (.inr (by linarith)) (by linarith) (by linarith)
      exact ⟨-z,by simpa using Path.seq a b,by simp,by simp⟩
  obtain ⟨u,path,zero,nz⟩ := mid
  have diff : u ≠ 2-(z+2*bit*t) := by
    by_cases e : bit=0
    · rw [zero e,e]; push_cast; linarith
    · rw [nz e,show bit=1 by omega]; push_cast; linarith
  obtain ⟨v,final,none,some⟩ := subtract (t:=t) diff n endpt
  refine ⟨v,.seq (.seq d path) final, ?_⟩
  change 1 < z+2*bit*t-2*n at endpt
  change Safe v (z+2*bit*t-2*n) ∧ _
  by_cases e : n=0
  · rw [none e,e]
    by_cases f : bit=0
    · rw [zero f,f]
      exact ⟨⟨by simp; linarith,.inr ⟨above,by simp; linarith⟩⟩,by simp⟩
    · rw [nz f]
      exact ⟨⟨by simpa [e] using endpt,.inl (by linarith)⟩,fun _ => by linarith⟩
  · rw [some e]
    exact ⟨⟨endpt,.inl (by linarith)⟩,fun _ => by linarith⟩

/-- Dropping the low bit of both integers preserves the strict guard. -/
theorem prefix_guard {i j : ℕ} {t : ℝ} (lt : t < 1) (pos : 0 < t)
    (h : -1 < i*t-j) : -1 < (i/2:ℕ)*t-(j/2:ℕ) := by
  have a : (i:ℝ) ≤ 2*(i/2:ℕ)+1 := by exact_mod_cast (show i ≤ 2*(i/2)+1 by omega)
  have b : 2*((j/2:ℕ):ℝ) ≤ j := by exact_mod_cast (show 2*(j/2) ≤ j by omega)
  nlinarith [mul_le_mul_of_nonneg_right a pos.le]

theorem split (i : ℕ) : (i:ℝ) = 2*(i/2:ℕ)+(i%2:ℕ) := by
  exact_mod_cast (show i = 2*(i/2)+i%2 by omega)

def probe (i j : ℕ) (t : ℝ) := 3+2*(i*t-j)

theorem bits {t w : ℝ} (ht : 0 < t) (lt : t < 1) (base : Safe w 3)
    (d i j : ℕ) (bi : i < 2^d) (bj : j < 2^d) (guard : -1 < i*t-j) :
    ∃ v m, Path t w 3 v (probe i j t) m ∧ Safe v (probe i j t) ∧ m ≤ 7*d := by
  induction d generalizing i j with
  | zero =>
    rw [pow_zero] at bi bj
    rw [show i=0 by omega,show j=0 by omega]
    exact ⟨w,0,by simpa [probe] using Path.nil (t:=t) w 3,by simpa [probe] using base,le_rfl⟩
  | succ d ih =>
    rw [pow_succ] at bi bj
    obtain ⟨v,m,path,safe,price⟩ := ih (i/2) (j/2) (by omega) (by omega)
      (prefix_guard lt ht guard)
    have eq : 2*probe (i/2) (j/2) t-1+2*(i%2:ℕ)*t-2*((1+j%2:ℕ):ℝ) = probe i j t := by
      unfold probe
      push_cast
      linear_combination -2*t*(split i) + 2*(split j)
    have small : i%2 ≤ 1 := by omega
    obtain ⟨u,more,done,_⟩ := step ht lt safe (s:=1) (by simp [Fixed]) (i%2) (1+j%2)
      small (by rw [eq]; unfold probe; linarith)
    rw [eq] at more done
    exact ⟨u,_,.seq path more,done,by omega⟩

theorem inverse {p q : ℕ} (cop : p.Coprime q) (pos : 0 < p) (lt : p < q) :
    ∃ k l : ℕ, k < 2*q ∧ l < 2*p ∧ l%2=1 ∧ k*p=l*q+1 := by
  obtain ⟨b,hb,h⟩ := Nat.exists_mul_mod_eq_one_of_coprime cop (by omega)
  let a := p*b/q
  have det : b*p=a*q+1 := by
    have e := Nat.mod_add_div (p*b) q
    rw [h] at e
    unfold a
    nlinarith
  have ap : a < p := by
    by_contra! g
    nlinarith
  by_cases odd : a%2=1
  · exact ⟨b,a,by omega,by omega,odd,det⟩
  have mp : p%2=1 := by
    by_contra even
    have z := congrArg (fun i : ℕ => i%2) det
    change (b*p)%2 = (a*q+1)%2 at z
    rw [Nat.add_mod (a*q) 1,Nat.mul_mod b p,Nat.mul_mod a q,
      show p%2=0 by omega,show a%2=0 by omega] at z
    norm_num at z
  exact ⟨b+q,a+p,by omega,by omega,by omega,by nlinarith⟩

/-- At a tie the same two slots suffice to put the unit immediately after B. -/
theorem finish {p q d : ℕ} {w : ℝ} (cop : p.Coprime q) (pos : 0 < p) (pq : p < q)
    (base : Safe w 3) (digits : q < 2^(d+1)) :
    ∃ v m, Path (p/q:ℝ) w 3 v (1+1/(q:ℝ)) m ∧ m ≤ 7*(d+1)+2 := by
  obtain ⟨k,l,kq,lp,odd,det⟩ := inverse cop pos pq
  let i := (k+1)/2
  let j := (l+1)/2
  let t : ℝ := p/q
  let s : ℝ := (k%2:ℕ)*t
  have qp : (0:ℝ) < q := by exact_mod_cast (show 0 < q by omega)
  have unit : (0:ℝ)<1/q := by positivity
  have ht : 0 < t := div_pos (by exact_mod_cast pos) qp
  have lt : t < 1 := by unfold t; rw [div_lt_iff₀ qp,one_mul]; exact_mod_cast pq
  have src : Fixed t s := by
    rcases (show k%2=0 ∨ k%2=1 by omega) with e|e <;> simp [s,e,Fixed]
  have sn : 0 ≤ s := by unfold s; positivity
  have rel : (k:ℝ)*t = l+1/(q:ℝ) := by
    unfold t
    field_simp
    rw [Nat.mul_comm l q] at det
    exact_mod_cast det
  have a : 2*(i:ℝ) = k+(k%2:ℕ) := by exact_mod_cast (show 2*i=k+k%2 by unfold i;omega)
  have b : 2*(j:ℝ) = l+1 := by exact_mod_cast (show 2*j=l+1 by unfold j;omega)
  have id : 2+2*i*t-s-2*j = 1+1/(q:ℝ) := by
    unfold s
    linear_combination t*a - b + rel
  have guard : -1 < i*t-j := by linarith
  rw [pow_succ] at digits
  obtain ⟨v,m,path,safe,price⟩ := bits ht lt base d (i/2) (j/2)
    (by unfold i;omega) (by unfold j;omega) (prefix_guard lt ht guard)
  have eq : 2*probe (i/2) (j/2) t-s+2*(i%2:ℕ)*t-2*((2+j%2:ℕ):ℝ) = 1+1/(q:ℝ) := by
    unfold probe
    push_cast
    linear_combination -2*t*(split i) + 2*(split j) + id
  obtain ⟨u,more,_⟩ := step ht lt safe src (i%2) (2+j%2)
    (by omega) (by rw [eq];linarith)
  rw [eq] at more
  exact ⟨u,_,.seq path more,by omega⟩

theorem lower {w y t : ℝ} (safe : Safe w y) :
    Path t w y y (2*y-1) 1 ∧ Safe y (2*y-1) := by
  have hy := safe.1
  exact ⟨.double (b:=1) (by simp [Fixed]) rfl (by linarith)
    (by rcases safe.2 with a|⟨_,a⟩ <;> linarith) (by linarith),
    by exact ⟨by linarith,.inr ⟨hy,by linarith⟩⟩⟩

theorem upper {w y t : ℝ} (safe : Safe w y) (big : 3 < y) :
    ∃ v, Path t w y v (2*y-5) 5 ∧ Safe v (2*y-5) ∧ v < -1 := by
  obtain ⟨path,_⟩ := lower (t:=t) safe
  obtain ⟨v,more,_,last⟩ := subtract (t:=t) (w:=y) (y:=2*y-1)
    (by linarith) 2 (by norm_num;linarith)
  specialize last (by decide)
  norm_num at more last
  rw [show 2*y-1-4 = 2*y-5 by ring] at more
  exact ⟨v,.seq path more,⟨by linarith,.inl (by linarith)⟩,by linarith⟩

/-- Each strict comparison halves the open interval. The slope of the
residual doubles. The old midpoint is excluded on either strict branch. -/
theorem halves {δ w t : ℝ} (safe : Safe w (3+2*δ)) (lo : -1 < δ) (hi : δ < 1) :
    (δ < 0 → -1 < 2*δ+1 ∧ 2*δ+1 < 1 ∧
      ∃ v, Path t w (3+2*δ) v (3+2*(2*δ+1)) 1 ∧
        Safe v (3+2*(2*δ+1)) ∧ v ≠ -1) ∧
    (0 < δ → -1 < 2*δ-1 ∧ 2*δ-1 < 1 ∧
      ∃ v, Path t w (3+2*δ) v (3+2*(2*δ-1)) 5 ∧
        Safe v (3+2*(2*δ-1)) ∧ v ≠ -1) := by
  constructor
  · intro h
    obtain ⟨path,next⟩ := lower (t:=t) safe
    rw [show 2*(3+2*δ)-1 = 3+2*(2*δ+1) by ring] at path next
    exact ⟨by linarith,by linarith,_,path,next,by linarith⟩
  · intro h
    obtain ⟨v,path,next,b⟩ := upper (t:=t) safe (by linarith)
    rw [show 2*(3+2*δ)-5 = 3+2*(2*δ-1) by ring] at path next
    exact ⟨by linarith,by linarith,v,path,next,b.ne⟩

/-- Separation in an open bin. Products are in the integers and no
denominator is exposed to the running procedure. -/
theorem single {p q a b N D j : ℕ} (hq : 0 < q) (hb : 0 < b)
    (qn : q ≤ N) (bn : b ≤ N) (depth : N*(N-1) ≤ D)
    (left : j*q < D*p) (right : D*a < (j+1)*b) :
    a*q ≤ p*b := by
  by_contra! g
  by_cases e : b=q
  · subst b
    have pa : p < a := by nlinarith
    have bound : q ≤ D := by
      by_cases two : 2 ≤ N
      · have : N*1 ≤ N*(N-1) := Nat.mul_le_mul_left _ (by omega)
        omega
      · have : q=1 := by omega
        subst q
        nlinarith
    nlinarith
  · have small : b*q ≤ D := by
      rcases lt_or_gt_of_ne e with h|h
      · rw [mul_comm]
        exact (Nat.mul_le_mul qn (show b ≤ N-1 by omega)).trans depth
      · exact (Nat.mul_le_mul bn (show q ≤ N-1 by omega)).trans depth
    nlinarith [Nat.mul_lt_mul_of_pos_right left hb,
      Nat.mul_lt_mul_of_pos_right right hq, Nat.mul_le_mul_left D g]

theorem guard_at_depth {p q N D j : ℕ} (qn : q ≤ N)
    (two : 2 ≤ N) (depth : N*(N-1) ≤ D) (right : D*p < (j+1)*q) :
    D*p < j*q+D := by
  have : N*1 ≤ N*(N-1) := Nat.mul_le_mul_left _ (by omega)
  nlinarith

theorem finish_bin {t w y : ℝ} {p q d : ℕ} (ht : 0 < t) (lt : t < 1)
    (base : Safe w y) (hw : w ≠ -1) (miss : y ≠ 3) (pq : p < q)
    (size : q < 2^d) (guard : -1 < q*t-p) :
    ∃ v m, Path t w y v (probe q p t) m ∧ Safe v (probe q p t) ∧
      m ≤ 2+7*d ∧ (probe q p t = 3 ↔ q*t=p) := by
  obtain ⟨v,m,more,safe,price⟩ := bits ht lt (w:=-1) (by norm_num [Safe])
    d q p size (pq.trans size) guard
  exact ⟨v,_,.seq (reset (.inr base.1) hw miss) more,safe,by omega,
    by unfold probe;constructor <;> intro e <;> linarith⟩

/-- Substituting the block bound into the general stock count of §7.1. -/
theorem blocks {L r c u : ℕ}
    (count : L ≤ 3^r * 5^(1+(2+c)*(c+u)))
    (distinct : r ≤ 2*(3+c)^3*(c+u+1)) :
    L ≤ 3^(2*(3+c)^3*(c+u+1)) * 5^(1+(2+c)*(c+u)) :=
  count.trans (Nat.mul_le_mul_right _ (Nat.pow_le_pow_right (by decide) distinct))

end
end GCDDyadic
