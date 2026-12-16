import Knowing.Boost
import Mathlib.Data.Fintype.Pi

/-!
# Singleton intersections with prefixes of a random tag

The selected set is completely arbitrary. A prefix containing one point
loses one of its children at the next level. Sum over all possible tags
and telescope. We will charge a change of one source per fixed bit.
-/

noncomputable section
namespace Knowing.Isolation
open Finset Inversions
open scoped Classical

abbrev Tag (d : ℕ) := Fin d → Bool
variable {d : ℕ}

def Agrees (u : Tag d) (k : ℕ) (t : Tag d) :=
  ∀ i : Fin d, i.val < k → t i = u i

def occupied (T : Tag d → Prop) (k : ℕ) (u : Tag d) :=
  ∃ t, Agrees u k t ∧ T t

def singletonAt (T : Tag d → Prop) (k : ℕ) (u : Tag d) :=
  ∃! t, Agrees u k t ∧ T t

def alive (T : Tag d → Prop) (k : ℕ) := ∑ u, bit (occupied T k u)
def single (T : Tag d → Prop) (k : ℕ) := ∑ u, bit (singletonAt T k u)

private def flipTag (i : Fin d) : Tag d ≃ Tag d where
  toFun u j := if j = i then !(u j) else u j
  invFun u j := if j = i then !(u j) else u j
  left_inv u := by funext j; by_cases h : j = i <;> simp [h]
  right_inv u := by funext j; by_cases h : j = i <;> simp [h]

private theorem children (T : Tag d → Prop) (i : Fin d) (u : Tag d) :
    bit (occupied T (i.val+1) u) + bit (occupied T (i.val+1) (flipTag i u)) +
      bit (singletonAt T i.val u) ≤ 2 * bit (occupied T i.val u) := by
  have down (v : Tag d) (e : Agrees u i.val v) (t : Tag d)
      (h : Agrees v (i.val+1) t) : Agrees u i.val t :=
    fun j hj => (h j (by omega)).trans (e j hj)
  have left : Agrees u i.val u := fun _ _ => rfl
  have right : Agrees u i.val (flipTag i u) := by
    intro j h
    have ne : j ≠ i := fun e => by subst j; omega
    simp [flipTag,ne]
  by_cases yes : occupied T i.val u
  · have clash (a : occupied T (i.val+1) u) (b : occupied T (i.val+1) (flipTag i u))
        (c : singletonAt T i.val u) : False := by
      obtain ⟨x,px,tx⟩ := a
      obtain ⟨y,py,ty⟩ := b
      have eq := c.unique (show Agrees u i.val x ∧ T x from ⟨down u left x px,tx⟩)
        (show Agrees u i.val y ∧ T y from ⟨down _ right y py,ty⟩)
      have e := (px i (by omega)).symm.trans ((congrFun eq i).trans (py i (by omega)))
      cases k : u i <;> simp [flipTag,k] at e
    unfold bit
    split_ifs <;> first | omega | solve_by_elim
  have empty (v : Tag d) (e : Agrees u i.val v) : ¬occupied T (i.val+1) v := by
    rintro ⟨t,h,ht⟩
    exact yes ⟨t,down v e t h,ht⟩
  have no : ¬singletonAt T i.val u := fun z => yes z.exists
  simp [bit,no,empty u left,empty _ right]

private theorem loss (T : Tag d → Prop) {k : ℕ} (hk : k < d) :
    2 * alive T (k+1) + single T k ≤ 2 * alive T k := by
  have total := sum_le_sum (s:=univ) fun u _ => children T ⟨k,hk⟩ u
  have eq := Equiv.sum_comp (flipTag ⟨k,hk⟩) (fun u => bit (occupied T (k+1) u))
  simp only [sum_add_distrib,← mul_sum] at total
  rw [eq,← two_mul] at total
  exact total

theorem prefix_bound (T : Tag d → Prop) :
    ∑ k ∈ range d, single T (k+1) ≤ 2 * Fintype.card (Tag d) := by
  have step (k : ℕ) (small : k ≤ d) :
      (∑ i ∈ range k, single T (i+1)) + 2 * alive T k ≤
        2 * Fintype.card (Tag d) + single T k := by
    induction k with
    | zero =>
      have h := sum_le_sum (s:=univ) fun u _ => bit_le (occupied T 0 u)
      simp only [sum_const,card_univ,nsmul_eq_mul,Nat.cast_id,mul_one] at h
      change alive T 0 ≤ _ at h
      rw [sum_range_zero]
      omega
    | succ k ih =>
      specialize ih (by omega)
      rw [sum_range_succ]
      have h := loss T (show k < d by omega)
      omega
  have final := step d le_rfl
  have le : single T d ≤ alive T d := by
    refine sum_le_sum fun u _ => ?_
    by_cases h : singletonAt T d u
    · have e : occupied T d u := h.exists
      simp [bit,h,e]
    simp [bit,h]
  omega

end Knowing.Isolation
