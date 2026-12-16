import Growth

/-! Geometric growth at the four breakpoints between bisection price regimes. -/
noncomputable section
namespace GCDPrices
open GCDGrowth

def U (u t x : ℝ) := t+u*x
def V (a g u t x : ℝ) := g*u*t+(g-a*g*u)*x
def P (a g u t x : ℝ) := min (U u t x) (V a g u t x)

variable {a b g h u t x : ℝ}

/-- At the pure scale the second row pulls back to the first, and the
first to a convex combination of both after normalization. -/
theorem pure (one : 1 ≤ g) (e : g^2 = a*g+1) (t x u : ℝ) :
    g * P a g u t x ≤ P a g u (a*t+x) t := by
  have p : 0 < g := by linarith
  have z : 0 ≤ g^2-1 := by nlinarith
  apply le_min
  · apply le_of_mul_le_mul_left _ p
    have id : g*U u (a*t+x) t = (g^2-1)*U u t x + V a g u t x := by
      unfold U V
      linear_combination -(t+u*x)*e
    rw [id]
    have q := mul_le_mul_of_nonneg_left
      (show P a g u t x ≤ U u t x from min_le_left _ _) z
    have r : P a g u t x ≤ V a g u t x := min_le_right _ _
    linarith
  · rw [show V a g u (a*t+x) t = g*U u t x by unfold V U;ring]
    exact mul_le_mul_of_nonneg_left (min_le_left _ _) p.le

theorem alternate (e : g^2 = a*g+1) (j : h*g=1+a*(b+u))
    (k : a*u*(b+u)=b) (hp : 0<h)
    (side : (0 ≤ g*u-1 ∧ g ≤ b) ∨ (g*u-1 ≤ 0 ∧ b+0.5 ≤ g))
    (tn : 0 ≤ t) (xn : 0 ≤ x) (half : 2*x ≤ t) :
    h * P a g u t x ≤ P a g u (b*t+x) t := by
  have id : U u (b*t+x) t = h*V a g u t x := by
    unfold U V
    linear_combination -(u*t+(1-a*u)*x)*j + (a*x-t)*k
  have win : h * P a g u t x ≤ U u (b*t+x) t := by
    rw [id];exact mul_le_mul_of_nonneg_left (min_le_right _ _) hp.le
  apply le_min win
  apply win.trans
  have d : V a g u (b*t+x) t - U u (b*t+x) t = (g*u-1)*((b-g)*t+x) := by
    unfold U V
    linear_combination u*t*e
  rw [← sub_nonneg,d]
  rcases side with ⟨l,r⟩|⟨l,r⟩
  · exact mul_nonneg l (add_nonneg (mul_nonneg (by linarith) tn) xn)
  · exact mul_nonneg_of_nonpos_of_nonpos l
      (by linarith [mul_le_mul_of_nonneg_right r tn])

/-- Positive solution of a*u*(b+u)=b. -/
def slope (a b : ℝ) := (Real.sqrt (b^2+4*b/a)-b)/2

