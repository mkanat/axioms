import Handoff

/-! Count inputs which can turn an isolating tie into a unit on a short
continuation. No modular inverse is supplied to the solver. -/
namespace GCDHandoff
open Finset

def inverse (p q : ℕ) := (p.gcdA q % (q:ℤ)).toNat

theorem inv_eq {p q : ℕ} (cop : p.Coprime q) (qp : 0<q) :
    inverse p q < q ∧ ∃ k : ℤ, (p:ℤ)*inverse p q = 1+q*k := by
  have pos : (0:ℤ)<q := by exact_mod_cast qp
  have lo := Int.emod_nonneg (p.gcdA q) pos.ne'
  have hi := Int.emod_lt_of_pos (p.gcdA q) pos
  unfold inverse
  refine ⟨by omega,-p*(p.gcdA q / (q:ℤ))-p.gcdB q,?_⟩
  have eq := Nat.gcd_eq_gcd_ab p q
  rw [show p.gcd q=1 from cop,Nat.cast_one] at eq
  rw [Int.toNat_of_nonneg lo,Int.emod_def]
  linear_combination -eq

theorem inj {p r q : ℕ} (a : p.Coprime q) (b : r.Coprime q) (x : p<q) (y : r<q)
    (same : inverse p q = inverse r q) : p=r := by
  obtain ⟨_,i,m⟩ := inv_eq a (by omega)
  obtain ⟨_,j,n⟩ := inv_eq b (by omega)
  rw [same] at m
  have h : p ≡ r [MOD q] := by
    rw [Nat.modEq_iff_dvd]
    refine ⟨p*j-r*i,?_⟩
    linear_combination (p:ℤ)*n - (r:ℤ)*m
  rwa [Nat.ModEq,Nat.mod_eq_of_lt x,Nat.mod_eq_of_lt y] at h

theorem window {p q d M : ℕ} {a b : ℤ} (cop : p.Coprime q) (qp : 0<q)
    (bound : a.natAbs ≤ M) (id : a*p+b*q=d) :
    (d*inverse p q + M) % q ≤ 2*M := by
  obtain ⟨_,i,e⟩ := inv_eq cop qp
  have h : d*inverse p q + M ≡ (a+M).toNat [MOD q] := by
    rw [Nat.modEq_iff_dvd]
    refine ⟨-a*i-b*inverse p q,?_⟩
    rw [Int.toNat_of_nonneg (by omega)]
    push_cast
    linear_combination (inverse p q:ℤ)*id - a*e
  unfold Nat.ModEq at h
  exact h.le.trans ((Nat.mod_le _ _).trans (by omega))

def bucket (d M q s : ℕ) := ((d*s+M)/q, ((d*s+M)%q)/d)

theorem bucket_inj {d M q s t : ℕ} (dp : 0<d)
    (eq : bucket d M q s = bucket d M q t) : s=t := by
  obtain ⟨a,b⟩ := Prod.mk.inj eq
  have qs := Nat.div_add_mod (d*s+M) q
  have qt := Nat.div_add_mod (d*t+M) q
  rw [a] at qs
  have rs := Nat.div_add_mod ((d*s+M)%q) d
  have rt := Nat.div_add_mod ((d*t+M)%q) d
  rw [b] at rs
  have us := Nat.mod_lt ((d*s+M)%q) dp
  have ut := Nat.mod_lt ((d*t+M)%q) dp
  rcases lt_trichotomy s t with l|l|l
  · have := Nat.mul_le_mul_left d (show s+1≤t from l)
    rw [Nat.mul_succ] at this;omega
  · exact l
  · have := Nat.mul_le_mul_left d (show t+1≤s from l)
    rw [Nat.mul_succ] at this;omega

def pool (q : ℕ) := (range q).filter fun p => q.Coprime p

def band (q M d : ℕ) :=
  (pool q).filter fun p => (d*inverse p q + M) % q ≤ 2*M

def size (M d : ℕ) := (d+1)*(2*M/d+1)

