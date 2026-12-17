import Knowing.AdviceFromLists

/-! # A fixed short panel answers every query correctly -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

variable {X : Type} {t r n : ℕ}

def losses (f : X → Bool) (B : Lists X t) (H : List (Context X t)) (x : X) : ℕ :=
  (H.map (fun a => miss f B a x)).sum

variable [Fintype X] [Nonempty X] {f : X → Bool} {B : Lists X t}

/-- Add one predictor using multiplicity two for every previous mistake. -/
theorem train (len : 0 < t) (slack : 8*r ≤ t)
    (good : ∀ p, f ∘ p ∈ B p) (size : ∀ p, (B p).card ≤ 2^r) (k : ℕ) :
    ∃ H : List (Context X t), H.length = k ∧
      8^k * (∑ x, 2^losses f B H x) ≤ 9^k * Fintype.card X := by
  induction k with
  | zero => exact ⟨[],rfl,by simp [losses]⟩
  | succ k ih =>
    obtain ⟨H,h,lim⟩ := ih
    let w (x) := 2^losses f B H x
    obtain ⟨a,e⟩ := weighted len slack good size w (fun _ => by unfold w; positivity)
    have update (x) : 2^losses f B (a::H) x = w x + w x * miss f B a x := by
      have add : losses f B (a::H) x = miss f B a x + losses f B H x := by simp [losses]
      rw [add,pow_add]
      unfold w miss
      split <;> ring
    have small : 8 * (∑ x, 2^losses f B (a::H) x) ≤ 9 * ∑ x, w x := by
      simp only [update,sum_add_distrib]
      omega
    refine ⟨a::H,by simp [h],?_⟩
    calc
      _ = 8^k * (8 * (∑ x, 2^losses f B (a::H) x)) := by ring
      _ ≤ 8^k * (9 * ∑ x, w x) := Nat.mul_le_mul_left _ small
      _ = 9 * (8^k * ∑ x, w x) := by ring
      _ ≤ 9 * (9^k * Fintype.card X) := Nat.mul_le_mul_left _ lim
      _ = _ := by ring

theorem budget (n : ℕ) :
    9^(4*(n+1)) * 2^n < 8^(4*(n+1)) * 2^(2*(n+1)) := by
  calc
    _ ≤ 9^(4*(n+1)) * 2^(n+1) := Nat.mul_le_mul_left _
      (Nat.pow_le_pow_right (by norm_num) (Nat.le_succ n))
    _ = (9^4 * 2)^(n+1) := by rw [pow_mul,mul_pow]
    _ < (8^4 * 2^2)^(n+1) := Nat.pow_lt_pow_left (by norm_num) (by omega)
    _ = _ := by rw [mul_pow,pow_mul,pow_mul]

/-- With at most 2^n locations, 4(n+1) fixed contexts suffice. At most
the earlier labels in each context are used by the individual votes. -/
theorem advice (domain : Fintype.card X ≤ 2^n) (len : 0 < t) (slack : 8*r ≤ t)
    (good : ∀ p, f ∘ p ∈ B p) (size : ∀ p, (B p).card ≤ 2^r) :
    ∃ H : List (Context X t), H.length = 4*(n+1) ∧
      ∀ x, 2 * losses f B H x < H.length := by
  obtain ⟨H,h,lim⟩ := train len slack good size (4*(n+1))
  refine ⟨H,h,fun x => ?_⟩
  rw [h]
  by_contra! many
  have big : 2^(2*(n+1)) ≤ ∑ y, 2^losses f B H y := calc
    _ ≤ 2^losses f B H x := Nat.pow_le_pow_right (by norm_num) (by omega)
    _ ≤ _ := single_le_sum (f:=fun z => 2^losses f B H z) (fun _ _ => Nat.zero_le _)
      (mem_univ x)
  exact (budget n).not_ge ((Nat.mul_le_mul_left _ big).trans
    (lim.trans (Nat.mul_le_mul_left _ domain)))

end Knowing.ProofCode
