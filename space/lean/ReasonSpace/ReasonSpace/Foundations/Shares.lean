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

theorem share_pos (n : ℕ) : 0 < share n := by unfold share; positivity

@[simp] theorem mix_zero (p q : W I) : mix p q 0 = p := by simp [mix,share]
theorem mix_succ (p q : W I) (n : ℕ) : mix p q (n+1) = pair (mix p q n) q := by
  unfold mix pair share
  rw [pow_succ]; module

theorem share_tendsto : Tendsto share atTop (nhds 0) :=
  tendsto_pow_atTop_nhds_zero_of_lt_one (by norm_num) (by norm_num)

/-- Repeated mixing approaches the second list. -/
theorem mix_tendsto (p y : W I) : Tendsto (mix p y) atTop (nhds y) := by
  unfold mix
  simpa only [zero_smul,add_zero] using
    (tendsto_const_nhds (x := y)).add (share_tendsto.smul (tendsto_const_nhds (x := p-y)))

/-- Signed changes of contribution with a common power-of-two denominator.
These are bookkeeping for the proof. Only valid lists denote participants. -/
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
/-- A participant's finite list of nonnegative shares summing to one. -/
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
  ⟨a.toValid.pairing b,
      fun i => by rw [pair_apply];exact half_pos (add_pos_of_pos_of_nonneg (a.pos _) (b.nn _))⟩

theorem Full.right (a : Full p) (b : Valid q) : Full (pair q p) := by
  rw [pair_comm];exact a.left b

omit [Fintype I] in
@[simp] theorem atom_apply [DecidableEq I] (a i : I) : atom a i = if a = i then 1 else 0 := by
  simp [atom,weights,Term.eval]
theorem atom_valid (i : I) : Valid (atom i) := by
  classical
  refine ⟨Eventually.of_forall fun n a => ?_, by simp, fun a => by rw [atom_apply]; positivity⟩
  exact ⟨if i = a then 2^n else 0,by split <;> simp_all⟩
omit [Fintype I] in
theorem atom_inj : Function.Injective (atom (I := I)) := by
  classical
  intro a b e
  by_contra ne
  have := congrFun e b
  simp [ne] at this

theorem Valid.mixed {a b : W I} (u : Valid a) (v : Valid b) (k : ℕ) : Valid (mix a b k) := by
  induction k with
  | zero => simpa
  | succ k ih => rw [mix_succ];exact ih.pairing v

theorem Full.mixed {a b : W I} (u : Full a) (v : Valid b) (k : ℕ) : Full (mix a b k) := by
  induction k with
  | zero => simpa
  | succ k ih => rw [mix_succ];exact ih.left v

theorem Full.ne_atom (h : Full p) (i j : I) (ne : i ≠ j) : p ≠ atom i := by
  classical
  intro e
  have a := h.pos j
  simp [e,ne] at a

omit [Fintype I] in
theorem apart {b : I} (a : I) (e : a ≠ b) (h : 0 < p b) : atom a ≠ p := by
  classical
  intro g
  simp [← g,e] at h

omit [Fintype I] in
theorem pos_atom (i : I) : 0 < atom i i := by classical simp

omit [Fintype I] in
theorem left_ne (h : p ≠ q) : pair p q ≠ p := by
  intro e
  exact h (by calc
    p = (2:ℝ) • pair p q - p := by rw [e];module
    _ = q := by unfold pair;module)

omit [Fintype I] in
theorem right_ne (h : p ≠ q) : pair p q ≠ q := by rw [pair_comm];exact left_ne h.symm

theorem valid_weights (t : Term I) : Valid (weights t) := by
  induction t with
  | point a => exact atom_valid a
  | joint _ _ ha hb => exact ha.pairing hb

/-- Put a power-of-two list of references at the leaves of a balanced
description. Repeated references have the meaning specified in §8. -/
def balanced : (n : ℕ) → (l : List I) → l.length = 2^n → Term I
  | 0, l, h => .point (l.get ⟨0,by simp [h]⟩)
  | n+1, l, h => .joint
    (balanced n (l.take (2^n)) (by rw [List.length_take,h,pow_succ]; omega))
    (balanced n (l.drop (2^n)) (by rw [List.length_drop,h,pow_succ]; omega))

omit [Fintype I] in
theorem balanced_count [DecidableEq I] (n : ℕ) (l : List I) (h : l.length = 2^n) (i : I) :
    (l.count i : ℝ) = 2^n * weights (balanced n l h) i := by
  induction n generalizing l with
  | zero =>
    obtain ⟨j,rfl⟩ := List.length_eq_one_iff.mp (by simpa using h)
    by_cases e : i = j
    · subst j; simp [balanced,weights,Term.eval]
    · simp [balanced,weights,Term.eval,Ne.symm e]
  | succ n ih =>
    rw [balanced]
    conv_lhs => rw [← List.take_append_drop (2^n) l,List.count_append,Nat.cast_add,
      ih _ (by rw [List.length_take,h,pow_succ]; omega),
      ih _ (by rw [List.length_drop,h,pow_succ]; omega)]
    rw [fork,pow_succ (2:ℝ),Pi.smul_apply,Pi.add_apply,smul_eq_mul];ring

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
  have len : m.toList.length = 2^n := by simpa using card
  refine ⟨balanced n m.toList len,?_⟩
  funext i
  apply mul_left_cancel₀ (by positivity : (2:ℝ)^n ≠ 0)
  rw [← balanced_count,← hk,← Multiset.coe_count,Multiset.coe_toList]
  have e : m.count i = ∑ j, (k j • ({j} : Multiset I)).count i :=
    Multiset.count_sum
  simp [e,Multiset.count_nsmul,Multiset.count_singleton]

theorem Valid.onLeft {a : I} (h : Valid q) (g : 0 < p a) : 0 < pair p q a := by
  rw [pair_apply];exact half_pos (add_pos_of_pos_of_nonneg g (h.nn _))
theorem Valid.onRight {a : I} (h : Valid q) (g : 0 < p a) : 0 < pair q p a := by
  rw [pair_comm];exact h.onLeft g

/-- The Collection of two labels. -/
abbrev two (i j : I) := pair (atom i) (atom j)
theorem two_valid (a b : I) : Valid (two a b) := (atom_valid _).pairing (atom_valid _)
omit [Fintype I] in
/-- The first member of a two-label Collection has a positive share. -/
theorem two_left_pos (a b : I) : 0 < two a b a := by
  classical
  simp [two];split <;> norm_num
omit [Fintype I] in
/-- The second member of a two-label Collection has a positive share. -/
theorem two_right_pos (a b : I) : 0 < two a b b := by
  unfold two;rw [pair_comm];exact two_left_pos ..

omit [Fintype I] in
theorem two_apart {a b d : I} (ab : a ≠ b) (ad : a ≠ d) (i : I) : two i a ≠ two b d := by
  classical
  intro e
  have h := two_right_pos i a
  rw [e] at h
  simp [two,Ne.symm ab,Ne.symm ad] at h
end ReasonSpace.Paper
