import Knowing.ParityDraws

/-! # A limit on tests that have to reject from every low-bias multiset -/

noncomputable section
namespace Knowing.SparseParity
open Finset
open scoped Classical

open Blocks Batch Hash Pairs
open Feedback (BiasedAtMost)
variable {m K : ℕ} {J : Type} [Fintype J] {v : Board m} {a : J → Word}

abbrev Seeds (J : Type) (t : ℕ) := (Fin t → J) × Masks t

def sheets (v : Board m) (a : J → Word) (t : ℕ) (u : Seeds J t) :=
  sample v (a ∘ u.1) u.2

theorem low_bias (pos : 0 < K) (h : Separated v a K) (l : ℕ) :
    BiasedAtMost (2^l) (sheets v a (K*l)) := by
  intro s ne
  let t := K*l
  let P := fun j => parity s (entry v (a j)) = true
  let U := univ.filter fun z : Fin t → J => ∀ j, ¬P (z j)
  have size : U.card = Advice.count (fun x => ¬P x)^t := by
    have yes := Advice.count_pi (fun _ : Fin t => fun x => ¬P x)
    rw [Advice.count_card] at yes
    simpa only [prod_const,card_univ,Fintype.card_fin] using yes
  have small : 2^l*U.card ≤ Fintype.card (Fin t → J) := by
    rw [size,Fintype.card_fun,Fintype.card_fin]
    have both : Advice.count (fun x => ¬P x) + Advice.count P = Fintype.card J := by
      rw [Advice.count_card,Advice.count_card,add_comm,card_filter_add_card_filter_not,card_univ]
    rw [← both]
    exact avoid_bound pos (both.trans_le (h s ne)) l
  have eq : (∑ u, sign (parity s (sheets v a t u))) = (U.card:ℤ)*Fintype.card (Masks t) := by
    rw [Fintype.sum_prod_type]
    simp only [sheets,coin_sum,← sum_filter,sum_const,nsmul_eq_mul]
    rfl
  change ((2^l:ℕ):ℤ)*|∑ u, sign (parity s (sheets v a t u))| ≤ (Fintype.card (Seeds J t):ℤ)
  rw [eq,abs_of_nonneg (by positivity),← mul_assoc,Fintype.card_prod]
  exact_mod_cast Nat.mul_le_mul_right (Fintype.card (Masks t)) small

theorem obstruction {g d : ℕ} (base : 2 ≤ g) (pos : 0 < d) :
    ∃ v : Board (g^d), (∀ i, (v i).card ≤ width d) ∧
    ∀ l : ℕ, ∃ (U : Type) (_ : Fintype U) (_ : Nonempty U) (X : U → Masks (g^d)),
      BiasedAtMost (2^l) X ∧ ∀ j, FitsOn v univ (toll g d*l) (X j) := by
  obtain ⟨w,few,good⟩ := layered_distance base pos
  refine ⟨w,few,fun l => ?_⟩
  let J := Ticket g d
  let t := toll g d*l
  have nonempty : 0 < Fintype.card J := by
    rw [ticket_count]
    unfold width bins
    positivity
  let : Nonempty J := Fintype.card_pos_iff.mp nonempty
  have pay : 0 < toll g d := by unfold toll width; positivity
  exact ⟨Seeds J t,inferInstance,inferInstance,sheets w draw t,low_bias pay good l,
    fun _ => realizable ..⟩

end Knowing.SparseParity
