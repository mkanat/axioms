import Knowing.CutSurvival

/-! # Counting row occurrences, with one recursive call per address and reply -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {A I : Type} {S : Finset I} {ps : List ℕ} {P : I → Program A}

def visits (P : I → Program A) : ℕ → Finset I → Finset A → Finset A → ℕ
  | 0, S, _, _ => S.card
  | n+1, S, K, Y =>
    S.card + ∑ a ∈ S.biUnion (uses P K Y),
      (visits P n (group P S K Y a) (insert a K) Y +
       visits P n (group P S K Y a) (insert a K) (insert a Y))

theorem sum_groups (ok : ∀ j ∈ S, (P j).fits ps) (K Y X : Finset A) :
    ∑ a ∈ X, (group P S K Y a).card ≤ S.card * ps.sum := by
  simp only [group,card_filter]
  rw [sum_comm]
  apply (sum_le_sum (g:=fun _ => ps.sum) ?_).trans (by simp)
  intro i hi
  rw [← card_filter]
  exact (card_le_card (show X.filter (fun a => a ∈ uses P K Y i) ⊆ (P i).path Y from
    fun a ha => (mem_sdiff.mp (mem_filter.mp ha).2).1)).trans ((ok i hi).length Y)

theorem visit_bound (ok : ∀ j ∈ S, (P j).fits ps) (n : ℕ) (K Y : Finset A) :
    visits P n S K Y ≤ S.card * (2*ps.sum+1)^n := by
  induction n generalizing S K Y with
  | zero => simp [visits]
  | succ n ih =>
    let X := S.biUnion (uses P K Y)
    let w := (2*ps.sum+1)^n
    have single (a) (B C) :
        visits P n (group P S K Y a) B C ≤ (group P S K Y a).card*w :=
      ih (fun j hj => ok j (mem_filter.mp hj).1) _ _
    rw [visits]
    apply (Nat.add_le_add_left (sum_le_sum (s:=X)
      (fun a _ => Nat.add_le_add (single a _ _) (single a _ _))) _).trans
    rw [sum_add_distrib,← sum_mul,pow_succ]
    have tot := Nat.mul_le_mul_right w (sum_groups ok K Y X)
    have one : 1 ≤ w := Nat.one_le_pow _ _ (by omega)
    change _ ≤ S.card * (w * (2*ps.sum+1))
    nlinarith

end Knowing.Comparison