theorem slope_eq (ap : 0<a) (bp : 0<b) : 0<slope a b ∧ a*slope a b*(b+slope a b)=b := by
  have id := Real.sq_sqrt (show 0 ≤ b^2+4*b/a by positivity)
  have pos := Real.sqrt_nonneg (b^2+4*b/a)
  have d : 0<4*b/a := by positivity
  unfold slope
  constructor
  · nlinarith
  · have r := (eq_div_iff ap.ne').mp (show Real.sqrt (b^2+4*b/a)^2-b^2=4*b/a by linarith)
    linarith

theorem slope_bounds {l v : ℝ} (ap : 0<a) (bp : 0<b) (lp : 0<l) (vp : 0<v)
    (le : a*l*(b+l) < b) (ge : b < a*v*(b+v)) : l≤slope a b ∧ slope a b≤v := by
  obtain ⟨p,e⟩ := slope_eq ap bp
  constructor
  · by_contra! h
    have r : a*slope a b*(b+slope a b) ≤ a*l*(b+l) := by gcongr
    linarith
  · by_contra! h
    have r : a*v*(b+v) ≤ a*slope a b*(b+slope a b) := by gcongr
    linarith

variable {n : ℕ} {l q d : ℝ}

structure Corner (n : ℕ) (d a g u l q : ℝ) : Prop where
  dp : 0 < d
  lp : 0 < l
  qp : 1 ≤ q
  qq : q ≤ 2
  lower : 0.98 ≤ g*u
  upper : g*u ≤ 1.02
  inv : 1 ≤ 1.02*(g*u)
  pos : 0 < u
  small : u ≤ 0.2
  posV : 0 ≤ g-a*g*u
  slack : d*(1+u/2) ≤ 1
  slackV : d*(1+u/2) ≤ g*u
  first : ∀ (t x : ℝ), 0 ≤ t → 0 ≤ x → 2*x ≤ t →
    l*P a g u t x ≤ P a g u (((2:ℝ)^n+1)*t+x) t
  second : ∀ (t x : ℝ), 0 ≤ t → 0 ≤ x → 2*x ≤ t →
    l*q*P a g u t x ≤ P a g u (((2:ℝ)^(n+1)+1)*t+x) t
  short : q ≤ (1.5*d)^2
  tail : l*q*(q-1) ≤ d*2^(n+1)
  early : ∀ k : ℕ, 1 ≤ k → k < n →
    l*q^k ≤ (l-1.02*(2^n-2^k))*q^n

theorem limits (c : Corner n d a g u l q) (tn : 0≤t) (xn : 0≤x) (half : 2*x ≤ t) :
    0.98*t ≤ P a g u t x ∧ P a g u t x ≤ 1.1*t ∧
    d*P a g u t x ≤ t ∧ d*P a g u t x ≤ g*u*t ∧
    t ≤ 1.02*P a g u t x ∧ g*u*t ≤ 1.02*P a g u t x := by
  have ux := mul_nonneg c.pos.le xn
  have vx := mul_nonneg c.posV xn
  have up : P a g u t x ≤ (1+u/2)*t := by
    apply (min_le_left _ _).trans
    unfold U
    linarith [mul_le_mul_of_nonneg_left half c.pos.le]
  have da := mul_le_mul_of_nonneg_left up c.dp.le
  refine ⟨?_,by linarith [mul_le_mul_of_nonneg_right c.small tn],
    by linarith [mul_le_mul_of_nonneg_right c.slack tn],
    by linarith [mul_le_mul_of_nonneg_right c.slackV tn],?_,?_⟩
  · apply le_min <;> simp only [U,V] <;> linarith [mul_le_mul_of_nonneg_right c.lower tn]
  · unfold P U V
    rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ)≤1.02)]
    apply le_min <;> linarith [mul_le_mul_of_nonneg_right c.inv tn]
  · unfold P U V
    rw [mul_min_of_nonneg _ _ (by norm_num : (0:ℝ)≤1.02)]
    apply le_min <;> linarith [mul_le_mul_of_nonneg_right c.upper tn,
      mul_le_mul_of_nonneg_right c.lower tn]

theorem close_step (c : Corner n d a g u l q) (tn : 0≤t) (xn : 0≤x) (half : 2*x ≤ t) :
    q*P a g u t x ^2 ≤ P a g u (2*t-x) (t-x) ^2 := by
  obtain ⟨low,_,m,v,_,_⟩ := limits c tn xn half
  have gain : 1.5*d*P a g u t x ≤ P a g u (2*t-x) (t-x) := by
    apply le_min
    · unfold U;linarith [mul_nonneg c.pos.le (by linarith : 0≤t-x)]
    · unfold V
      have pos : 0 ≤ g*u := by linarith [c.lower]
      linarith [mul_le_mul_of_nonneg_left half pos,mul_nonneg c.posV (by linarith : 0≤t-x)]
  apply (mul_le_mul_of_nonneg_right c.short (sq_nonneg _)).trans
  rw [← mul_pow]
  have := c.dp
  have : 0 ≤ P a g u t x := by linarith
  exact pow_le_pow_left₀ (by positivity) gain _

