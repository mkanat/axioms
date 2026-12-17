import Knowing.ForbiddenColumn

/-! # The exact number of independent parity equations with one address per block -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {I A : Type} [Fintype I] [Fintype A]

abbrev Coordinate (I A : Type) := Option (I × A)
abbrev Entry (I A : Type) := I → Option A
abbrev Board (I A : Type) := I → Option A → Bool

def lookup (s : Board I A) (x : Entry I A) := ∑ i, s i (x i)

/-- Use the value on the base tuple and one difference per non-base location. -/
def pack (s : Board I A) : Coordinate I A → Bool
  | none => ∑ i, s i none
  | some (i,a) => s i (some a) - s i none

def coefficients (x : Entry I A) : Coordinate I A → Bool
  | none => 1
  | some (i,a) => if x i = some a then 1 else 0

theorem block (s : Board I A) (x : Entry I A) (i : I) :
    (∑ a, coefficients x (some (i,a)) * pack s (some (i,a))) =
    s i (x i) - s i none := by
  cases e : x i <;> simp [coefficients,pack,e]

theorem evaluation (s : Board I A) (x : Entry I A) :
    (∑ j, coefficients x j * pack s j) = lookup s x := by
  rw [Fintype.sum_option,Fintype.sum_prod_type]
  simp_rw [block]
  simp [pack,coefficients,sum_sub_distrib,lookup]

def spoke : Coordinate I A → Entry I A
  | none => fun _ => none
  | some (i,a) => fun j => if j=i then some a else none

def fill (i₀ : I) (b : Coordinate I A → Bool) : Board I A :=
  fun i x => (if i=i₀ then b none else 0) + match x with
    | none => 0
    | some a => b (some (i,a)) - b none

omit [Fintype A] in
theorem packed (i₀ : I) (b : Coordinate I A → Bool) (x) :
    pack (fill i₀ b) x = match x with
      | none => b none
      | some u => b (some u) - b none := by
  cases x with
  | none => simp [pack,fill]
  | some i => simp [pack,fill]

theorem independent (i₀ : I) (b : Coordinate I A → Bool) :
    ∀ u, lookup (fill i₀ b) (spoke u) = b u := by
  intro u
  rw [← evaluation,Fintype.sum_option,Fintype.sum_prod_type]
  simp_rw [packed]
  cases u with
  | none => simp [coefficients,spoke]
  | some u =>
    obtain ⟨i,a⟩ := u
    have summand (j : I) : (∑ a', coefficients (spoke (some (i,a))) (some (j,a')) *
        (b (some (j,a')) - b none)) =
        if j=i then b (some (i,a)) - b none else 0 := by
      by_cases eq : j=i <;> simp [coefficients,spoke,eq]
    simp_rw [summand]
    simp [coefficients]

theorem dimensions (I A : Type) [Fintype I] [Fintype A] :
    Fintype.card (Coordinate I A) = Fintype.card I * Fintype.card A + 1 := by
  simp [Coordinate,Fintype.card_prod]


theorem unit_exclusion {J : Type} [Fintype J] (addr : J → Entry I A)
    (g : (J → Bool) → Bool) (more : Fintype.card I * Fintype.card A + 1 < Fintype.card J) :
    ∃ y, ¬∃ s : Board I A, ∀ i, lookup s (addr i) = rhs g y (basis i) := by
  let M := fun i => coefficients (addr i)
  have room := (dimensions I A).trans_lt more
  obtain ⟨y,h,cancel,odd⟩ := witness M g room
  refine ⟨y,?_⟩
  rintro ⟨s,ok⟩
  exact invalid M (fun i => rhs g y (basis i)) h cancel odd
    ⟨pack s,fun i => (evaluation _ _).trans (ok i)⟩

theorem any_prefix {J : Type} (i₀ : I) (e : J ↪ Coordinate I A) (b : J → Bool) :
    ∃ s : Board I A, ∀ j, lookup s (spoke (e j)) = b j := by
  let B := fun v => if h : ∃ j, e j = v then b (Classical.choose h) else false
  refine ⟨fill i₀ B,fun j => ?_⟩
  rw [independent]
  have hit : ∃ k, e k = e j := ⟨j,rfl⟩
  unfold B
  rw [dite_eq_left hit,e.injective (Classical.choose_spec hit)]

end Knowing.RowSearch
