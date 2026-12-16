import Tail

/-! Two distinct cuts in one interval during a short sequence of
placements leave an integer combination of the two input coordinates. -/
namespace GCDHandoff
open Finset

/-- u and v give the single helper Z = u p + v q. -/
def atRatio (r : Row) (u v t : ℚ) :=
  (r.1:ℚ)*t + r.2.1 + r.2.2*(u*t+v)

theorem coefficient {n h : ℕ} {S : Set Row} (path : Draw n h S)
    {x y z : Row} (hx : x∈S) (hy : y∈S) (hz : z∈S)
    {k e : ℤ} (scale : k=1 ∨ k=2) (side : e=1 ∨ e= -1)
    {u v : ℤ} (bound : Narrow 1 u v) :
    |proj u v (query k e x y z)| ≤ 3*2^n := by
  have s := (width path (by decide) bound).2
  have a := s x hx y hy
  have b := s y hy x hx
  have c := s x hx z hz
  have d := s z hz x hx
  rw [show proj u v (query k e x y z) =
      k*(proj u v x-proj u v y)+e*(proj u v x-proj u v z) by simp [proj,query];ring]
  rcases scale with rfl|rfl <;> rcases side with rfl|rfl <;>
    rw [abs_le] <;> constructor <;> linarith

/-- An actual query within a block of at most s placements. -/
structure Local (s : ℕ) (r : Row) where
  n : ℕ
  h : ℕ
  S : Set Row
  draw : Draw n h S
  limit : n≤s
  x : Row
  y : Row
  z : Row
  sx : x∈S
  sy : y∈S
  sz : z∈S
  k : ℤ
  e : ℤ
  scale : k=1 ∨ k=2
  side : e=1 ∨ e= -1
  eq : r=query k e x y z

theorem local_size {s : ℕ} {r : Row} (a : Local s r) :
    |r.1| ≤ 3*(2:ℤ)^s ∧ |r.2.2| ≤ 3*(2:ℤ)^s := by
  have le := pow_le_pow_right₀ (by decide : (1:ℤ)≤2) a.limit
  have f := @coefficient _ _ _ a.draw _ _ _ a.sx a.sy a.sz _ _ a.scale a.side
  have p := f (u:=1) (v:=0) (by unfold Narrow;decide)
  have q := f (u:=0) (v:=1) (by unfold Narrow;decide)
  simp only [proj,one_mul,zero_mul,zero_add,add_zero,← a.eq] at p q
  constructor <;> linarith

def lin (a b : ℤ) (t : ℚ) := (a:ℚ)*t+b

/-- Eliminating the surviving helper. Independence here follows from
different roots of the two nonconstant affine functions. -/
theorem remove {H : ℤ} (hp : 1≤H) {r w : Row}
    (rs : |r.1|≤H ∧ |r.2.2|≤H) (ws : |w.1|≤H ∧ |w.2.2|≤H)
    (u v x y : ℚ) (zero : atRatio r u v x = 0)
    (other : atRatio w u v x ≠ 0) (strict : atRatio r u v y ≠ 0) :
    ∃ a b i j : ℤ, |a| ≤ 2*H^2 ∧ |i|≤H ∧ |j|≤H ∧ (a≠0 ∨ b≠0) ∧
      ∀ t, lin a b t = i*atRatio r u v t + j*atRatio w u v t := by
  by_cases e : r.2.2=0
  · have large : H ≤ 2*H^2 := by nlinarith
    refine ⟨r.1,r.2.1,1,0,rs.1.trans large,by simpa,by simp;omega,?_,?_⟩
    · by_contra! both
      simp [atRatio,both.1,both.2,e] at strict
    · intro t;simp [lin,atRatio,e]
  let a := w.2.2*r.1-r.2.2*w.1
  let b := w.2.2*r.2.1-r.2.2*w.2.1
  have id (t : ℚ) : lin a b t = w.2.2*atRatio r u v t + (-r.2.2:ℤ)*atRatio w u v t := by
    unfold lin a b atRatio;push_cast;ring
  refine ⟨a,b,w.2.2,-r.2.2,?_,ws.2,by rw [abs_neg];exact rs.2,?_,id⟩
  · unfold a
    apply (abs_sub _ _).trans
    rw [abs_mul,abs_mul,show 2*H^2=H*H+H*H by ring]
    have h := rs.1
    have l := rs.2
    have m := ws.1
    have n := ws.2
    gcongr
  · by_contra! both
    have h := id x
    simp [lin,both.1,both.2,zero,e,other] at h