theorem later (c : Corner n d a g u l q) (k : ℕ) (hk : n+1 ≤ k) :
    l*q^k ≤ (l*q+d*(2^k-2^(n+1)))*q^n := by
  have qp : 0≤q := by linarith [c.qp]
  induction k,hk using Nat.le_induction with
  | base => rw [pow_succ];ring_nf;exact le_rfl
  | succ k hk ih =>
    have diff : 0≤d*(2^k-2^(n+1)) :=
      mul_nonneg c.dp.le (sub_nonneg.mpr (pow_le_pow_right₀ (by norm_num) hk))
    rw [pow_succ,pow_succ,← mul_assoc l]
    apply (mul_le_mul_of_nonneg_right ih qp).trans
    rw [mul_right_comm]
    apply mul_le_mul_of_nonneg_right _ (by positivity)
    linarith [c.tail,mul_le_mul_of_nonneg_left c.qq diff]

theorem long_step (c : Corner n d a g u l q) (tn : 0≤t) (xn : 0≤x) (half : 2*x ≤ t)
    (k : ℕ) (kp : 1≤k) :
    l*q^k*P a g u t x ≤ P a g u (((2:ℝ)^k+1)*t+x) t * q^n := by
  obtain ⟨low,_,m,v,r,s⟩ := limits c tn xn half
  have pos : 0 ≤ P a g u t x := by linarith
  have qp : 0≤q := by linarith [c.qp]
  rcases lt_trichotomy k n with lt|eq|gt
  · apply (mul_le_mul_of_nonneg_right (c.early k kp lt) pos).trans
    rw [mul_right_comm]
    apply mul_le_mul_of_nonneg_right _ (by positivity)
    have h := c.first t x tn xn half
    have diff : 0≤(2:ℝ)^n-2^k := sub_nonneg.mpr (pow_le_pow_right₀ (by norm_num) lt.le)
    apply le_min
    · have z := h.trans (min_le_left _ _)
      unfold U at z ⊢
      linarith [mul_le_mul_of_nonneg_left r diff]
    · have z := h.trans (min_le_right _ _)
      unfold V at z ⊢
      linarith [mul_le_mul_of_nonneg_left s diff]
  · subst k;rw [mul_right_comm]
    exact mul_le_mul_of_nonneg_right (c.first t x tn xn half) (by positivity)
  · apply (mul_le_mul_of_nonneg_right (later c k gt) pos).trans
    rw [mul_right_comm]
    apply mul_le_mul_of_nonneg_right _ (by positivity)
    have h := c.second t x tn xn half
    have diff : 0≤(2:ℝ)^k-2^(n+1) := sub_nonneg.mpr (pow_le_pow_right₀ (by norm_num) gt)
    apply le_min
    · have z := h.trans (min_le_left _ _)
      unfold U at z ⊢
      linarith [mul_le_mul_of_nonneg_left m diff]
    · have z := h.trans (min_le_right _ _)
      unfold V at z ⊢
      linarith [mul_le_mul_of_nonneg_left v diff]

