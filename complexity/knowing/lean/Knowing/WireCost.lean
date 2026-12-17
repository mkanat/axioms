import Knowing.PackingBudget

/-! # Enumerating and tagging the variable names -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability

variable {V : Type} {e : V → Word} {n d : V → ℕ}

theorem fin_small (h : E e d) : Small e (fun i => Fin (d i)) := h.finset

theorem addr_small (h : E e d) : Small e (fun i => Addr (d i)) :=
  digit_small.pair (fin_small h)

theorem data_small (h : E e d) : Small e (fun i => Data (d i)) :=
  (fin_small h).pair (fin_small h)

theorem triple_small (h : E e d) : Small e (fun i => Triple (Data (d i))) :=
  (data_small h).pair ((data_small h).pair (data_small h))

theorem wire_small (h : E e d) (k : E e n) : Small e (fun i => Wire (d i) (n i)) :=
  small_sum (data_small h) (small_sum (addr_small h.succ)
    (small_sum (addr_small h) ((addr_small h).pair ((fin_small k.succ).pair (fixed univ)))))

theorem one_lit {X : V → Type} [∀ i, Code (X i)] {a : ∀ i, X i}
    (h : E e a) (b : Bool) : E e (fun i => it (a i) b) :=
  let l := h.pair (fixed b)
  l.pair (l.pair l)

theorem data_cost (n : V → ℕ) {a : ∀ i, Data (d i)} (h : E e a) :
    E e (fun i => data (n i) (a i)) := by
  unfold data
  exact in_left _ h

theorem step_cost (n : V → ℕ) {a : ∀ i, Chain (d i)} (h : E e a) :
    E e (fun i => step (n i) (a i)) := by
  unfold step
  exact in_right _ (in_left _ h)

theorem sel_cost (n : V → ℕ) {a : ∀ i, Addr (d i)} (h : E e a) :
    E e (fun i => sel (n i) (a i)) := by
  unfold sel
  exact in_right _ (in_right _ (in_left _ h))

theorem atom_cost {a : ∀ i, Addr (d i)} {b : ∀ i, Value (n i)}
    (h : E e a) (k : E e b) : E e (fun i => atom (a i) (b i)) := by
  unfold atom
  exact in_right _ (in_right _ (in_right _ (h.pair k)))

end Knowing.SATBits