theorem band_bound {q M d : ℕ} (dp : 0<d) : (band q M d).card ≤ size M d := by
  by_cases small : q ≤ M
  · apply (card_filter_le _ _).trans
    apply (card_filter_le _ _).trans
    rw [card_range]
    have le := Nat.div_add_mod (2*M) d
    have lt := Nat.mod_lt (2*M) dp
    unfold size
    rw [add_mul,mul_add]
    omega
  have pos : 0<q := by omega
  let target := range (d+1) ×ˢ range (2*M/d+1)
  suffices (band q M d).card ≤ target.card by simpa [size,target]
  apply card_le_card_of_injOn (fun p => bucket d M q (inverse p q))
  · intro p hp
    obtain ⟨inpool,close⟩ := mem_filter.mp hp
    have lt := (inv_eq (mem_filter.mp inpool).2.symm pos).1
    apply mem_product.mpr
    constructor
    · apply mem_range.mpr
      apply (Nat.div_lt_iff_lt_mul pos).mpr
      rw [add_mul,one_mul]
      exact Nat.add_lt_add (Nat.mul_lt_mul_of_pos_left lt dp) (by omega)
    · exact mem_range.mpr (Nat.lt_succ_of_le (Nat.div_le_div_right close))
  · intro p hp r hr eq
    obtain ⟨a,b⟩ := mem_filter.mp (mem_filter.mp hp).1
    obtain ⟨x,y⟩ := mem_filter.mp (mem_filter.mp hr).1
    exact inj b.symm y.symm (mem_range.mp a) (mem_range.mp x) (bucket_inj dp eq)

/-- All possible right sides, duplicates removed. -/
def rhs (l : ℕ) :=
  ((range (l+2)) ×ˢ Icc 1 6).image fun hc : ℕ × ℕ => hc.2*2^hc.1

def exceptions (q l : ℕ) := (rhs l).biUnion (band q (12*2^l))
def allowance (l : ℕ) := ∑ d ∈ rhs l, size (12*2^l) d
def hard (q l : ℕ) := pool q \ exceptions q l

theorem excludes {p q l : ℕ} (hard_input : p∈hard q l) : ¬Short p q l := by
  obtain ⟨ok,miss⟩ := mem_sdiff.mp hard_input
  obtain ⟨a,b⟩ := mem_filter.mp ok
  have qp : 0<q := lt_of_le_of_lt (Nat.zero_le _) (mem_range.mp a)
  rintro ⟨h,c,x,y,hb,cp,cb,bd,eq⟩
  apply miss
  apply mem_biUnion.mpr
  refine ⟨c*2^h,mem_image.mpr ⟨(h,c),mem_product.mpr ⟨mem_range.mpr (by omega),
    mem_Icc.mpr ⟨cp,cb⟩⟩,rfl⟩,mem_filter.mpr ⟨ok,?_⟩⟩
  exact window b.symm qp bd (by exact_mod_cast eq)

theorem count_hard (q l : ℕ) : q.totient ≤ (hard q l).card + allowance l := by
  have small : (exceptions q l).card ≤ allowance l := by
    apply card_biUnion_le.trans
    apply sum_le_sum
    intro d hd
    obtain ⟨⟨h,c⟩,mem,rfl⟩ := mem_image.mp hd
    have cp : 0<c := (mem_Icc.mp (mem_product.mp mem).2).1
    exact band_bound (by dsimp;positivity)
  have le : (pool q).card ≤ (hard q l ∪ exceptions q l).card := by
    apply card_le_card
    intro p hp
    by_cases h : p ∈ exceptions q l
    · exact mem_union_right _ h
    · exact mem_union_left _ (mem_sdiff.mpr ⟨hp,h⟩)
  exact le.trans ((card_union_le _ _).trans (Nat.add_le_add_left small _))

theorem allowance_small :
    allowance 0 = 333 ∧ allowance 1 = 818 ∧ allowance 2 = 1932 ∧ allowance 3 = 4444 := by
  decide +kernel

theorem cost_per_band {d M : ℕ} (pos : 0<d) (le : d≤M) : size M d ≤ 6*M := by
  have a := Nat.mul_div_le (2*M) d
  have b := Nat.div_le_self (2*M) d
  unfold size
  rw [add_mul,mul_add]
  omega

theorem allowance_growth (l : ℕ) : allowance l ≤ 432*(l+2)*2^l := by
  have card : (rhs l).card ≤ (l+2)*6 :=
    card_image_le.trans (by simp [Nat.card_Icc])
  have bound : allowance l ≤ ∑ _ ∈ rhs l, 6*(12*2^l) := by
    apply sum_le_sum
    intro d hd
    obtain ⟨⟨h,c⟩,mem,rfl⟩ := mem_image.mp hd
    obtain ⟨ht,ct⟩ := mem_product.mp mem
    have cp : 0<c := (mem_Icc.mp ct).1
    have cb : c≤6 := (mem_Icc.mp ct).2
    have hb : h≤l+1 := Nat.le_of_lt_succ (mem_range.mp ht)
    apply cost_per_band (by dsimp;positivity)
    apply (Nat.mul_le_mul cb (Nat.pow_le_pow_right (by decide : 0<2) hb)).trans
    rw [pow_succ];exact le_of_eq (by ring)
  rw [sum_const,smul_eq_mul] at bound
  apply bound.trans
  apply (Nat.mul_le_mul_right _ card).trans
  exact le_of_eq (by ring)

end GCDHandoff