/-- Twice the number of long phases is 2r-f. Encode the price by
multiplication, avoiding all logarithm rounding. -/
theorem joint {r f : ℕ} (c : Corner n d a g u l q) (path : Chain t x r f) :
    f ≤ 2*r ∧ l^(2*r-f)*q^r*0.98^2 ≤ P a g u t x ^2 * q^((n+1)*(2*r-f)) := by
  have qp : 0<q := by linarith [c.qp]
  have lp := c.lp
  induction path with
  | unit =>
    have p := (limits c (t:=1) (x:=0) (by norm_num) le_rfl (by norm_num)).1
    simp only [mul_zero, tsub_zero, pow_zero, one_mul,mul_one,le_refl,true_and]
    exact pow_le_pow_left₀ (by norm_num) (by linarith) _
  | equal =>
    have p := (limits c (t:=2) (x:=1) (by norm_num) (by norm_num) (by norm_num)).1
    simp only [mul_zero, tsub_zero, pow_zero, one_mul,mul_one,le_refl,true_and]
    exact pow_le_pow_left₀ (by norm_num) (by linarith) _
  | @near t x r f tail ih =>
    obtain ⟨tn,xn,half,_⟩ := telescope tail
    obtain ⟨le,prev⟩ := ih
    refine ⟨by omega,?_⟩
    rw [show 2*(r+1)-(f+2)=2*r-f by omega,pow_succ]
    have gain := close_step c tn.le xn half
    calc
      _ = q*(l^(2*r-f)*q^r*0.98^2) := by ring
      _ ≤ q*(P a g u t x ^2 * q^((n+1)*(2*r-f))) := by gcongr
      _ ≤ _ := by rw [← mul_assoc];gcongr
  | @long t x r f k kp tail ih =>
    obtain ⟨tn,xn,half,_⟩ := telescope tail
    obtain ⟨le,prev⟩ := ih
    have pos := (limits c tn.le xn half).1
    have po : 0≤P a g u t x := by linarith
    have gain := pow_le_pow_left₀ (by positivity) (long_step c tn.le xn half k kp) 2
    refine ⟨by omega,?_⟩
    rw [show 2*(r+(2*k+2))-(f+(4*k+2))=2*r-f+2 by omega,
        mul_add (n+1),pow_add l,pow_add q r,pow_add q ((n+1)*_),
        show 2*k+2=k*2+2 by omega,pow_add q (k*2),pow_mul,
        mul_comm (n+1) 2,show 2*(n+1)=n*2+2 by omega,pow_add q (n*2),pow_mul q n]
    calc
      _ = (l^(2*r-f)*q^r*0.98^2) * ((l*q^k)^2*q^2) := by ring
      _ ≤ (P a g u t x ^2 * q^((n+1)*(2*r-f))) * ((l*q^k)^2*q^2) := by gcongr
      _ = (l*q^k*P a g u t x)^2 * (q^((n+1)*(2*r-f))*q^2) := by ring
      _ ≤ (P a g u (((2:ℝ)^k+1)*t+x) t * q^n)^2 * (q^((n+1)*(2*r-f))*q^2) :=
        mul_le_mul_of_nonneg_right gain (by positivity)
      _ = _ := by ring


/-- The low and high growth factors are l and l*q. Their product is
the growth of a pair of alternating scales. -/
def Breakpoint (n : ℕ) (d a b : ℝ) : Prop :=
  ∃ g u h l q : ℝ, Corner n d a g u l q ∧
    1 < g ∧ g^2 = a*g+1 ∧ 1 < g*h ∧ (g*h)^2+1 = (a*b+2)*(g*h) ∧
    ((a < b ∧ l=g ∧ l*q=h) ∨ (b < a ∧ l=h ∧ l*q=g)) ∧
    q^(2*n+1)<l^2 ∧ l<q^(n+1)

