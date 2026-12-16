import ReasonSpace.Foundations.Grouping

/-! Finite descriptions. Real entries are only a convenient way of storing
counts with a common power-of-two denominator. -/
noncomputable section
namespace ReasonSpace.Paper
open Filter
variable {I : Type*}
abbrev W (I : Type*) := I → ℝ
def atom (i : I) := weights (.point i)
def pair (x y : W I) := (2:ℝ)⁻¹ • (x+y)
def share (n : ℕ) := ((2:ℝ)⁻¹)^n
def mix (p q : W I) (k : ℕ) := q + share k • (p-q)

@[simp] theorem mix_zero (p q : W I) : mix p q 0 = p := by simp [mix,share]
theorem mix_succ (p q : W I) (n : ℕ) : mix p q (n+1) = pair (mix p q n) q := by
  unfold mix pair share
  rw [pow_succ]; module

def tally (I : Type*) : AddSubgroup (W I) where
  carrier := {x | ∀ᶠ n : ℕ in atTop, ∀ i, ∃ m : ℤ, (m:ℝ) = 2^n * x i}
  zero_mem' := Eventually.of_forall fun _ _ => ⟨0,by simp⟩
  add_mem' := by
    intro a b ha hb
    filter_upwards [ha,hb] with n u v i
    obtain ⟨m,e⟩ := u i
    obtain ⟨k,f⟩ := v i
    exact ⟨m+k,by simp [e,f,mul_add]⟩
  neg_mem' := by
    intro a ha
    filter_upwards [ha] with n u i
    obtain ⟨m,e⟩ := u i
    exact ⟨-m, by simp [e]⟩

theorem tally_half {x : W I} (h : x ∈ tally I) : (2:ℝ)⁻¹ • x ∈ tally I := by
  obtain ⟨k,hk⟩ := eventually_atTop.1 h
  apply eventually_atTop.2
  refine ⟨k+1,?_⟩
  rintro (_|n) hn i
  · omega
  obtain ⟨m,e⟩ := hk n (by omega) i
  exact ⟨m,by rw [e,pow_succ,Pi.smul_apply,smul_eq_mul]; ring⟩

variable [Fintype I]
structure Valid (p : W I) : Prop where
  count : p ∈ tally I
  mass : ∑ i, p i = 1
  nn : ∀ i, 0 ≤ p i

structure Full (p : W I) : Prop extends Valid p where
  pos : ∀ i, 0 < p i

variable {p q : W I}

omit [Fintype I] in
@[simp] theorem pair_apply (p q : W I) (i : I) : pair p q i = (p i + q i)/2 := by
  simp [pair,div_eq_mul_inv,mul_comm]
omit [Fintype I] in
theorem pair_comm (p q : W I) : pair p q = pair q p := by simp [pair,add_comm]
omit [Fintype I] in
@[simp] theorem pair_self (p : W I) : pair p p = p := by unfold pair; module
theorem Valid.pairing (a : Valid p) (b : Valid q) : Valid (pair p q) := by
  refine ⟨tally_half ((tally I).add_mem a.count b.count),?_,fun i => ?_⟩
  · simp [← Finset.sum_div,Finset.sum_add_distrib,a.mass,b.mass]
  · rw [pair_apply]; exact div_nonneg (add_nonneg (a.nn _) (b.nn _)) (by norm_num)

theorem Full.left (a : Full p) (b : Valid q) : Full (pair p q) :=
  ⟨a.toValid.pairing b,fun i => by rw [pair_apply];exact half_pos (add_pos_of_pos_of_nonneg (a.pos _) (b.nn _))⟩

theorem Full.right (a : Full p) (b : Valid q) : Full (pair q p) := by
  rw [pair_comm];exact a.left b

omit [Fintype I] in
@[simp] theorem atom_apply [DecidableEq I] (a i : I) : atom a i = if a = i then 1 else 0 := by
  simp [atom,weights,Term.eval]
theorem atom_valid (i : I) : Valid (atom i) := by
  classical
  refine ⟨Eventually.of_forall fun n a => ?_, by simp, fun a => by simp; split <;> norm_num⟩
  exact ⟨if i = a then 2^n else 0,by split <;> simp_all⟩
omit [Fintype I] in
theorem atom_inj : Function.Injective (atom (I := I)) := by
  classical
  intro a b e
  by_contra ne
  have := congrFun e b
  simp [ne] at this

theorem valid_weights (t : Term I) : Valid (weights t) := by
  induction t with
  | point a => exact atom_valid a
  | joint _ _ ha hb => exact ha.pairing hb

omit [Fintype I] in
private theorem tree [DecidableEq I] (n : ℕ) (l : List I) (h : l.length = 2^n) :
    ∃ t : Term I, ∀ i, (l.count i : ℝ) = 2^n * weights t i := by
  induction n generalizing l with
  | zero =>
    obtain ⟨i,rfl⟩ := List.length_eq_one_iff.mp (by simpa using h)
    refine ⟨.point i,fun j => ?_⟩
    by_cases e : j = i
    · subst j; simp [weights,Term.eval]
    · simp [weights,Term.eval,Ne.symm e]
  | succ n ih =>
    rw [pow_succ] at h
    obtain ⟨x,hx⟩ := ih (l.take (2^n)) (by rw [List.length_take,h];omega)
    obtain ⟨y,hy⟩ := ih (l.drop (2^n)) (by rw [List.length_drop,h];omega)
    refine ⟨.joint x y,fun i => ?_⟩
    conv_lhs => rw [← List.take_append_drop (2^n) l,List.count_append,Nat.cast_add,hx,hy]
    rw [fork,pow_succ,Pi.smul_apply,Pi.add_apply,smul_eq_mul];ring

theorem Valid.finite (hp : Valid p) : ∃ t : Term I, weights t = p := by
  classical
  obtain ⟨n,hn⟩ := (show ∀ᶠ n : ℕ in atTop, ∀ i, ∃ m : ℤ, (m:ℝ) = 2^n * p i from hp.count).exists
  have aux (i : I) : ∃ k : ℕ, (k:ℝ) = 2^n * p i := by
    obtain ⟨m,e⟩ := hn i
    have a : 0 ≤ (m:ℝ) := e.symm ▸ mul_nonneg (by positivity) (hp.nn i)
    refine ⟨m.toNat,?_⟩
    rw [← e,← Int.cast_natCast,Int.toNat_of_nonneg (by exact_mod_cast a)]
  choose k hk using aux
  let m : Multiset I := ∑ i, k i • ({i} : Multiset I)
  have card : m.card = 2^n := by
    unfold m
    simp only [Multiset.card_sum,Multiset.card_nsmul,Multiset.card_singleton,mul_one]
    apply Nat.cast_injective (R := ℝ)
    simp [hk,← Finset.mul_sum,hp.mass]
  obtain ⟨t,ht⟩ := tree n m.toList (by simpa using card)
  refine ⟨t,?_⟩
  funext i
  apply mul_left_cancel₀ (by positivity : (2:ℝ)^n ≠ 0)
  rw [← ht,← hk,← Multiset.coe_count,Multiset.coe_toList]
  have e : m.count i = ∑ j, (k j • ({j} : Multiset I)).count i :=
    Multiset.count_sum
  simp [e,Multiset.count_nsmul,Multiset.count_singleton]
end ReasonSpace.Paper
