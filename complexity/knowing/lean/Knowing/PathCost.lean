import Knowing.LocalCost

/-! # Printing the selector paths and addressing the data variables -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability

variable {V : Type} {e : V → Word} {n d : V → ℕ}

theorem transition_cost (n : V → ℕ) {a : ∀ i, Addr (d i)} (h : E e a) :
    E e (fun i => transition (n i) (a i)) := by
  have cur : E e (fun i => (a i).2.castSucc) := h.snd.val
  have next : E e (fun i => (a i).2.succ) := h.snd.val.succ
  exact ((step_cost n (h.fst.pair cur)).pair (fixed false)).pair
    (((step_cost n (h.fst.pair next)).pair (fixed true)).pair ((sel_cost n h).pair (fixed true)))

theorem paths_cost (n : V → ℕ) (hd : E e d) :
    E e (fun i => paths (d i) (n i)) := by
  let D := fun _ : V => Digit
  let above := fun z : Sigma D => n z.1
  have a := inner e D
  have first : E (extra e D) (fun z => (0 : Fin (d z.1+1))) := fixed (0:ℕ)
  have last : E (extra e D) (fun z => Fin.last (d z.1)) := hd.up D
  have left := map_all (f:=fun i g => it (step (n i) (d:=d i) (g,0)) true)
    digit_small (one_lit (step_cost above (a.pair first)) true)
  have right := map_all (f:=fun i g => it (step (n i) (g,Fin.last (d i))) false)
    digit_small (one_lit (step_cost above (a.pair last)) false)
  let A := fun i => Addr (d i)
  have move := map_all (f:=fun i => transition (n i)) (addr_small hd)
    (transition_cost (fun z : Sigma A => n z.1) (inner e A))
  exact (left.union right).union move

theorem force_cost (n : V → ℕ) {p : ∀ i, Fin 3 × Data (d i)} (h : E e p) :
    E e (fun i => forcePair (n i) (p i)) := by
  have l := sel_cost n ((h.fst.pair (fixed false)).pair h.snd.fst)
  have r := sel_cost n ((h.fst.pair (fixed true)).pair h.snd.snd)
  exact (l.pair (fixed false)).pair
    ((r.pair (fixed false)).pair ((data_cost n h.snd).pair (fixed true)))

theorem links_cost (n : V → ℕ) (hd : E e d) :
    E e (fun i => links (d i) (n i)) := by
  let A := fun i => Fin 3 × Data (d i)
  have positions : Small e (fun _ => Fin 3) := fixed univ
  exact map_all (f:=fun i => forcePair (n i)) (positions.pair (data_small hd))
    (force_cost (fun z : Sigma A => n z.1) (inner e A))

end Knowing.SATBits