theorem near_size {H G : ℕ} (gp : 1≤G) {u v t x : ℚ}
    (us : |u|≤G) {r : Row} (rs : |r.1|≤(H:ℤ) ∧ |r.2.2|≤(H:ℤ))
    (zero : atRatio r u v x = 0) {D : ℕ} (near : |t-x| *D≤1) :
    |atRatio r u v t| *D ≤ 2*(H:ℚ)*G := by
  have linid : atRatio r u v t = ((r.1:ℚ)+r.2.2*u)*(t-x) := by
    unfold atRatio at *
    linear_combination zero
  have x1 : |(r.1:ℚ)|≤H := by exact_mod_cast rs.1
  have x2 : |(r.2.2:ℚ)|≤H := by exact_mod_cast rs.2
  have y : |(r.1:ℚ)+r.2.2*u| ≤ 2*(H:ℚ)*G := by
    apply (abs_add_le _ _).trans
    rw [abs_mul]
    have h : (1:ℚ)≤G := by exact_mod_cast gp
    linarith [mul_le_mul x2 us (abs_nonneg _) (by positivity),
      mul_le_mul_of_nonneg_left h (by positivity : (0:ℚ)≤H)]
  rw [linid,abs_mul,mul_assoc]
  exact (mul_le_mul_of_nonneg_left near (abs_nonneg _)).trans (by simpa using y)

def closeBand (q B d : ℕ) := (range q).filter fun p => (d*p+B)%q ≤ 2*B
def nearExceptions (q A B : ℕ) := (Icc 1 A).biUnion (closeBand q B)

theorem close_count {q A B : ℕ} (ab : A≤B) (bq : B<q) :
    (nearExceptions q A B).card ≤ A*(6*B) := by
  apply card_biUnion_le.trans
  have id : A*(6*B) = ∑ _ ∈ Icc 1 A, 6*B := by simp [Nat.card_Icc]
  rw [id]
  apply sum_le_sum
  intro d hd
  obtain ⟨dp,da⟩ := mem_Icc.mp hd
  apply le_trans _ (cost_per_band dp (da.trans ab))
  let target := range (d+1) ×ˢ range (2*B/d+1)
  suffices (closeBand q B d).card ≤ target.card by simpa [size,target]
  apply card_le_card_of_injOn (bucket d B q)
  · intro p hp
    obtain ⟨hq,close⟩ := mem_filter.mp hp
    apply mem_product.mpr
    constructor
    · apply mem_range.mpr
      apply (Nat.div_lt_iff_lt_mul (by omega : 0<q)).mpr
      rw [add_mul,one_mul]
      exact Nat.add_lt_add (Nat.mul_lt_mul_of_pos_left (mem_range.mp hq) dp) bq
    · exact mem_range.mpr (Nat.lt_succ_of_le (Nat.div_le_div_right close))
  · intro p _ r _ eq
    exact bucket_inj dp eq

