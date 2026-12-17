import Knowing.SparseSearch

/-! # The probability lower bound for a transcript-based simulator -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

namespace Lower

variable {R C : Type} [Fintype R] [DecidableEq R] [Fintype C] [DecidableEq C]
    {m k : ℕ}

/-- On fully occupied tables a deterministic answer has a transcript
of bit probes. Nothing is assumed about computation between probes. -/
def Reads {A : Type} (out : (R → Option C) → A) (q : ℝ) :=
  ∀ x, ∃ S : Finset (R × Option C), (S.card:ℝ) ≤ q ∧ ∀ y,
    (∀ p ∈ S, x p.1 = p.2 ↔ y p.1 = p.2) → out y = out x

def columns (C : Type) [Fintype C] : ℝ := (Fintype.card C:ℝ) + 1

theorem lower {A : Type} {B : ℝ} (out : (R → Option C) → A)
    (good : (R → Option C) → A → Prop) (hk : 1 ≤ k)
    (hb : 128 ≤ B) (low : B ≤ 16*m) (high : 8*m ≤ B)
    (size : Fintype.card R = 2*m*k) (wide : 256*B ≤ columns C)
    (reads : Reads out (k*B/16))
    (different : ∀ x S, S.card = k → ∀ y, good (old x) y → ¬good (moved x S) y) :
    (B/(32*columns C))^k * Fintype.card (R → Option C) ≤
      ((univ.filter fun x => ¬good x (out x)).card:ℝ) := by
  choose asked price fixed using reads
  let U (x : R → C) := univ \ (asked (old x)).image Prod.fst
  have manyRows (x : R → C) : k*m ≤ (U x).card := by
    have card : (asked (old x)).card ≤ k*m := by
      have b : ((asked (old x)).card:ℝ) ≤ (k:ℝ)*m :=
        (price (old x)).trans (by
          linarith only [mul_le_mul_of_nonneg_left low (Nat.cast_nonneg (α:=ℝ) k)])
      exact_mod_cast b
    have le := (card_image_le (f:=Prod.fst) (s:=asked (old x))).trans card
    unfold U
    rw [card_sdiff_of_subset (subset_univ _),card_univ,size,show 2*m*k=2*(k*m) by ring]
    omega
  have same (x : R → C) (S : Finset R) (sub : S ⊆ U x) :
      out (moved x S) = out (old x) := by
    apply fixed
    intro p h
    have no : p.1 ∉ S := fun hp =>
      (mem_sdiff.mp (sub hp)).2 (mem_image_of_mem Prod.fst h)
    simp [old,moved,no]
  unfold columns at wide ⊢
  have n : 0 < Fintype.card C := by
    exact_mod_cast (show (0:ℝ) < Fintype.card C by linarith)
  have many : 4*m ≤ Fintype.card C + 1 := by
    exact_mod_cast (show (4:ℝ)*m ≤ Fintype.card C + 1 by linarith)
  have eq := count out good U hk (by omega) manyRows same different
  rw [size] at eq
  have p := confidence n many (show 0 < B by linarith) low eq
  rw [Fintype.card_fun,Fintype.card_option,size,Nat.cast_pow,Nat.cast_add,Nat.cast_one,mul_comm]
  exact p

end Lower

end Knowing.SparseQueries
