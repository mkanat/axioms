import Knowing.RepeatedCells

/-! # Few exposed rows are unlikely to contain a small family with too many common cells -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X I A : Type} [Fintype X] [Fintype I] [Fintype A] [Nonempty A]
    {t l a : ℕ}

def crowd (E : Finset X) (a : ℕ) (f : X × I → A) :=
  (E.biUnion (blocks f)).card < E.card * a

def loss (r q t l : ℕ) : ℝ := 2^q * (((t+t:ℕ):ℝ) / r)^l

theorem rare (E : Finset X) (len : E.card ≤ t+t)
    (eq : a+l = Fintype.card I) :
    chance (crowd E a : (X × I → A) → Prop) ≤
      loss (Fintype.card A) (Fintype.card I) t l ^ E.card := by
  let B := (E ×ˢ (univ : Finset I)).powersetCard (E.card*l)
  have sub (f : X × I → A) (bad : crowd E a f) : ∃ T ∈ B, copied E T f := by
    apply has_copies
    rw [← eq,mul_add]
    exact Nat.add_le_add_right (Nat.le_of_lt bad) _
  let r := Fintype.card A
  have small (T : Finset (X × I)) (m : T ∈ B) :
      chance (copied E T : (X × I → A) → Prop) ≤ (((t+t:ℕ):ℝ)/r)^(E.card*l) := by
    apply (copy_cost E T).trans
    rw [(mem_powersetCard.mp m).2]
    exact pow_le_pow_left₀ (by positivity)
      (div_le_div_of_nonneg_right (by exact_mod_cast len) (by positivity)) _
  have many : B.card ≤ 2^(E.card * Fintype.card I) := by
    have sub : B ⊆ (E ×ˢ (univ : Finset I)).powerset :=
      fun _ m => mem_powerset.mpr (mem_powersetCard.mp m).1
    exact (card_le_card sub).trans_eq (by rw [card_powerset,card_product,card_univ])
  apply (chance_mono sub).trans
  apply (chance_bound B _ small).trans
  unfold loss
  rw [mul_pow,← pow_mul,← pow_mul,mul_comm (Fintype.card I),mul_comm l]
  exact mul_le_mul_of_nonneg_right (by exact_mod_cast many) (by positivity)

def risk (m r q t l : ℕ) := (m:ℝ)*loss r q t l

theorem one_size (s : ℕ) (len : s ≤ t+t) (eq : a+l = Fintype.card I) :
    chance (fun f : X × I → A => ∃ E ∈ univ.powersetCard s, crowd E a f) ≤
      risk (Fintype.card X) (Fintype.card A) (Fintype.card I) t l ^ s := by
  let B := (univ : Finset X).powersetCard s
  have small (E) (m : E ∈ B) : chance (crowd E a : (X × I → A) → Prop) ≤
      loss (Fintype.card A) (Fintype.card I) t l ^ s := by
    have same := (mem_powersetCard.mp m).2
    rw [← same]
    exact rare E (same ▸ len) eq
  apply (chance_bound B _ small).trans
  rw [risk,mul_pow]
  apply mul_le_mul_of_nonneg_right _ (by unfold loss; positivity)
  have count : B.card ≤ (Fintype.card X)^s := by
    rw [show B = univ.powersetCard s from rfl,card_powersetCard,card_univ]
    exact Nat.choose_le_pow ..
  exact_mod_cast count

def sum_risk (m r q t l : ℕ) := ∑ s ∈ Icc 1 (t+t), risk m r q t l ^ s

theorem rare_failure (eq : a+l = Fintype.card I) :
    chance (fun f : X × I → A => ¬expands (blocks f) t a) ≤
      sum_risk (Fintype.card X) (Fintype.card A) (Fintype.card I) t l := by
  let P (s : ℕ) (f : X × I → A) := ∃ E ∈ univ.powersetCard s, crowd E a f
  have sub (f : X × I → A) (bad : ¬expands (blocks f) t a) :
      ∃ s ∈ Icc 1 (t+t), P s f := by
    unfold expands at bad
    push Not at bad
    obtain ⟨E,cap,small⟩ := bad
    have pos : 1 ≤ E.card := by
      by_contra! zero
      rw [show E.card = 0 by omega,zero_mul] at small
      omega
    refine ⟨E.card,mem_Icc.mpr ⟨pos,cap⟩,E,mem_powersetCard.mpr ⟨subset_univ _,rfl⟩,?_⟩
    unfold crowd
    convert small using 1
    congr 2
    exact Subsingleton.elim ..
  exact (chance_mono sub).trans ((chance_union _ P).trans
    (sum_le_sum fun s m => one_size s (mem_Icc.mp m).2 eq))

theorem unlikely (eq : a+l = Fintype.card I)
    {e h d L : ℕ} (budget : Fintype.card I + e + h ≤ a + a)
    (pos : 0 < h) (many : 1 ≤ t)
    (cost : (L:ℝ) * (2^Fintype.card I * rate d ^ e + miss d ^ (t*h)) < 1) :
    chance (fun f : X × I → A => ∃ b, refutes (blocks f) b L) ≤
      sum_risk (Fintype.card X) (Fintype.card A) (Fintype.card I) t l := by
  apply le_trans _ (rare_failure eq)
  apply chance_mono
  rintro f ⟨b,proof⟩ exp
  exact no_short exp (fun x => (size_blocks f x).le) budget pos many cost b proof

end Knowing.RowSearch