theorem verify (n : ℕ) (d a b gl gu ul uu hl hu ll lu ql qu : ℝ)
    (basic : 0<d ∧ 0<a ∧ 0<b ∧ 1<gl ∧ 0<ul ∧ 1<hl ∧ 1<ll ∧ 1<ql ∧ 1<qu ∧ 0<lu)
    (est : (gl-a)>0 ∧ (gu-a)>0 ∧ gl*(gl-a)<1 ∧ 1<gu*(gu-a) ∧
      0<uu ∧ a*ul*(b+ul)<b ∧ b<a*uu*(b+uu) ∧
      hl*gu≤1+a*(b+ul) ∧ 1+a*(b+uu)≤hu*gl ∧ 0<hu)
    (cases :
      (a=2^n+1 ∧ b=2^(n+1)+1 ∧ a<b ∧ ll=gl ∧ lu=gu ∧ 1≤gl*ul ∧ gu≤b ∧
        ql*gu≤hl ∧ hu≤qu*gl) ∨
      (b=2^n+1 ∧ a=2^(n+1)+1 ∧ b<a ∧ ll=hl ∧ lu=hu ∧ gu*uu≤1 ∧ b+0.5≤gl ∧
        ql*hu≤gl ∧ gu≤qu*hl))
    (geo : 0.98≤gl*ul ∧ gu*uu≤1.02 ∧ 1≤1.02*(gl*ul) ∧ uu≤0.2 ∧ a*uu≤1 ∧
      d*(1+uu/2)≤1 ∧ d*(1+uu/2)≤gl*ul)
    (rate : qu≤2 ∧ qu≤(1.5*d)^2 ∧ lu*qu*(qu-1)≤d*2^(n+1) ∧
      qu^(2*n+1)<ll^2 ∧ lu<ql^(n+1))
    (early : ∀ k : ℕ, 1 ≤ k → k < n →
      0≤ll-1.02*(2^n-2^k) ∧ lu*qu^k ≤ (ll-1.02*(2^n-2^k))*ql^n) :
    Breakpoint n d a b := by
  obtain ⟨dp,ap,bp,glp,ulp,hlp,llp,qlp,qup,lup⟩ := basic
  obtain ⟨ga,gb,gg,gj,up,ua,ub,ha,hb,hup⟩ := est
  let g := a+alpha a
  let u := slope a b
  let h := (1+a*(b+u))/g
  obtain ⟨x,y⟩ := estimate ap ga (by rw [add_sub_cancel];exact gg)
    (u:=gu-a) (by rw [add_sub_cancel];exact gj) gb
  have g1 : gl≤g := by unfold g; linarith
  have g2 : g≤gu := by unfold g; linarith
  have gp : 1<g := glp.trans_le g1
  have gp0 : 0<g := by linarith
  have eq : g^2=a*g+1 := by unfold g;linear_combination (root a ap).2
  obtain ⟨u1,u2⟩ := slope_bounds ap bp ulp up ua ub
  change ul ≤ u at u1
  change u ≤ uu at u2
  have up0 : 0<u := ulp.trans_le u1
  have eqU : a*u*(b+u)=b := (slope_eq ap bp).2
  have eqH : h*g=1+a*(b+u) := div_mul_cancel₀ _ gp0.ne'
  have h1 : hl≤h := by
    apply le_of_mul_le_mul_right _ gp0
    rw [eqH]
    linarith [mul_le_mul_of_nonneg_left g2 (by linarith : 0≤hl),mul_le_mul_of_nonneg_left u1 ap.le]
  have h2 : h≤hu := by
    apply le_of_mul_le_mul_right _ gp0
    rw [eqH]
    linarith [mul_le_mul_of_nonneg_left g1 hup.le,mul_le_mul_of_nonneg_left u2 ap.le]
  have hp : 0<h := by linarith
  have c1 : gl*ul≤g*u := by gcongr
  have c2 : g*u≤gu*uu := by gcongr; linarith
  have spec : ∃ l q : ℝ, ll≤l ∧ l≤lu ∧ ql≤q ∧ q≤qu ∧
      ((a<b ∧ l=g ∧ l*q=h) ∨ (b<a ∧ l=h ∧ l*q=g)) ∧
      (∀ t x, 0≤t → 0≤x → 2*x≤t → l*P a g u t x ≤ P a g u ((2^n+1)*t+x) t) ∧
      (∀ t x, 0≤t → 0≤x → 2*x≤t → l*q*P a g u t x ≤ P a g u ((2^(n+1)+1)*t+x) t) := by
    rcases cases with ⟨a1,b1,ab,l1,l2,side,sep,q1,q2⟩|⟨b1,a1,ba,l1,l2,side,sep,q1,q2⟩
    · have id := mul_div_cancel₀ h gp0.ne'
      refine ⟨g,h/g,by linarith,by linarith,?_,?_,Or.inl ⟨ab,rfl,id⟩,?_,?_⟩
      · rw [le_div_iff₀ gp0];linarith [mul_le_mul_of_nonneg_left g2 (by linarith : 0≤ql)]
      · rw [div_le_iff₀ gp0];linarith [mul_le_mul_of_nonneg_left g1 (by linarith : 0≤qu)]
      · intro t x _ _ _;rw [← a1];exact pure gp.le eq t x u
      · intro t x tn xn half;rw [← b1,id]
        exact alternate eq eqH eqU hp (Or.inl ⟨by linarith,by linarith⟩) tn xn half
    · have id := mul_div_cancel₀ g hp.ne'
      refine ⟨h,g/h,by linarith,by linarith,?_,?_,Or.inr ⟨ba,rfl,id⟩,?_,?_⟩
      · rw [le_div_iff₀ hp];linarith [mul_le_mul_of_nonneg_left h2 (by linarith : 0≤ql)]
      · rw [div_le_iff₀ hp];linarith [mul_le_mul_of_nonneg_left h1 (by linarith : 0≤qu)]
      · intro t x tn xn half;rw [← b1]
        exact alternate eq eqH eqU hp (Or.inr ⟨by linarith,by linarith⟩) tn xn half
      · intro t x _ _ _;rw [← a1,id];exact pure gp.le eq t x u
  obtain ⟨l,q,l1,l2,q1,q2,orient,fst,snd⟩ := spec
  obtain ⟨bound,close,high,priceR,priceF⟩ := rate
  obtain ⟨lo,hi,inv,small,pv,sl,sv⟩ := geo
  have qp : 1≤q := by linarith
  have lp : 0<l := by linarith
  refine ⟨g,u,h,l,q,?_,gp,eq,?_,?_,orient,?_,?_⟩
  · have du := mul_le_mul_of_nonneg_left u2 dp.le
    refine ⟨dp,lp,qp,by linarith,by linarith,by linarith,by linarith,up0,by linarith,
      ?_,by linarith,by linarith,fst,snd,by linarith,?_,?_⟩
    · have m : a*u≤1 := (mul_le_mul_of_nonneg_left u2 ap.le).trans pv
      linarith [mul_le_mul_of_nonneg_left m gp0.le]
    · apply le_trans _ high
      have : 0≤q-1 := by linarith
      gcongr
    · intro k kp kn
      have ⟨p,e⟩ := early k kp kn
      apply le_trans _ (e.trans _)
      · gcongr
      · gcongr; linarith
  · rw [mul_comm,eqH];nlinarith [show 0<a*(b+u) by positivity]
  · rw [mul_comm g,eqH]
    linear_combination a*eqU
  · exact lt_of_le_of_lt (by gcongr : q^(2*n+1)≤qu^(2*n+1)) (priceR.trans_le (by gcongr))
  · exact l2.trans_lt (priceF.trans_le (by gcongr))


