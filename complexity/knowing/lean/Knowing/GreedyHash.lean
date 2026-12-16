import Knowing.Pick
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Finset.Sort
import Mathlib.Algebra.Ring.BooleanRing

/-!
# Choosing a linear map with few collisions

A request is a pair of distinct sets of positions. Its two labels
should differ. Requests may repeat. Decide one column at a time,
charging each request at the last position where the two sets differ.
-/

noncomputable section
namespace Knowing.Hash
open Finset
open scoped Classical

variable {I J G : Type} [AddCommGroup G]

def value (c : I → G) (a : Finset I) := ∑ i ∈ a, c i

def same (x y : J → Finset I) (i : I) (j : J) := i ∈ x j ↔ i ∈ y j

def collisions (c : I → G) (x y : J → Finset I) (E : Finset J) :=
  (E.filter (fun j => value c (x j) = value c (y j))).card

/-- Exactly one value for the new column makes a distinguished pair collide. -/
def bad (c : I → G) (x y : J → Finset I) (i : I) (j : J) :=
  let a := value c ((x j).erase i)
  let b := value c ((y j).erase i)
  if i ∈ x j then b-a else a-b

private theorem updated (c : I → G) (i : I) (g : G) (a : Finset I) :
    value (Function.update c i g) a =
      (if i ∈ a then g else 0) + value c (a.erase i) := by
  have eq : value (Function.update c i g) (a.erase i) = value c (a.erase i) := by
    apply sum_congr rfl
    exact fun j hj => Function.update_of_ne (mem_erase.mp hj).1 _ _
  by_cases h : i ∈ a
  · rw [ite_eq_left h,← eq]
    unfold value
    simpa using (add_sum_erase _ (Function.update c i g) h).symm
  simpa [h] using eq

variable (x y : J → Finset I)

theorem old (c : I → G) (i : I) (g : G) {j : J} (e : same x y i j) :
    (value (Function.update c i g) (x j) = value (Function.update c i g) (y j)) ↔
      value c (x j) = value c (y j) := by
  have v (a : Finset I) : value c a =
      (if i ∈ a then c i else 0) + value c (a.erase i) := by
    simpa using updated c i (c i) a
  unfold same at e
  rw [updated,updated,v (x j),v (y j)]
  by_cases h : i ∈ y j <;> simp [e,h]

theorem new (c : I → G) (i : I) (g : G) {j : J} (e : ¬same x y i j) :
    (value (Function.update c i g) (x j) = value (Function.update c i g) (y j)) ↔
      bad c x y i j = g := by
  rw [updated,updated]
  unfold same at e
  by_cases a : i ∈ x j <;> by_cases b : i ∈ y j <;> simp [a,b] at e
  · simp only [bad,a,b,ite_true,ite_false,zero_add,sub_eq_iff_eq_add]
    exact eq_comm
  simp only [bad,a,b,ite_true,ite_false,zero_add,sub_eq_iff_eq_add]

theorem divide (c : I → G) (E : Finset J) (i : I) (g : G) :
    collisions (Function.update c i g) x y E =
      collisions c x y (E.filter (same x y i)) +
      ((E.filter (fun j => ¬same x y i j)).filter (fun j => bad c x y i j = g)).card := by
  let T := E.filter (fun j =>
    value (Function.update c i g) (x j) = value (Function.update c i g) (y j))
  change T.card = _
  rw [← card_filter_add_card_filter_not (same x y i)]
  unfold collisions
  congr 2
  · ext j
    by_cases a : same x y i j
    · simp [T,a,old x y c i g a]
    simp [T,a]
  ext j
  by_cases a : same x y i j
  · simp [T,a]
  simp [T,a,new x y c i g a]

variable [Fintype G] [Fast.Code G]

def choose (E : Finset J) (f : J → G) : G :=
  Fast.argmin univ univ_nonempty (fun g => (E.filter (fun j => f j = g)).card)

theorem least (E : Finset J) (f : J → G) :
    Fintype.card G * (E.filter (fun j => f j = choose E f)).card ≤ E.card := by
  have h := Fast.least univ univ_nonempty (fun g => (E.filter (fun j => f j = g)).card)
  have le := sum_le_sum (s:=univ) h
  have eq : ∑ i, (E.filter (fun j => f j = i)).card = E.card := by
    simpa using (sum_card_fiberwise_eq_card_filter E (univ : Finset G) f)
  rw [eq,sum_const,card_univ,Nat.nsmul_eq_mul] at le
  exact le

/-- Positions are processed from the end of the list to the beginning. -/
def greedy : List I → Finset J → I → G
  | [], _ => fun _ => 0
  | i::l, E =>
    let c : I → G := greedy l (E.filter (same x y i))
    let g := choose (E.filter (fun j => ¬same x y i j)) (bad c x y i)
    Function.update c i g

theorem bound (l : List I) (E : Finset J)
    (sep : ∀ j ∈ E, ∃ i ∈ l, ¬same x y i j) :
    Fintype.card G * collisions (greedy (G:=G) x y l E) x y E ≤ E.card := by
  induction l generalizing E with
  | nil =>
    have e : E = ∅ := eq_empty_iff_forall_notMem.mpr (fun j hj => by
      obtain ⟨_,h,_⟩ := sep _ hj
      contradiction)
    simp [collisions,e]
  | cons i l ih =>
    let A := E.filter (same x y i)
    let B := E.filter (fun j => ¬same x y i j)
    have prev := ih A (by
      intro j hj
      obtain ⟨a,b⟩ := mem_filter.mp hj
      obtain ⟨k,hk,d⟩ := sep j a
      exact ⟨k,(List.mem_cons.mp hk).resolve_left (fun eq => d (eq.symm ▸ b)),d⟩)
    let c : I → G := greedy x y l A
    rw [greedy,divide,mul_add]
    exact (Nat.add_le_add prev (least B (bad c x y i))).trans_eq
      (card_filter_add_card_filter_not _)

end Knowing.Hash
