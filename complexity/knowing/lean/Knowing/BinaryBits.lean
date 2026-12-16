import Knowing.BinaryInt

/-! # Reading, complementing and extending binary tapes -/

noncomputable section
namespace Knowing.Fast
open Blocks Binary

variable {I : Type} {e : I → Word} {a b : I → ℤ} {t u : I → Bool} {n : I → ℕ}

theorem E.byBit {T : I → Type} [∀ i, Code (T i)] (h : E e t) (f : ∀ i, Bool → T i)
    (x : E e (fun i => f i false)) (y : E e (fun i => f i true)) :
    E e (fun i => f i (t i)) := by
  apply (h.test.choose y x).congr
  intro i
  cases t i <;> rfl

theorem E.different (h : E e t) (k : E e u) : E e (fun i => t i != u i) :=
  h.byBit (fun i b => b != u i)
    (k.congr (fun i => by cases u i <;> rfl)) (k.neg.congr (fun i => by cases u i <;> rfl))

theorem E.reg (h : E e a) : E e (fun i => register (a i)) := h

theorem E.side (h : E e a) : E e (fun i => Binary.side (a i)) := h.reg.fst

theorem E.width (h : E e a) : E e (fun i => Binary.width (a i)) :=
  h.reg.snd.length.congr fun _ => Nat.size_eq_bits_len _

theorem E.digit (h : E e a) (hn : E e n) :
    E e (fun i => Binary.digit (a i) (n i)) := by
  have v : E e (fun i => (mag (a i)).testBit (n i)) :=
    (h.reg.snd.bit hn).congr fun i => (Nat.testBit_eq_inth ..).symm
  exact v.different h.side

theorem E.lowBit (h : E e (fun i => (n i).bits)) (k : E e t) :
    E e (fun i => (2*n i + if t i then 1 else 0).bits) := by
  apply k.byBit (fun i b => (2*n i + if b then 1 else 0).bits)
  · apply ((h.eq (fixed ([] : Word))).choose (fixed ([] : Word))
      ((fixed [false]).concat h)).congr
    intro i
    by_cases u : n i = 0
    · simp [u]
    have neq : (n i).bits ≠ [] := fun e => u (Binary.inj (e.trans Nat.zero_bits.symm))
    simp [neq,Nat.bit0_bits _ u]
  exact ((fixed [true]).concat h).congr fun i => (Nat.bit1_bits (n i)).symm

theorem E.attach (h : E e a) (k : E e t) :
    E e (fun i => Binary.attach (a i) (t i)) := by
  change E e (fun i => register (Binary.attach (a i) (t i)))
  exact (h.side.pair (E.lowBit (n:=fun i => mag (a i)) h.reg.snd
    (k.different h.side))).congr fun i => (record_attach _ _).symm

theorem E.complement (h : E e a) : E e (fun i => -a i - 1) := by
  change E e (fun i => register (-a i - 1))
  apply (h.side.neg.pair h.reg.snd).congr
  intro i
  cases a i with
  | ofNat n =>
    have u : -Int.ofNat n - 1 = Int.negSucc n := by simp only [Int.ofNat_eq_natCast]; omega
    rw [u]; rfl
  | negSucc n =>
    have u : -Int.negSucc n - 1 = Int.ofNat n := by simp only [Int.ofNat_eq_natCast]; omega
    rw [u]; rfl

theorem E.negative (h : E e a) : Test e (fun i => a i < 0) :=
  h.side.test.iff fun i => by cases a i <;> simp [Binary.side]

theorem E.highTop (h : E e a) (le : ∀ i, Binary.width (a i) ≤ n i) :
    E e (fun i => high (a i) (n i)) :=
  (h.side.test.choose (fixed (-1:ℤ)) (fixed (0:ℤ))).congr fun i => (high_top (le i)).symm

end Knowing.Fast
