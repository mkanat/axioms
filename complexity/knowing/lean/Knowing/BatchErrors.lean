import Knowing.Switching
import Mathlib.Tactic.Linarith

/-! # Predicting one position from a short list of entire answer vectors -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

variable {t r : ℕ}

abbrev Answers (t : ℕ) := Fin t → Bool
abbrev Guesses (t : ℕ) := Finset (Answers t)

def possible (L : Guesses t) (y : Answers t) (n : ℕ) :=
  L.filter (fun v => ∀ i : Fin t, i.val < n → v i = y i)

def predict (L : Guesses t) (y : Answers t) (i : Fin t) : Bool :=
  let A := possible L y i.val
  decide (A.card ≤ 2*(A.filter (fun v => v i = true)).card)

def err (L : Guesses t) (y : Answers t) (i : Fin t) : ℕ :=
  if predict L y i = y i then 0 else 1

theorem predict_prefix {L : Guesses t} {y z : Answers t} {i : Fin t}
    (eq : ∀ j : Fin t, j.val < i.val → y j = z j) :
    predict L y i = predict L z i := by
  have same : possible L y i.val = possible L z i.val := by
    ext v
    simp only [possible,mem_filter]
    exact and_congr_right fun _ =>
      ⟨fun h j hj => (h j hj).trans (eq j hj),fun h j hj => (h j hj).trans (eq j hj).symm⟩
  simp only [predict,same]

theorem shrink (L : Guesses t) (y : Answers t) (i : Fin t) :
    2^(err L y i) * (possible L y (i.val+1)).card ≤ (possible L y i.val).card := by
  let A := possible L y i.val
  let yes := A.filter (fun v => v i = true)
  let no := A.filter (fun v => ¬ v i = true)
  have split : yes.card + no.card = A.card := card_filter_add_card_filter_not _
  have sub : possible L y (i.val+1) ⊆ A := by
    intro v hv
    obtain ⟨mem,matchAll⟩ := mem_filter.mp hv
    exact mem_filter.mpr ⟨mem,fun j hj => matchAll j (by omega)⟩
  unfold err
  split
  · simpa using card_le_card sub
  next bad =>
    change decide (A.card ≤ 2*yes.card) ≠ y i at bad
    change 2^1 * _ ≤ A.card
    by_cases b : y i = true
    · have smaller : A.card > 2*yes.card :=
        lt_of_not_ge (fun h => bad ((decide_eq_true h).trans b.symm))
      have bound : possible L y (i.val+1) ⊆ yes := fun v hv =>
        mem_filter.mpr ⟨sub hv,((mem_filter.mp hv).2 i (by omega)).trans b⟩
      have := card_le_card bound
      omega
    have bigger : A.card ≤ 2*yes.card := by
      by_contra q
      simp [b,q] at bad
    have bound : possible L y (i.val+1) ⊆ no := fun v hv =>
      mem_filter.mpr ⟨sub hv,fun h => b (((mem_filter.mp hv).2 i (by omega)).symm.trans h)⟩
    have := card_le_card bound
    omega

def errors (L : Guesses t) (y : Answers t) (n : ℕ) :=
  ∑ i : Fin t, if i.val < n then err L y i else 0

theorem error_budget (L : Guesses t) (y : Answers t) (n : ℕ) (h : n ≤ t) :
    2^(errors L y n) * (possible L y n).card ≤ L.card := by
  induction n with
  | zero => simp [possible,errors]
  | succ n ih =>
    let i : Fin t := ⟨n,h⟩
    have s : errors L y (n+1) = errors L y n + err L y i := by
      have one (j : Fin t) :
          (if j.val < n+1 then err L y j else 0) =
          (if j.val < n then err L y j else 0) + (if j = i then err L y i else 0) := by
        by_cases hit : j = i
        · subst j; simp [i]
        have diff : j.val ≠ n := fun e => hit (Fin.ext e)
        rw [ite_eq_right hit]
        split_ifs <;> omega
      simp only [errors,one,sum_add_distrib]
      simp
    rw [s,pow_add,mul_assoc]
    exact (Nat.mul_le_mul_left _ (shrink L y i)).trans (ih (by omega))

theorem halving {L : Guesses t} {y : Answers t} (ok : y ∈ L) (size : L.card ≤ 2^r) :
    ∑ i, err L y i ≤ r := by
  have mem : y ∈ possible L y t := mem_filter.mpr ⟨ok,fun _ _ => rfl⟩
  have small := (Nat.le_mul_of_pos_right (2^(errors L y t))
    (card_pos.mpr ⟨y,mem⟩)).trans ((error_budget L y t (le_refl t)).trans size)
  simpa [errors,Fin.isLt] using (Nat.pow_le_pow_iff_right (by decide : 1 < 2)).mp small

end Knowing.ProofCode
