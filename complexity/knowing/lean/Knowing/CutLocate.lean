import Knowing.CutVisits
import Knowing.DigitCatalog

/-! # Listing the feasible values in a binary interval with few row inspections -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {A : Type} {P : ℕ → Program A} {T : Finset A} {ps : List ℕ} {k h : ℕ}

def children (S : Finset ℕ) := S.biUnion fun i => {2*i,2*i+1}

theorem children_size (S : Finset ℕ) : (children S).card ≤ 2 * S.card := by
  apply card_biUnion_le.trans
  simp [mul_comm]

theorem children_mem {S : Finset ℕ} {i : ℕ} : i ∈ children S ↔ i/2 ∈ S := by
  simp only [children,mem_biUnion,mem_insert,mem_singleton]
  constructor
  · rintro ⟨j,hj,e⟩
    rwa [show i/2 = j by omega]
  exact fun g => ⟨i/2,g,by omega⟩

def doubleRow (P : ℕ → Program A) (j : ℕ) := P (2*j)

def locate (ps : List ℕ) (k : ℕ) : ℕ → (ℕ → Program A) → Finset ℕ
  | 0, _ => {0}
  | h+1, P =>
    sieve P k (score ps) (children (locate ps k h (doubleRow P))) ∅ ∅

theorem locate_bound (ps : List ℕ) (k h : ℕ) (P : ℕ → Program A) :
    (locate ps k h P).card ≤ cap k (score ps) := by
  cases h with
  | zero => exact (card_singleton _).le.trans (Nat.one_le_pow _ _ (by omega))
  | succ h => exact sieve_bound ..

theorem below (ps : List ℕ) (k h : ℕ) (P : ℕ → Program A) :
    locate ps k h P ⊆ range (2^h) := by
  induction h generalizing P with
  | zero => simp [locate]
  | succ h ih =>
    apply (sieve_subset ..).trans
    intro i hi
    have l := mem_range.mp (ih _ (children_mem.mp hi))
    rw [mem_range,pow_succ]
    omega

theorem child_lt {i : ℕ} (hi : i ∈ children (locate ps k h P)) : i < 2^(h+1) := by
  have l := mem_range.mp (below _ _ _ _ (children_mem.mp hi))
  rw [pow_succ]
  omega

theorem locate_complete (ok : ∀ j < 2^h, (P j).fits ps) (small : T.card ≤ k)
    {x : ℕ} (bound : x < 2^h) (answers : ∀ j < 2^h, ((P j).out T = true ↔ j ≤ x)) :
    x ∈ locate ps k h P := by
  induction h generalizing P x with
  | zero =>
    rw [locate,mem_singleton]
    simpa using bound
  | succ h ih =>
    have twice (j) (lt : j < 2^h) : 2*j < 2^(h+1) := by rw [pow_succ]; omega
    have smaller : x/2 < 2^h := by rw [pow_succ] at bound; omega
    have prev : x/2 ∈ locate ps k h (doubleRow P) :=
      ih (fun j hj => ok _ (twice j hj)) smaller
        (fun j hj => (answers _ (twice j hj)).trans (by omega))
    rw [locate]
    exact (all_cuts (S:=children (locate ps k h (doubleRow P))) (P:=P)
      (fun j hj => ok _ (child_lt hj)) k).2.2 x (children_mem.mpr prev)
        T small (fun j hj => answers j (child_lt hj))

def work (ps : List ℕ) (k : ℕ) : ℕ → (ℕ → Program A) → ℕ
  | 0, _ => 0
  | h+1, P => work ps k h (doubleRow P) +
    visits P (score ps) (children (locate ps k h (doubleRow P))) ∅ ∅

theorem work_bound (ok : ∀ j < 2^h, (P j).fits ps) (k : ℕ) :
    work ps k h P ≤ h * (2 * cap k (score ps) * (2*ps.sum+1)^score ps) := by
  induction h generalizing P with
  | zero => simp [work]
  | succ h ih =>
    let S := children (locate ps k h (doubleRow P))
    rw [work,Nat.succ_mul]
    refine Nat.add_le_add (ih ?_) ((visit_bound (P:=P) (S:=S)
      (fun j hj => ok _ (child_lt hj)) _ _ _).trans ?_)
    · intro j lt
      exact ok _ (by rw [pow_succ]; omega)
    exact Nat.mul_le_mul_right _ ((children_size _).trans
      (Nat.mul_le_mul_left _ (locate_bound ..)))

end Knowing.Comparison
