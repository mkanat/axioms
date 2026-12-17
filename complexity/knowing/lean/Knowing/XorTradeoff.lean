import Knowing.SparseParity
import Mathlib.Data.Nat.Sqrt

/-! # The square root bound in terms of the two original budgets -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Fast Batch
open Computability ComplexityTheory

def price (q k : ℕ) := (q.sqrt + 1) * logWidth (q+k)

def Within (q k : ℕ → ℕ) :=
  ∃ C, ∀ n, price (q n) (k n) ≤ C * logWidth n

def Uses (D : Word → Bool) (q k : ℕ → ℕ) : Prop :=
  ∃ f : Printer, E raw f ∧ ∃ z : Word → Bool, E raw z ∧
    ∃ a : ℕ → Finset Word, (∀ n, (a n).card ≤ k n) ∧
    (∀ x, (f x).card ≤ q x.length) ∧ ∀ x, D x + z x = evaluate (f x) (a x.length)

theorem sqrt_time {I : Type} {e : I → Word} {q : I → ℕ} (time : E e q) :
    E e (fun i => (q i).sqrt) := by
  let U := fun i => range (q i+1)
  let x := item e U
  have t := time.over U
  exact time.succ.range.unique (p:=fun i j => j^2 ≤ q i ∧ q i < (j+1)^2)
    ((x.sq.le t).and (t.lt x.succ.sq)) (fun i =>
      mem_range.mpr (Nat.lt_succ_of_le (Nat.sqrt_le_self _))) (fun _ _ _ => Nat.eq_sqrt'.symm)

theorem enough (q k : ℕ) : Budget (12 * logWidth (q+k)) (q.sqrt+1) k := by
  let d := q + k + 2
  have large : 2 ≤ d := by unfold d; omega
  have sq : (q.sqrt+1)^2+1 ≤ 2*d := by
    unfold d
    nlinarith [Nat.sqrt_le' q,Nat.le_mul_self q.sqrt]
  refine ⟨Nat.succ_pos _,?_⟩
  calc
    _ ≤ 256*d*(2*d) := Nat.mul_le_mul (Nat.mul_le_mul_left _ (by unfold d; omega)) sq
    _ = 512*d^2 := by ring
    _ ≤ d^10*d^2 := Nat.mul_le_mul_right _
      (le_trans (by decide : 512 ≤ 2^10) (Nat.pow_le_pow_left large _))
    _ = d^12 := by rw [← pow_add]
    _ ≤ _ := by
      rw [mul_comm 12,pow_mul]
      exact Nat.pow_le_pow_left (Nat.le_pow_clog (by decide) _) _

variable {q k : ℕ → ℕ} {D : Word → Bool}

def limits (hq : E unary q) (hk : E unary k) (s : Within q k) : Limits where
  b n := 12 * logWidth (q n+k n)
  h n := (q n).sqrt+1
  k := k
  bTime := (fixed 12).mul (((hq.add hk).add (fixed 2)).clog)
  hTime := (sqrt_time hq).succ
  kTime := hk
  budget _ := enough _ _
  short := by
    obtain ⟨C,bound⟩ := s
    refine ⟨24*C,fun n => ?_⟩
    have le := Nat.mul_le_mul_left 24 (bound n)
    unfold price at le
    nlinarith [Nat.zero_le ((q n).sqrt*logWidth (q n+k n))]

theorem eliminate (via : Uses D q k) (hq : E unary q) (hk : E unary k) (s : Within q k)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP := by
  obtain ⟨f,hf,z,hz,a,size,width,ans⟩ := via
  exact collapse (L:=limits hq hk s) ⟨f,hf,z,hz,a,size,fun x =>
    (width x).trans (Nat.lt_succ_sqrt' _).le,ans⟩ hard

theorem sat_price_iff (hq : E unary q) (hk : E unary k) (s : Within q k) :
    Uses FormulaSAT.sat q k ↔ P = NP := by
  constructor
  · exact fun via => eliminate via hq hk s (Tape.formula.complete.2 _ Book.complete.1)
  intro same
  have h : FormulaSAT.sat ∈ P := same.symm ▸ (np_iff _).mpr Tape.formula.complete.1
  exact ⟨fun _ => ∅,fixed ∅,_,(input raw).runBool h,fun _ => ∅,
    fun _ => by simp,fun _ => by simp,fun x => by simp [evaluate,BooleanRing.add_self]⟩

end Knowing.SparseParity
