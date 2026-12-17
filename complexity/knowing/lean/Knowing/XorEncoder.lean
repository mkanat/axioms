import Knowing.BooleanEncoder
import Knowing.BalancedRows

/-! # From sparse balanced sheets to Boolean circuits -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash Batch SparseParity Feedback
open scoped symmDiff

variable {n q K : ℕ} {J : Type} {v : Board n} {w : J → Finset Word}

def middleXor (v : Board n) (S : Bits n) (a : Word) := parity S (entry v a)
def sheet (v : Board n) (w : J → Finset Word) (j : J) (i : Fin n) :=
  evaluate (v i) (w j)
def encode (v : Board n) (w : J → Finset Word) (S : Bits n) (j : J) :=
  parity S (sheet v w j)

theorem xor_final (S : Bits n) (j : J) :
    encode v w S j = ∑ a ∈ w j, middleXor v S a := sum_comm

theorem xor_computes (v : Board n) (w : J → Finset Word) :
    Computes v w (middleXor v) (encode v w) := by
  constructor
  · intro S T a h
    have eq (R : Bits n) : middleXor v R a =
        ∑ i ∈ R.filter (fun i => a ∈ v i), entry v a i := by
      symm
      exact sum_subset (filter_subset ..) fun i hi no =>
        decide_eq_false fun e => no (mem_filter.mpr ⟨hi,e⟩)
    rw [eq,eq,show S.filter (fun i => a ∈ v i) = T.filter (fun i => a ∈ v i) by
      ext i; by_cases ha : a ∈ v i
      · simp [ha,h i ha]
      simp [ha]]
  · intro S T j h
    rw [xor_final,xor_final]
    exact sum_congr rfl h

theorem xor_distance [Fintype J] (bias : BiasedAtMost 2 (sheet v w)) :
    Distance (encode v w) 1 := by
  intro S T ne
  have pos : (S ∆ T).Nonempty := ne_empty_iff_nonempty.mp (mt symmDiff_eq_empty.mp ne)
  have d := many_odd bias pos 0
  have eq (j : J) :
      parity (S ∆ T) (sheet v w j + 0) = true ↔ encode v w S j ≠ encode v w T j := by
    rw [add_zero,show parity (S ∆ T) (sheet v w j) =
      encode v w S j + encode v w T j by
        have eq : (fun a b : Fin n => Classical.propDecidable (a = b)) =
            instDecidableEqFin n := Subsingleton.elim _ _
        have hit := Hash.plus (fun b : Bool => by cases b <;> rfl) (sheet v w j) S T
        rw [eq] at hit
        exact hit]
    cases encode v w S j <;> cases encode v w T j <;> decide
  simp_rw [eq] at d
  rw [mul_one]
  exact_mod_cast d

def Balanced (n q K : ℕ) :=
  ∃ (v : Board n) (w : Fin (32*(n+1)) → Finset Word),
    (∀ i, (v i).card ≤ q) ∧ (∀ j, (w j).card ≤ K) ∧ BiasedAtMost 2 (sheet v w)

theorem from_sheets {X : J → Masks n} (few : ∀ j, FitsOn v univ K (X j)) :
    ∃ w : J → Finset Word, (∀ j, (w j).card ≤ K) ∧ X = sheet v w := by
  unfold FitsOn at few
  choose w h using few
  exact ⟨w,fun j => (h j).1,funext fun j => funext fun i => (h j).2 i (mem_univ _)⟩

theorem from_columns [Fintype J] [Nonempty J] {a : J → Word}
    (few : ∀ i, (v i).card ≤ q) (pos : 0 < K) (sep : Separated v a K) :
    Balanced n q (K*2) := by
  obtain ⟨f,bias⟩ := small_sample (low_bias pos sep 2)
  obtain ⟨w,small,eq⟩ := from_sheets (v:=v) (K:=K*2)
    (X:=fun j => sheets v a (K*2) (f j)) (fun _ => realizable ..)
  exact ⟨v,w,few,small,eq ▸ bias⟩

theorem Balanced.circuit (h : Balanced n q K) :
    ∃ (v : Board n) (w : Fin (32*(n+1)) → Finset Word),
      (∀ i, (v i).card ≤ q) ∧ (∀ j, (w j).card ≤ K) ∧
      Computes v w (middleXor v) (encode v w) ∧ Distance (encode v w) 1 := by
  obtain ⟨v,w,small,few,bias⟩ := h
  exact ⟨v,w,small,few,xor_computes v w,xor_distance bias⟩

theorem Balanced.mono {q' K' : ℕ} (h : Balanced n q K) (a : q ≤ q') (b : K ≤ K') :
    Balanced n q' K' := by
  obtain ⟨v,w,small,few,bias⟩ := h
  exact ⟨v,w,fun i => (small i).trans a,fun j => (few j).trans b,bias⟩

end Knowing.Encoder