theorem switch_2_3 : Breakpoint 2 0.9 5 9 := by
  apply verify 2 0.9 5 9 5.19258 5.19259 0.195742 0.195743
    9.0472 9.0474 5.19258 5.19259 1.7423 1.7424
  all_goals first | (norm_num; done) | (intro k kp kn;interval_cases k; norm_num)

theorem switch_3_2 : Breakpoint 2 0.9 9 5 := by
  apply verify 2 0.9 9 5 9.10977 9.10978 0.108745 0.108746
    5.1569 5.1570 5.1569 5.1570 1.7664 1.7666
  all_goals first | (norm_num; done) | (intro k kp kn;interval_cases k; norm_num)

theorem switch_3_4 : Breakpoint 3 0.94 9 17 := by
  apply verify 3 0.94 9 17 9.10977 9.10978 0.110394 0.110395
    17.0139 17.0141 9.10977 9.10978 1.8676 1.8677
  all_goals first | (norm_num; done) | (intro k kp kn;interval_cases k <;> norm_num)

theorem switch_4_3 : Breakpoint 3 0.94 17 9 := by
  apply verify 3 0.94 17 9 17.05862 17.05863 0.058444 0.058445
    9.0859 9.0860 9.0859 9.0860 1.8774 1.8775
  all_goals first | (norm_num; done) | (intro k kp kn;interval_cases k <;> norm_num)


