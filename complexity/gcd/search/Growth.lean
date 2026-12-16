import Reverse

/-! Growth of the minimal reverse GCD phases. A state consists of
the total and the shorter arm. Scale the total to one for the local
inequalities. All constants in these proofs are exact. -/

noncomputable section
namespace GCDGrowth
open Real

def alpha (a : ℝ) := (Real.sqrt (a^2+4)-a)/2

theorem root (a : ℝ) (ha : 0 < a) :
    0 < alpha a ∧ (a+alpha a)*alpha a = 1 := by
  have e := Real.sq_sqrt (show 0 ≤ a^2+4 by positivity)
  have h := Real.sqrt_nonneg (a^2+4)
  unfold alpha
  constructor <;> nlinarith

theorem estimate {a l u : ℝ} (ha : 0<a) (hl : 0<l)
    (low : (a+l)*l<1) (high : 1<(a+u)*u) (hu : 0<u) :
    l ≤ alpha a ∧ alpha a ≤ u := by
  obtain ⟨p,h⟩ := root a ha
  constructor
  · by_contra! g
    nlinarith [mul_pos (sub_pos.mpr g) (show 0 < a+l+alpha a by positivity)]
  · by_contra! g
    nlinarith [mul_pos (sub_pos.mpr g) (show 0 < a+u+alpha a by positivity)]