theorem small_form {p q A B : ℕ} (pq : p<q) (bq : B<q)
    {a b : ℤ} (nz : a≠0 ∨ b≠0) (size : |a|≤(A:ℤ))
    (lo : |a*p+b*q|≤(B:ℤ)) : p∈nearExceptions q A B := by
  rw [abs_le] at size
  have an : a ≠ 0 := by
    intro h
    have bp : 1≤|b| := by
      have := nz.resolve_left (not_not.mpr h)
      rw [le_abs];omega
    rw [h,zero_mul,zero_add,abs_mul,abs_of_nonneg (by positivity : 0≤(q:ℤ))] at lo
    have := mul_le_mul_of_nonneg_right bp (by positivity : (0:ℤ)≤q)
    omega
  have result (d : ℕ) (dd : 1≤d) (top : d≤A) (j : ℤ)
      (le : |(d:ℤ)*p+j*q|≤(B:ℤ)) : p∈nearExceptions q A B := by
    refine mem_biUnion.mpr ⟨d,mem_Icc.mpr ⟨dd,top⟩,mem_filter.mpr ⟨mem_range.mpr pq,?_⟩⟩
    rw [abs_le] at le
    have h : d*p+B ≡ ((d:ℤ)*p+j*q+B).toNat [MOD q] := by
      rw [Nat.modEq_iff_dvd];refine ⟨j,?_⟩
      rw [Int.toNat_of_nonneg (by omega)]
      push_cast;ring
    unfold Nat.ModEq at h
    exact h.le.trans ((Nat.mod_le _ _).trans (by omega))
  rcases lt_or_gt_of_ne an with h|h
  · apply result a.natAbs (by omega) (by omega) (-b)
    rw [show (a.natAbs:ℤ) = -a by omega,neg_mul,neg_mul,← neg_add,abs_neg]
    exact lo
  · apply result a.natAbs (by omega) (by omega) b
    rwa [show (a.natAbs:ℤ)=a by omega]

theorem two_cuts {p q s M D B : ℕ} (pq : p<q) (bq : B<q) (dp : 0<D)
    (limit : 4*(3*2^s)^2*2^M*q ≤ B*D)
    {r w : Row} (rr : Local s r) (ww : Local s w)
    {u v x y : ℚ} (us : |u| ≤ (2:ℚ)^M)
    (rx : atRatio r u v x = 0) (wy : atRatio w u v y = 0)
    (ry : atRatio r u v y ≠ 0) (wx : atRatio w u v x ≠ 0)
    (cx : |(p:ℚ)/q-x| * D ≤ 1) (cy : |(p:ℚ)/q-y| * D ≤ 1) :
    p ∈ nearExceptions q (2*(3*2^s)^2) B := by
  let H := 3*2^s
  have hp : 1≤H := by unfold H;exact Nat.one_le_iff_ne_zero.mpr (by positivity)
  have rs : |r.1|≤(H:ℤ) ∧ |r.2.2|≤(H:ℤ) := by unfold H;exact_mod_cast local_size rr
  have ws : |w.1|≤(H:ℤ) ∧ |w.2.2|≤(H:ℤ) := by unfold H;exact_mod_cast local_size ww
  obtain ⟨a,b,i,j,sa,si,sj,nz,id⟩ := remove (by exact_mod_cast hp) rs ws u v x y rx wx ry
  apply small_form pq bq nz (by unfold H at sa;exact_mod_cast sa)
  have qp : (0:ℚ)<q := by exact_mod_cast (show 0<q by omega)
  have gp : 1≤(2:ℕ)^M := Nat.one_le_pow _ _ (by decide)
  have small : |u|≤((2^M:ℕ):ℚ) := by simpa
  have m := near_size gp small rs rx cx
  have n := near_size gp small ws wy cy
  have ii : |(i:ℚ)|≤H := by exact_mod_cast si
  have jj : |(j:ℚ)|≤H := by exact_mod_cast sj
  have Dp : (0:ℚ)<D := by exact_mod_cast dp
  have comb : |lin a b ((p:ℚ)/q)| * D ≤ 4*(H:ℚ)^2*2^M := by
    rw [id]
    apply (mul_le_mul_of_nonneg_right (abs_add_le _ _) Dp.le).trans
    rw [add_mul,abs_mul,abs_mul]
    push_cast at m n
    have mi := mul_le_mul ii m (by positivity) (by positivity)
    have nj := mul_le_mul jj n (by positivity) (by positivity)
    linarith
  have lim : 4*(H:ℚ)^2*2^M*q ≤ (B:ℚ)*D := by unfold H;exact_mod_cast limit
  have bd := (mul_le_mul_of_nonneg_right comb qp.le).trans lim
  have ee : |lin a b ((p:ℚ)/q)| * D*q = |(a:ℚ)*p+b*q| * D := by
    rw [mul_right_comm,← abs_of_pos qp,← abs_mul,abs_of_pos qp]
    unfold lin;congr 2;field_simp
  rw [ee] at bd
  exact_mod_cast (le_of_mul_le_mul_right bd Dp)

end GCDHandoff
