import Knowing.ParallelLimit

/-! # Use singletons and larger reply words for different groups of labels -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

abbrev Large (q : ℕ) := ↥(univ \ words q 1 : Finset (Finset (Fin q)))
abbrev Position (q b : ℕ) := Fin q × Finset (Fin b)
abbrev Item (q b : ℕ) := (Fin q × Fin b) ⊕ Large q

variable {q b k : ℕ}

def parTable (q b : ℕ) : Item q b → Finset (Position q b)
  | .inl (i,z) => univ.filter fun p => p.1 = i ∧ z ∈ p.2
  | .inr S => univ.filter fun p => p.1 ∈ S.val

def query (f : Item q b → Bool) (i : Fin q) : Option (Position q b) :=
  some (i, univ.filter (fun j => f (.inl (i,j)) = true))

def classify (f : Item q b → Bool) (S : Finset (Fin q)) :=
  if h : S ∈ (univ \ words q 1 : Finset (Finset (Fin q))) then f (.inr ⟨S,h⟩)
  else decide (0 < S.card)

theorem classify_little (f : Item q b → Bool) (S : Finset (Fin q)) (le : S.card ≤ 1) :
    classify f S = decide (0 < S.card) := by
  have m : S ∈ words q 1 := mem_filter.mpr ⟨mem_univ _,le⟩
  exact dite_eq_right fun n => (mem_sdiff.mp n).2 m

theorem all_predicates (q b : ℕ) : Parallel (parTable q b) q := by
  intro f
  refine ⟨query f,?_,classify f,?_⟩
  · intro i j a hi hj
    exact congrArg Prod.fst (Option.some.inj (hi.trans hj.symm))
  rintro (⟨i,z⟩|S)
  · have v : view univ (query f) (parTable q b (.inl (i,z))) =
        if f (.inl (i,z)) then {i} else ∅ := by
      ext j
      by_cases h : j=i
      · subst j
        cases eq : f (.inl (i,z)) <;> simp [view,parTable,query,yes,eq]
      cases f (.inl (i,z)) <;> simp [view,parTable,query,yes,h]
    rw [v]
    cases f (.inl (i,z)) <;> simp only [Bool.false_eq_true,↓reduceIte] <;>
      rw [classify_little _ _ (by simp)] <;> simp
  have v : view univ (query f) (parTable q b (.inr S)) = S.val := by
    ext i
    simp [view,parTable,query,yes]
  rw [v,classify,dite_eq_left S.property]

theorem par_capacity (fit : q*2^b ≤ k) (x : Item q b) : (parTable q b x).card ≤ k := by
  apply (card_le_univ _).trans
  simpa [Position] using fit

theorem large_count (q : ℕ) : Fintype.card (Large q) + (q+1) = 2^q := by
  have cap : (words q 1).card = q+1 := by
    rw [word_count,layer,sum_range_succ]
    simp [add_comm]
  rw [Fintype.card_coe,← cap,card_sdiff_add_card_eq_card (subset_univ _)]
  simp

theorem mix (fit : q*2^b ≤ k) :
    ∃ n, Printed q k n ∧ n+(q+1) = q*b + 2^q := by
  refine ⟨_,⟨_,_,inferInstance,parTable q b,rfl,par_capacity fit,all_predicates q b⟩,?_⟩
  rw [Fintype.card_sum,Fintype.card_prod,Fintype.card_fin,Fintype.card_fin,add_assoc,large_count]

theorem parallel_lower (q k : ℕ) :
    ∃ n, Printed q k n ∧ layer q k + q*bits k ≤ n + q*(q+3) := by
  by_cases high : k < q
  · have h : bits k ≤ q := Nat.clog_le_of_le_pow ((show k+1 ≤ q from high).trans (Nat.lt_pow_self (by decide : 1<2)).le)
    exact ⟨_,raw_table q k,Nat.add_le_add_left (Nat.mul_le_mul_left _ (by omega)) _⟩
  cases q with
  | zero => exact ⟨_,raw_table _ _,by simp⟩
  | succ q =>
    let d := Nat.log 2 (k/(q+1))
    have p : 0 < k/(q+1) := Nat.div_pos (Nat.le_of_not_gt high) (Nat.succ_pos _)
    have cap : (q+1)*2^d ≤ k := by
      rw [mul_comm]
      exact (Nat.le_div_iff_mul_le (Nat.succ_pos _)).mp (Nat.pow_log_le_self _ p.ne')
    have l : bits k ≤ q+1+(d+1) := by
      apply Nat.clog_le_of_le_pow
      rw [pow_add,mul_comm]
      have u : k < 2^(d+1)*(q+1) := (Nat.div_lt_iff_lt_mul (Nat.succ_pos _)).mp
        (Nat.lt_pow_succ_log_self (by decide) _)
      exact u.trans_le (Nat.mul_le_mul_left _ (Nat.lt_pow_self (by decide : 1<2)).le)
    obtain ⟨n,yes,eq⟩ := mix cap
    refine ⟨n,yes,?_⟩
    rw [word_exact (Nat.le_of_not_gt high)]
    have e := Nat.mul_le_mul_left (q+1) l
    nlinarith

theorem parallel (q k : ℕ) :
    ∃ n, Printed q k n ∧ layer q k + q*bits k ≤ n + q*(q+3) ∧
      ∀ m, Printed q k m → m ≤ layer q k + q*bits k + q*(2*q+13) := by
  obtain ⟨n,p,h⟩ := parallel_lower q k
  exact ⟨n,p,h,fun _ y => parallel_upper y⟩

end Knowing.Capacity
