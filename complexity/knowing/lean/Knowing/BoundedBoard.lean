import Knowing.GameThreshold

/-! # Constant-degree boards from one-step vertex expansion -/

noncomputable section
namespace Knowing.WidthGame
open Finset Knowing.PrefixProof
open scoped Classical

variable {X S V : Type} [DecidableEq X] {n : ℕ} {g : X → Finset X}

/-- The given neighborhood contains the starting point. Thus these are
all endpoints within a radius, with no multiplicities. -/
def reach (g : X → Finset X) : ℕ → X → Finset X
  | 0, x => {x}
  | n+1, x => (reach g n x).biUnion g

theorem reach_degree (deg : ∀ x, (g x).card ≤ 9) (n : ℕ) (x : X) :
    (reach g n x).card ≤ 9^n := by
  induction n with
  | zero => simp [reach]
  | succ n ih =>
    rw [reach,pow_succ]
    exact (card_biUnion_le_card_mul _ g 9 (fun y _ => deg y)).trans
      (Nat.mul_le_mul_right _ ih)

theorem step_union (g : X → Finset X) (n : ℕ) (U : Finset X) :
    U.biUnion (reach g (n+1)) = (U.biUnion (reach g n)).biUnion g := by
  ext x
  simp only [reach,mem_biUnion]
  constructor
  · rintro ⟨i,hi,j,hj,hx⟩
    exact ⟨j,⟨i,hi,hj⟩,hx⟩
  · rintro ⟨j,⟨i,hi,hj⟩,hx⟩
    exact ⟨i,hi,j,hj,hx⟩

variable [Fintype X]

def Grows (g : X → Finset X) :=
  ∀ U : Finset X, 2*U.card ≤ Fintype.card X → 21*U.card ≤ 20*(U.biUnion g).card

theorem before_half (stay : ∀ x, x ∈ g x) (expand : Grows g)
    (n : ℕ) (U : Finset X) (few : 2*(U.biUnion (reach g n)).card ≤ Fintype.card X) :
    21^n*U.card ≤ 20^n*(U.biUnion (reach g n)).card := by
  induction n with
  | zero => simp [reach]
  | succ n ih =>
    rw [step_union] at few ⊢
    let T := U.biUnion (reach g n)
    have sub : T ⊆ T.biUnion g := fun x hx => mem_biUnion.mpr ⟨x,hx,stay x⟩
    have small := (Nat.mul_le_mul_left _ (card_le_card sub)).trans few
    calc
      _ = 21*(21^n * U.card) := by ring
      _ ≤ 21*(20^n * T.card) := Nat.mul_le_mul_left _ (ih small)
      _ = 20^n * (21 * T.card) := by ring
      _ ≤ 20^n * (20 * (T.biUnion g).card) := Nat.mul_le_mul_left _ (expand T small)
      _ = 20^(n+1) * (T.biUnion g).card := by ring

def neighbors (g : X → Finset X) (root x : X) := (reach g 34 x).erase root

theorem amplified (root : X) (stay : ∀ x, x ∈ g x) (expand : Grows g)
    (U : Finset X) (size : 10 * U.card ≤ Fintype.card X) :
    4*U.card ≤ (U.biUnion (neighbors g root)).card := by
  have growth : 5*U.card ≤ (U.biUnion (reach g 34)).card := by
    by_cases few : 2*(U.biUnion (reach g 34)).card ≤ Fintype.card X
    · apply Nat.le_of_mul_le_mul_left _ (show 0 < 20^34 by norm_num)
      rw [← mul_assoc]
      exact (Nat.mul_le_mul_right U.card (show 20^34 * 5 ≤ 21^34 by norm_num)).trans
        (before_half stay expand 34 U few)
    omega
  have sub : U.biUnion (reach g 34) ⊆ insert root (U.biUnion (neighbors g root)) := by
    intro y hy
    by_cases e : y = root
    · exact mem_insert.mpr (.inl e)
    obtain ⟨x,hx,hit⟩ := mem_biUnion.mp hy
    exact mem_insert.mpr (.inr (mem_biUnion.mpr ⟨x,hx,mem_erase.mpr ⟨e,hit⟩⟩))
  have bound := (card_le_card sub).trans (card_insert_le _ _)
  omega

theorem bounded_cost {G : Game S} {start : S} {root : X} {w k : ℕ}
    {H pool : Finset (PrefixProof.Clause V)} {σ : V → Bool ⊕ Signal S X k}
    (deg : ∀ x, (g x).card ≤ 9) (stay : ∀ x, x ∈ g x) (expand : Grows g)
    (budget : 10*(2*(9^34*w)+w) ≤ Fintype.card X) (wide : 1 ≤ w)
    (project : ∀ c ∈ H, Fits σ G (neighbors g root) root start c)
    (lose : ¬ Forced G start) (proof : ByTwo H pool ∅) :
    (∃ c ∈ pool, w ≤ c.card) ∧ 1 ≤ pool.card * (3/4:ℝ)^w :=
  local_cost (D:=9^34) (by norm_num) (fun x => card_erase_le.trans (reach_degree deg _ x))
    (fun _ => notMem_erase _ _) (fun U small => amplified root stay expand U
      ((Nat.mul_le_mul_left _ small).trans budget)) wide project lose proof

end Knowing.WidthGame