open GCDBisect

/-- Inverse of a continuing long phase, with an actual integer run. -/
theorem prepend {x y w δ : ℕ} (i : ℕ) (ip : 1 ≤ i)
    (xp : 0<x) (xy : x≤y) (cop : Nat.gcd x y=1) (run : Run δ x y 1 w) :
    ∃ p q : ℕ, 0<p ∧ p≤q ∧ Nat.gcd p q=1 ∧ Run δ p q 1 (weight δ i+w) ∧
      (p:ℝ)=↑(x+y) ∧ (↑(p+q):ℝ)=(2^i+1)*↑(x+y)+x := by
  let s := x+y
  let b := 2^i*s+x
  have sp : 0<s := by unfold s;omega
  have ys : y<s := by unfold s;omega
  have sy : s-y=x := by unfold s;omega
  obtain ⟨lo,up,res,_⟩ := back xp xy i
  change 2^i*s < b at lo
  change b < 2*(2^i*s) at up
  have ge : s ≤ 2^i*s := Nat.le_mul_of_pos_left _ (by positivity)
  refine ⟨s,b,sp,ge.trans lo.le,?_,?_,rfl,?_⟩
  · have eq := (residual sp lo up.le).2
    rw [res] at eq
    rw [← eq,← split_gcd ys,sy,Nat.gcd_comm,cop]
  · apply Run.next ip lo up.le res (by omega) ys
    rwa [sy,min_eq_right xy,max_eq_left xy]
  · dsimp only [s,b];push_cast;ring

/-- Repeat any pair of positive scales. The same input family witnesses
the alternating regime at both of its bounding prices. -/
theorem pair_run (i j k δ : ℕ) (ip : 1 ≤ i) (jp : 1 ≤ j) :
    let a := (2:ℝ)^i+1
    let b := (2:ℝ)^j+1
    let u := slope a b
    let rho := 1+a*(b+u)
    1 < rho ∧ rho^2+1=(a*b+2)*rho ∧
    ∃ x y : ℕ, 0<x ∧ x≤y ∧ Nat.gcd x y = 1 ∧
      Run δ x y 1 (k*(weight δ i+weight δ j)) ∧
      U u ↑(x+y) x = rho^k*(2+u) := by
  intro a b u rho
  have ap : 0<a := by unfold a;positivity
  have bp : 0<b := by unfold b;positivity
  have up : 0<u := (slope_eq ap bp).1
  have eq : a*u*(b+u)=b := (slope_eq ap bp).2
  refine ⟨by unfold rho;linarith [show 0<a*(b+u) by positivity],?_,?_⟩
  · unfold rho;linear_combination a*eq
  induction k with
  | zero =>
    exact ⟨1,1,by decide,le_rfl,by decide,by rw [zero_mul];exact .equal _,by norm_num [U]⟩
  | succ k ih =>
    obtain ⟨x,y,pos,ord,cop,run,id⟩ := ih
    obtain ⟨m,n,mpos,mn,mc,mrun,mx,mt⟩ := prepend i ip pos ord cop run
    obtain ⟨p,q,pp,pq,pc,pr,px,pt⟩ := prepend j jp mpos mn mc mrun
    refine ⟨p,q,pp,pq,pc,?_,?_⟩
    · rwa [Nat.succ_mul,show k*(weight δ i+weight δ j)+(weight δ i+weight δ j)=
        weight δ j+(weight δ i+k*(weight δ i+weight δ j)) by omega]
    · change (↑(m+n):ℝ) = a*↑(x+y)+x at mt
      change (↑(p+q):ℝ) = b*↑(m+n)+m at pt
      rw [pow_succ',mul_assoc,← id]
      unfold U rho
      rw [pt,px,mt,mx]
      linear_combination -(x:ℝ)*eq

end GCDPrices
