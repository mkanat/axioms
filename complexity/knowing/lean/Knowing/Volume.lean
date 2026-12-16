import Knowing.IntegerTest
import Mathlib.Data.Fintype.Perm

/-!
# There are few successful deletions

The determinant is a positive integer. Raise it to twice the dimension
and multiply by two for each remaining auxiliary row. Every deletion
at least halves the result. This is a bound in the proof only.
-/

noncomputable section
namespace Knowing.Table
open Matrix Finset Batch
open scoped Classical

variable {I J : Type} [Fintype J] {V : I → J → ℤ} {s marks : Finset I}

theorem volume_size (small : ∀ i j, (V i j).natAbs ≤ 1) (s : Finset I) :
    (volume V s).natAbs ≤ (Fintype.card J * s.card)^Fintype.card J := by
  have one (a b : J) : (moment V s a b).natAbs ≤ s.card := by
    rw [moment_apply]
    refine (Int.natAbs_sum_le ..).trans ?_
    calc
      _ ≤ ∑ _i ∈ s, (1:ℕ) := sum_le_sum fun i _ => by
        rw [Int.natAbs_mul]
        exact Nat.mul_le_mul (small i a) (small i b)
      _ = _ := by simp
  rw [volume,det_apply']
  apply (Int.natAbs_sum_le ..).trans
  calc
    _ ≤ ∑ _ : Equiv.Perm J, s.card^Fintype.card J := by
      apply sum_le_sum
      intro σ _
      rw [Int.natAbs_mul,Int.cast_id,Int.units_natAbs,one_mul,Int.natAbs_prod]
      simpa using Finset.prod_le_prod (s:=univ) (fun i _ => one (σ i) i)
    _ ≤ _ := by
      rw [sum_const,card_univ,smul_eq_mul,Fintype.card_perm,mul_pow]
      exact Nat.mul_le_mul_right _ (Nat.factorial_le_pow _)

theorem volume_mono (h : 0 < volume V s) {i : I} (hi : i ∈ s) :
    (volume V (s.erase i)).natAbs ≤ (volume V s).natAbs := by
  have step := drop_det (volume_pos h).ne' hi
  have p := volume_pos h
  have le : (moment (lift V) (s.erase i)).det ≤ (moment (lift V) s).det := by
    rw [step,energy p.ne']
    apply mul_le_of_le_one_right p.le
    exact sub_le_self _ (sum_nonneg fun _ _ => sq_nonneg _)
  rw [← cast_volume,← cast_volume] at le
  have b : volume V (s.erase i) ≤ volume V s := by exact_mod_cast le
  have := volume_nonneg V (s.erase i)
  omega

theorem halves {a b : ℕ} (hb : 0 < b) (n : ℕ)
    (drop : (n:ℤ) * b < (n-1:ℤ) * a) : 2 * b^n ≤ a^n := by
  have r : (n:ℝ) * b < ((n:ℝ)-1) * a := by exact_mod_cast drop
  have bp : 0 < (b:ℝ) := by exact_mod_cast hb
  have u : (b:ℝ) ≤ a := by
    by_contra! bad
    nlinarith [mul_le_mul_of_nonneg_left bad.le (Nat.cast_nonneg (α:=ℝ) n)]
  have q : 0 ≤ ((a:ℝ)-b)/b := div_nonneg (by linarith) bp.le
  have k : 1 ≤ n * (((a:ℝ)-b)/b) := by
    rw [← mul_div_assoc,le_div_iff₀ bp]
    linarith
  have le : (2:ℝ) ≤ ((a:ℝ)/b)^n := by
    have e : (a:ℝ)/b = 1 + (a-b:ℝ)/b := by field_simp; ring
    rw [e]
    exact le_trans (by linarith) (one_add_mul_le_pow (by linarith : (-2:ℝ) ≤ (a-b:ℝ)/b) n)
  rw [div_pow,le_div_iff₀ (pow_pos bp _)] at le
  exact_mod_cast le

def potential (V : I → J → ℤ) (marks s : Finset I) : ℕ :=
  2 ^ (s ∩ marks).card * (volume V s).natAbs ^ (2 * Fintype.card J)

theorem cheaper (h : 0 < volume V s) {i : I} (hi : i ∈ deletable V marks s) :
    2 * potential V marks (s.erase i) ≤ potential V marks s := by
  obtain ⟨here,yes,case⟩ := mem_filter.mp hi
  have e : s.erase i ∩ marks = (s ∩ marks).erase i := by ext; simp
  rw [potential,potential,e]
  rcases case with aux|real
  · have c := card_erase_add_one (mem_inter.mpr ⟨here,aux⟩)
    rw [← c,pow_succ,← mul_assoc,mul_comm 2]
    exact Nat.mul_le_mul_left _ (Nat.pow_le_pow_left (volume_mono h here) _)
  have step : 2 * (volume V (s.erase i)).natAbs ^ (2 * Fintype.card J) ≤
      (volume V s).natAbs ^ (2 * Fintype.card J) := by
    apply halves (by omega)
    rw [Int.natCast_natAbs,Int.natCast_natAbs,abs_of_pos h,abs_of_pos yes]
    push_cast
    exact real
  rw [mul_left_comm]
  exact Nat.mul_le_mul (Nat.pow_le_pow_right (by decide) (card_le_card (erase_subset _ _))) step


/-- There are more parity positions than can be lost to the potential
bound, even after reserving one position per coordinate. -/
def arity (d : ℕ) := 3 * (Nat.clog 2 (d + 2) + 1)

theorem room (d : ℕ) : d + ((d + arity d)*d)*(2*d) + d < 2^arity d := by
  have r : arity d ≤ 3*(d+2+1) := Nat.mul_le_mul_left _ (Nat.add_le_add_right (Fast.clog_le _) _)
  calc
    _ ≤ d + ((d+3*(d+2+1))*d)*(2*d) + d := by gcongr
    _ < (2*(d+2))^3 := by
      simp only [show (2*(d+2))^3 = 8*d^3 + 48*d^2 + 96*d + 64 by ring]
      nlinarith
    _ ≤ _ := by
      rw [arity,mul_comm 3,pow_mul,pow_succ 2 (Nat.clog 2 (d+2)),mul_comm 2 (d+2)]
      exact Nat.pow_le_pow_left (Nat.mul_le_mul_right 2 (Nat.le_pow_clog (by decide : 1 < 2) _)) _

theorem space (d : ℕ) : d < Fintype.card (Masks (arity d)) := by
  have h := room d
  simp only [Masks,Fintype.card_fun,Fintype.card_fin,Fintype.card_bool]
  omega

theorem initial_cost (V : I → J → ℤ) (marks : Finset I) [Fintype I] :
    potential V marks univ = 2^marks.card * (volume V univ).natAbs ^ (2 * Fintype.card J) := by
  rw [potential,univ_inter]

theorem budget {d : ℕ} {V : Masks (arity d) → Fin d → ℤ}
    (small : ∀ i j, (V i j).natAbs ≤ 1) (marks : Finset (Masks (arity d)))
    (k : marks.card = d) :
    potential V marks univ * 2^d < 2^Fintype.card (Masks (arity d)) := by
  have card : Fintype.card (Masks (arity d)) = 2^arity d := by simp [Masks]
  have u := volume_size small univ
  rw [card_univ,Fintype.card_fin,card] at u
  have e := Nat.mul_le_mul_right (2^arity d) (Nat.lt_two_pow_self (n:=d)).le
  have le := u.trans (Nat.pow_le_pow_left e _)
  rw [← pow_add,← pow_mul] at le
  rw [initial_cost,k,Fintype.card_fin,card]
  calc
    _ ≤ 2^d * (2^((d + arity d)*d))^(2*d) * 2^d := by gcongr
    _ < _ := by
      rw [← pow_mul,← pow_add,← pow_add]
      exact Nat.pow_lt_pow_right (by decide) (room d)

variable [Fintype I] [Fast.Code I]

def trim (V : I → J → ℤ) (marks s : Finset I) :=
  if p : (deletable V marks s).Nonempty then s.erase (Fast.first _ p) else s

def rest (V : I → J → ℤ) (marks : Finset I) :=
  (trim V marks)^[Fintype.card I] univ

theorem after (V : I → J → ℤ) (marks : Finset I) (h : 0 < volume V univ) (n : ℕ) :
    let t := (trim V marks)^[n] univ
    0 < volume V t ∧
    potential V marks t * 2^Fintype.card I ≤ potential V marks univ * 2^t.card ∧
    (deletable V marks t = ∅ ∨ t.card + n ≤ Fintype.card I) := by
  induction n with
  | zero => simp [h]
  | succ n ih =>
    rw [Function.iterate_succ_apply']
    let s := (trim V marks)^[n] univ
    obtain ⟨pos,money,num⟩ := ih
    dsimp only [trim]
    by_cases p : (deletable V marks s).Nonempty
    · rw [dite_eq_left p]
      let i := Fast.first _ p
      have chosen : i ∈ deletable V marks s := Fast.picked _ p
      obtain ⟨here,yes,_⟩ := mem_filter.mp chosen
      have cut := cheaper pos chosen
      have sz := card_erase_add_one here
      have count : s.card + n ≤ Fintype.card I := num.resolve_left p.ne_empty
      refine ⟨yes,?_,Or.inr ?_⟩
      · apply Nat.le_of_mul_le_mul_left _ (by decide : 0 < 2)
        rw [← mul_assoc,mul_left_comm 2 (potential V marks univ),mul_comm 2 (2^_),
          ← pow_succ,sz]
        exact (Nat.mul_le_mul_right _ cut).trans money
      change (s.erase i).card + (n+1) ≤ Fintype.card I
      omega
    rw [dite_eq_right p]
    exact ⟨pos,money,Or.inl (not_nonempty_iff_eq_empty.mp p)⟩

theorem finish (V : I → J → ℤ) (marks : Finset I) (h : 0 < volume V univ)
    (b : potential V marks univ * 2^Fintype.card J < 2^Fintype.card I) :
    0 < volume V (rest V marks) ∧ Fintype.card J < (rest V marks).card ∧
      deletable V marks (rest V marks) = ∅ := by
  obtain ⟨pos,money,num⟩ := after V marks h (Fintype.card I)
  let s := rest V marks
  have size : 1 ≤ potential V marks s := by
    have nz : 0 < (volume V s).natAbs := Int.natAbs_pos.mpr pos.ne'
    unfold potential
    exact Nat.one_le_of_lt (by positivity)
  have large : Fintype.card J < s.card := by
    by_contra! sm
    have short := Nat.mul_le_mul_left (potential V marks univ)
      (Nat.pow_le_pow_right (by decide : 0 < 2) sm)
    exact b.not_ge ((Nat.le_mul_of_pos_left _ size).trans (money.trans short))
  exact ⟨pos,large,num.resolve_right (by change ¬s.card + _ ≤ _; omega)⟩

end Knowing.Table
