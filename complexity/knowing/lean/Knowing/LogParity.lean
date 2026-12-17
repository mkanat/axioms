import Knowing.XorTradeoff

/-! # Logarithmic XOR queries and exponentially many marks in the square root of log -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Fast
open Computability ComplexityTheory

def quota (c n : ℕ) := (c+1)*((logWidth n).sqrt+1)

def LogUse (D : Word → Bool) :=
  ∃ c, Uses D (fun n => c*logWidth n) (fun n => 2^quota c n)

theorem quota_time (c : ℕ) : E unary (quota c) :=
  (fixed (c+1)).mul (sqrt_time (((show E unary (fun n => n) from input unary).add
    (fixed 2)).clog)).succ

theorem quota_size (c n : ℕ) :
    0 < quota c n ∧ c*logWidth n ≤ quota c n^2 ∧
    quota c n^2 ≤ (c+1)^2*(4*logWidth n) := by
  let t := logWidth n
  have pos : 0 < t := Nat.clog_pos (by decide) (by omega)
  unfold quota
  rw [mul_pow]
  refine ⟨by positivity, Nat.mul_le_mul (by nlinarith) (Nat.lt_succ_sqrt' _).le,
    Nat.mul_le_mul_left _ ?_⟩
  change (t.sqrt+1)^2 ≤ 4*t
  nlinarith [Nat.sqrt_le' t,Nat.sqrt_le_self t]

theorem quota_budget {h : ℕ} (p : 0 < h) : Budget (10+3*h) h (2^h) := by
  have a : 2^h+1 ≤ 2^h*2 := by have := Nat.two_pow_pos h; omega
  have b : h^2+1 ≤ (2^h)^2*2 := by
    have le := Nat.pow_le_pow_left (Nat.lt_two_pow_self (n:=h)).le 2
    have : 0 < (2^h)^2 := by positivity
    omega
  refine ⟨p,(Nat.mul_le_mul (Nat.mul_le_mul_left 256 a) b).trans_eq ?_⟩
  rw [pow_add,mul_comm 3,pow_mul]
  ring

theorem quota_short (c n : ℕ) :
    (10+3*quota c n)*(quota c n+1) ≤ (104*(c+1)^2)*logWidth n := by
  obtain ⟨pos,_,le⟩ := quota_size c n
  nlinarith [Nat.le_mul_self (quota c n)]

def special (c : ℕ) : Limits where
  b n := 10+3*quota c n
  h := quota c
  k n := 2^quota c n
  bTime := (fixed 10).add ((fixed 3).mul (quota_time c))
  hTime := quota_time c
  kTime := by
    apply (quota_time c).pow_two
    let d := 104*(c+1)^2
    apply ((((sized_input unary).add (constSized 2)).pow 2).pow d).le
    intro n
    have le : quota c n ≤ d*logWidth n := by
      apply le_trans _ (quota_short c n)
      nlinarith [Nat.zero_le (quota c n ^ 2)]
    apply (Nat.pow_le_pow_right (by decide : 0 < 2) le).trans
    rw [mul_comm d,pow_mul,length_unary]
    exact Nat.pow_le_pow_left (log_double n) d
  budget n := quota_budget (quota_size c n).1
  short := ⟨_,quota_short c⟩

theorem log_eliminate {D : Word → Bool} (hyp : LogUse D)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) : P = NP := by
  obtain ⟨c,f,hf,z,hz,a,size,width,ans⟩ := hyp
  exact collapse (L:=special c) ⟨f,hf,z,hz,a,size,fun x =>
    (width x).trans (quota_size c x.length).2.1,ans⟩ hard

theorem sat_log_iff : LogUse FormulaSAT.sat ↔ P = NP := by
  constructor
  · exact fun via => log_eliminate via (Tape.formula.complete.2 _ Book.complete.1)
  intro same
  have h : FormulaSAT.sat ∈ P := same.symm ▸ (np_iff _).mpr Tape.formula.complete.1
  exact ⟨0,fun _ => ∅,fixed ∅,_,(input raw).runBool h,fun _ => ∅,
    fun _ => by simp,fun _ => by simp,fun x => by simp [evaluate,BooleanRing.add_self]⟩

end Knowing.SparseParity