theorem nine : 0.10977 ≤ alpha 9 ∧ alpha 9 ≤ 0.10978 :=
  estimate (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
theorem five : 0.19258 ≤ alpha 5 ∧ alpha 5 ≤ 0.19259 :=
  estimate (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)
theorem seventeen : 0.05862 ≤ alpha 17 ∧ alpha 17 ≤ 0.05863 :=
  estimate (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)

def Pays (a : ℝ) (d w : ℕ) (x y : ℝ) : Prop := (a+alpha a)^w * x^d ≤ y^d

theorem certificate {a v m x y : ℝ} {d w : ℕ}
    (pos : 0 < a) (hx : 0 ≤ x) (hv : a+alpha a ≤ v)
    (hm : 0 ≤ m) (pow : v^w ≤ m^d) (gain : m*x ≤ y) :
    Pays a d w x y := by
  have h := (root a pos).1
  unfold Pays
  calc
    _ ≤ v^w*x^d := by gcongr
    _ ≤ m^d*x^d := by gcongr
    _ ≤ _ := by rw [← mul_pow];gcongr

theorem eigen {a : ℝ} (pos : 0<a) (z : ℝ) :
    (a+alpha a)*(1+alpha a*z) = a+z+alpha a := by
  linear_combination z*(root a pos).2

/-- Doubling the lower estimate at every level after the sixth. -/
theorem large {v b : ℝ} {d k c : ℕ} (hv : 0 ≤ v)
    (six : v^(k*6+c) ≤ (b*2^6)^d) (ratio : v^k ≤ 2^d)
    (i : ℕ) (hi : 6 ≤ i) : v^(k*i+c) ≤ (b*2^i)^d := by
  induction i,hi using Nat.le_induction with
  | base => exact six
  | succ i _ ih =>
    rw [show k*(i+1)+c=k*i+c+k by ring,pow_add,pow_succ,← mul_assoc,mul_pow]
    exact mul_le_mul ih ratio (by positivity) (le_trans (by positivity) ih)

def W (t x : ℝ) := t+alpha 9*x
def R (t x : ℝ) := (if t < 5*x then 0.98 else 1)*(t+alpha 5*x)
def F (t x : ℝ) := (if 18*x < t then 0.995 else 1)*(t+alpha 17*x)

theorem near {z : ℝ} (lo : 0≤z) (hi : 2*z≤1) :
    Pays 9 22 3 (W 1 z) (W (2-z) (1-z)) ∧
    Pays 5 6 1 (R 1 z) (R (2-z) (1-z)) ∧
    Pays 17 18 2 (F 1 z) (F (2-z) (1-z)) := by
  have left : 0 ≤ 1-z := by linarith
  have a := mul_le_mul_of_nonneg_right nine.2 lo
  have b := mul_le_mul_of_nonneg_right five.2 lo
  have c := mul_le_mul_of_nonneg_right seventeen.2 lo
  have x := mul_le_mul_of_nonneg_right nine.1 left
  have y := mul_le_mul_of_nonneg_right five.1 left
  have u := mul_le_mul_of_nonneg_right seventeen.1 left
  have p := (root 9 (by norm_num)).1
  have q := (root 5 (by norm_num)).1
  have s := (root 17 (by norm_num)).1
  unfold W R F
  refine ⟨?_,?_,?_⟩
  · apply certificate (v:=9.10978) (m:=1.4) (by norm_num) (by positivity)
      (by linarith [nine.2]) (by norm_num) (by norm_num)
    linarith
  · apply certificate (v:=5.19259) (m:=1.4) (by norm_num) (by split <;> positivity)
      (by linarith [five.2]) (by norm_num) (by norm_num)
    split_ifs <;> linarith
  · apply certificate (v:=17.05863) (m:=1.4) (by norm_num) (by split <;> positivity)
      (by linarith [seventeen.2]) (by norm_num) (by norm_num)
    split_ifs <;> linarith

theorem long_work {z : ℝ} (lo : 0≤z) (hi : 2*z≤1) (i : ℕ) (pos : 1≤ i) :
    Pays 9 22 (6*i+4) (W 1 z) (W (2^i+1+z) 1) := by
  have a := mul_le_mul_of_nonneg_right nine.2 lo
  have b := nine.1
  have p : 0 ≤ W 1 z := by unfold W;have := (root 9 (by norm_num)).1;positivity
  have h : 9+alpha 9 ≤ 9.10978 := by linarith [nine.2]
  by_cases big : 6≤ i
  · apply certificate (by norm_num) p h (by positivity : (0:ℝ) ≤ 0.9*2^i)
      (large (k:=6) (c:=4) (by norm_num) (by norm_num) (by norm_num) i big)
    unfold W
    have bound : 0.9*(1+alpha 9*z) ≤ 1 := by linarith
    linarith [mul_le_mul_of_nonneg_left bound (show (0:ℝ)≤2^i by positivity)]
  interval_cases i
  · apply certificate (m:=3) (by norm_num) p h (by norm_num) (by norm_num)
    unfold W;linarith
  · apply certificate (m:=5) (by norm_num) p h (by norm_num) (by norm_num)
    unfold W;linarith
  · unfold Pays W
    rw [show 6*3+4=22 by decide,← mul_pow,eigen (by norm_num : (0:ℝ)<9)]
    norm_num
  · apply certificate (m:=16.68) (by norm_num) p h (by norm_num) (by norm_num)
    unfold W;linarith
  · apply certificate (m:=31) (by norm_num) p h (by norm_num) (by norm_num)
    unfold W;linarith

theorem long_reads {z : ℝ} (lo : 0≤z) (hi : 2*z≤1) (i : ℕ) (pos : 1≤ i) :
    Pays 5 6 (2*i+2) (R 1 z) (R (2^i+1+z) 1) := by
  have a := mul_le_mul_of_nonneg_right five.2 lo
  have b := five.1
  have ap := (root 5 (by norm_num)).1
  have p : 0 ≤ R 1 z := by unfold R;split <;> positivity
  have h : 5+alpha 5 ≤ 5.19259 := by linarith [five.2]
  by_cases big : 6 ≤ i
  · apply certificate (by norm_num) p h (by positivity : (0:ℝ) ≤ 0.9*2^i)
      (large (k:=2) (c:=2) (by norm_num) (by norm_num) (by norm_num) i big)
    have bound : 0.9*R 1 z ≤ 1 := by unfold R;split <;> linarith
    have large : (2:ℝ)^6 ≤ 2^i := by gcongr;norm_num
    have eq : R (2^i+1+z) 1 = 2^i+1+z+alpha 5 := by
      unfold R;rw [ite_eq_right (by linarith)];ring
    rw [eq]
    linarith [mul_le_mul_of_nonneg_left bound (show (0:ℝ)≤2^i by positivity)]
  interval_cases i
  · apply certificate (m:=3) (by norm_num) p h (by norm_num) (by norm_num)
    unfold R;split_ifs <;> linarith
  · have q : R 1 z ≤ 1+alpha 5*z := by unfold R;split <;> nlinarith
    apply certificate (m:=5+alpha 5) (by norm_num) p le_rfl (by positivity) (by norm_num)
    apply (mul_le_mul_of_nonneg_left q (by positivity : 0 ≤ 5+alpha 5)).trans
    rw [eigen (by norm_num : (0:ℝ)<5)]
    unfold R;split <;> linarith
  · apply certificate (m:=9) (by norm_num) p h (by norm_num) (by norm_num)
    unfold R;split_ifs <;> linarith
  · apply certificate (m:=16) (by norm_num) p h (by norm_num) (by norm_num)
    unfold R;split_ifs <;> linarith
  · apply certificate (m:=28) (by norm_num) p h (by norm_num) (by norm_num)
    unfold R;split_ifs <;> linarith

theorem long_decisions {z : ℝ} (lo : 0≤z) (hi : 2*z≤1) (i : ℕ) (pos : 1≤ i) :
    Pays 17 18 (4*i+2) (F 1 z) (F (2^i+1+z) 1) := by
  have a := mul_le_mul_of_nonneg_right seventeen.2 lo
  have b := seventeen.1
  have ap := (root 17 (by norm_num)).1
  have p : 0 ≤ F 1 z := by unfold F;split <;> positivity
  have h : 17+alpha 17 ≤ 17.05863 := by linarith [seventeen.2]
  by_cases big : 6 ≤ i
  · apply certificate (by norm_num) p h (by positivity : (0:ℝ) ≤ 0.96*2^i)
      (large (k:=4) (c:=2) (by norm_num) (by norm_num) (by norm_num) i big)
    have bound : 0.96*F 1 z ≤ 0.995 := by unfold F;split <;> linarith
    have g : 0.995*2^i ≤ F (2^i+1+z) 1 := by
      have t : 0 ≤ (2:ℝ)^i := by positivity
      unfold F;split <;> linarith
    linarith [mul_le_mul_of_nonneg_left bound (show (0:ℝ)≤2^i by positivity)]
  interval_cases i
  · apply certificate (m:=3) (by norm_num) p h (by norm_num) (by norm_num)
    unfold F;split_ifs <;> linarith
  · apply certificate (m:=5) (by norm_num) p h (by norm_num) (by norm_num)
    unfold F;split_ifs <;> linarith
  · apply certificate (m:=9.083) (by norm_num) p h (by norm_num) (by norm_num)
    unfold F;split_ifs <;> linarith
  · have q : F 1 z ≤ 1+alpha 17*z := by unfold F;split <;> nlinarith
    apply certificate (m:=17+alpha 17) (by norm_num) p le_rfl (by positivity) (by norm_num)
    apply (mul_le_mul_of_nonneg_left q (by positivity : 0 ≤ 17+alpha 17)).trans
    rw [eigen (by norm_num : (0:ℝ)<17)]
    unfold F;split <;> linarith
  · apply certificate (m:=32.1) (by norm_num) p h (by norm_num) (by norm_num)
    unfold F;split_ifs <;> linarith

/-- Reverse phase chains in total/short coordinates. The virtual unit
base handles a terminal long phase by rounding its total down by one.
The equal pair is the other base. Omit the initial orientation here. -/
inductive Chain : ℝ → ℝ → ℕ → ℕ → Prop where
  | unit : Chain 1 0 0 0
  | equal : Chain 2 1 0 0
  | near {t x : ℝ} {r f : ℕ} : Chain t x r f →
      Chain (2*t-x) (t-x) (r+1) (f+2)
  | long {t x : ℝ} {r f : ℕ} (i : ℕ) : 1 ≤ i → Chain t x r f →
      Chain ((2^i+1)*t+x) t (r+(2*i+2)) (f+(4*i+2))

theorem homogeneous (t a b : ℝ) (ht : 0<t) :
    W (t*a) (t*b) = t*W a b ∧ R (t*a) (t*b) = t*R a b ∧
    F (t*a) (t*b) = t*F a b := by
  unfold W R F
  rw [mul_left_comm (5:ℝ) t b,mul_left_comm (18:ℝ) t b]
  simp only [mul_lt_mul_iff_right₀ ht]
  exact ⟨by ring,by ring,by ring⟩

theorem join {a x y z t : ℝ} {w v d : ℕ} (ha : 0<a) (ht : 0<t)
    (p : Pays a d w x (t*y)) (q : Pays a d v y z) :
    Pays a d (w+v) x (t*z) := by
  unfold Pays at *
  have := (root a ha).1
  rw [mul_pow] at p ⊢
  rw [pow_add,mul_comm ((a+alpha a)^w),mul_assoc]
  apply (mul_le_mul_of_nonneg_left p (by positivity : 0≤(a+alpha a)^v)).trans
  rw [mul_left_comm]
  exact mul_le_mul_of_nonneg_left q (by positivity)

theorem telescope {t x : ℝ} {r f : ℕ} (chain : Chain t x r f) :
    0<t ∧ 0≤x ∧ 2*x≤t ∧
    Pays 9 22 (r+f) 0.98 (W t x) ∧
    Pays 5 6 r 0.98 (R t x) ∧
    Pays 17 18 f 0.98 (F t x) := by
  induction chain with
  | unit => norm_num [Pays,W,R,F]
  | equal =>
    have p : 0 < alpha 9 := (root _ (by norm_num)).1
    have q : 0 < alpha 5 := (root _ (by norm_num)).1
    have s : 0 < alpha 17 := (root _ (by norm_num)).1
    refine ⟨by norm_num,by norm_num,by norm_num,?_,?_,?_⟩
    all_goals
      unfold Pays
      simp only [Nat.add_zero,pow_zero,one_mul]
      apply pow_le_pow_left₀ (by norm_num)
      norm_num [W,R,F]
      linarith
  | @near t x r f _ ih =>
    obtain ⟨ht,hx,half,work,reads,decisions⟩ := ih
    have he : t*(x/t)=x := mul_div_cancel₀ _ ht.ne'
    obtain ⟨a,b,c⟩ := homogeneous t 1 (x/t) ht
    rw [mul_one,he] at a b c
    rw [a] at work
    rw [b] at reads
    rw [c] at decisions
    obtain ⟨d,e,g⟩ := homogeneous t (2-x/t) (1-x/t) ht
    rw [mul_sub,mul_sub,mul_one,he,mul_comm t 2] at d e g
    obtain ⟨k,l,m⟩ := near (div_nonneg hx ht.le)
      (by rw [← mul_div_assoc,div_le_iff₀ ht];linarith)
    rw [d,e,g,show r+1+(f+2)=r+f+3 by omega]
    exact ⟨by linarith,by linarith,by linarith,
      join (by norm_num) ht work k,join (by norm_num) ht reads l,
      join (by norm_num) ht decisions m⟩
  | @long t x r f i ip _ ih =>
    obtain ⟨ht,hx,half,work,reads,decisions⟩ := ih
    have he : t*(x/t)=x := mul_div_cancel₀ _ ht.ne'
    obtain ⟨a,b,c⟩ := homogeneous t 1 (x/t) ht
    rw [mul_one,he] at a b c
    rw [a] at work
    rw [b] at reads
    rw [c] at decisions
    obtain ⟨d,e,g⟩ := homogeneous t (2^i+1+x/t) 1 ht
    rw [mul_add t (_+1),mul_one,he,mul_comm t (_+1)] at d e g
    have lo := div_nonneg hx ht.le
    have hi : 2*(x/t) ≤ 1 := by rw [← mul_div_assoc,div_le_iff₀ ht];linarith
    have base : 1 ≤ (2:ℝ)^i := one_le_pow₀ (by norm_num)
    rw [d,e,g,show r+(2*i+2)+(f+(4*i+2))=r+f+(6*i+4) by omega]
    exact ⟨by positivity,ht.le,by nlinarith,
      join (by norm_num) ht work (long_work lo hi i ip),
      join (by norm_num) ht reads (long_reads lo hi i ip),
      join (by norm_num) ht decisions (long_decisions lo hi i ip)⟩

def repeatPhase (i : ℕ) : ℕ → ℝ × ℝ
  | 0 => (2,1)
  | k+1 =>
    let (t,x) := repeatPhase i k
    ((2^i+1)*t+x,t)

theorem repeat_exact (i k : ℕ) (hi : 1 ≤ i) :
    let (t,x) := repeatPhase i k
    let a := (2:ℝ)^i+1
    Chain t x (k*(2*i+2)) (k*(4*i+2)) ∧
    t+alpha a*x = (a+alpha a)^k*(2+alpha a) := by
  induction k with
  | zero => simp [repeatPhase,Chain.equal]
  | succ k ih =>
    dsimp only at ih ⊢
    rw [repeatPhase]
    dsimp only
    rw [Nat.succ_mul k (2*i+2),Nat.succ_mul k (4*i+2)]
    refine ⟨.long _ hi ih.1,?_⟩
    rw [pow_succ',mul_assoc,← ih.2]
    linear_combination -(repeatPhase i k).2*(root ((2:ℝ)^i+1) (by positivity)).2

open GCDBisect

/-- A real arithmetic execution admits a coordinatewise smaller reverse
chain, with its full five- or four-helper phase budget. -/

theorem represents {δ s b g w : ℕ} (path : Run δ s b g w)
    (pos : 0<s) (small : δ≤1) :
    ∃ t x r f, Chain t x r f ∧ x≤s ∧ t-x≤b ∧ w=(if δ=0 then r+f else 3*r) := by
  induction path with
  | equal s =>
    have h : (1:ℝ)≤s := by exact_mod_cast pos
    exact ⟨_,_,_,_,.equal,h,by linarith,by simp⟩
  | @near s b g w lt hi _ ih =>
    obtain ⟨t,x,r,f,c,l,h,e⟩ := ih (by omega)
    rw [Nat.cast_sub lt.le] at l
    refine ⟨_,_,_,_,.near c,h,by linarith,?_⟩
    split_ifs at * <;> omega
  | @hit s b i ip lo hi _ =>
    have one : (1:ℝ)≤s := by exact_mod_cast pos
    have low : (2:ℝ)^i≤b := by
      exact_mod_cast (Nat.le_mul_of_pos_right (2^i) pos).trans lo.le
    refine ⟨_,_,_,_,.long i ip .unit,one,by linarith,?_⟩
    unfold weight;split <;> omega
  | @next s b i d g w ip lo hi eq dp ds _ ih =>
    obtain ⟨t,x,r,f,c,l,h,e⟩ := ih (by omega)
    have nz : down s i (2*(2^i*s)-b) ≠ 0 := by omega
    have bnd := predecessor pos lo hi nz
    dsimp only at bnd
    rw [eq] at bnd
    have lower : (2:ℝ)^i*s+↑(min d (s-d)) ≤ b := by exact_mod_cast bnd
    have add : (↑(min d (s-d)):ℝ)+↑(max d (s-d)) = s := by
      rw [← Nat.cast_add,min_add_max,Nat.add_sub_of_le ds.le]
    have ts : t≤s := by linarith
    refine ⟨_,_,_,_,.long i ip c,ts,?_,?_⟩
    · linarith [mul_le_mul_of_nonneg_left ts (show (0:ℝ)≤2^i by positivity)]
    · unfold weight;split_ifs at * <;> omega

theorem bounds {t x : ℝ} {r f : ℕ} (chain : Chain t x r f) :
    Pays 9 22 (r+f) 0.98 (1.1*t) ∧
    Pays 5 6 r 0.98 (1.1*t) ∧ Pays 17 18 f 0.98 (1.1*t) := by
  obtain ⟨ht,hx,half,w,q,s⟩ := telescope chain
  have a := mul_le_mul_of_nonneg_right nine.2 hx
  have b := mul_le_mul_of_nonneg_right five.2 hx
  have c := mul_le_mul_of_nonneg_right seventeen.2 hx
  have p := (root 9 (by norm_num)).1
  have v := (root 5 (by norm_num)).1
  have u := (root 17 (by norm_num)).1
  exact ⟨w.trans (pow_le_pow_left₀ (by unfold W;positivity) (by unfold W;linarith) _),
    q.trans (pow_le_pow_left₀ (by unfold R;split <;> positivity)
      (by unfold R;split <;> linarith) _),
    s.trans (pow_le_pow_left₀ (by unfold F;split <;> positivity)
      (by unfold F;split <;> linarith) _)⟩

/-- The extremal chains are realized by positive coprime integer arms.
The budget for δ = 1 allows rebuilding the midpoint even in the first
phase. The actual four-helper run saves that first midpoint. -/
theorem repeat_run (i k δ : ℕ) (hi : 1 ≤ i) :
    ∃ x y : ℕ, 0 < x ∧ x ≤ y ∧ Nat.gcd x y = 1 ∧
      repeatPhase i k = (↑(x+y),↑x) ∧ Run δ x y 1 (k * weight δ i) := by
  induction k with
  | zero => exact ⟨1,1,by decide,le_rfl,by decide,by norm_num [repeatPhase],
      by rw [zero_mul];exact .equal _⟩
  | succ k ih =>
    obtain ⟨x,y,xp,xy,g,t,path⟩ := ih
    let s := x+y
    let b := 2^i*s+x
    have sp : 0<s := by unfold s;omega
    obtain ⟨lo,up,res,diff⟩ := back xp xy i
    change 2^i*s < b at lo
    change b < 2*(2^i*s) at up
    have ys : y<s := by unfold s;omega
    have sy : s-y=x := by unfold s;omega
    have ge : s ≤ 2^i*s := Nat.le_mul_of_pos_left _ (by positivity)
    refine ⟨s,b,sp,ge.trans lo.le,?_,?_,?_⟩
    · have eq := (residual sp lo up.le).2
      rw [res] at eq
      rw [← eq,← split_gcd ys,sy,Nat.gcd_comm,g]
    · rw [repeatPhase,t]
      dsimp only [s,b]
      push_cast
      congr 1
      ring
    · rw [Nat.succ_mul,add_comm]
      apply Run.next hi lo up.le res (by omega) ys
      rwa [sy,min_eq_right xy,max_eq_left xy]

end GCDGrowth
