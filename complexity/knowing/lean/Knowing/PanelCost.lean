import Knowing.TicketCost

/-! # The complete graph constructor on the pinned CliqueInstance carrier -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits

variable {V : Type} {e : V → Word} {n u : V → ℕ} {q : ∀ i, Jobs (Probe (u i))}
    {B : ∀ i, Table (Masks (u i))}

theorem guard_small (h : E e u) (s : Sized e (fun i => 2^u i)) :
    Small e (fun i => Guard (Masks (u i))) :=
  ((h.masks s).pair bool_small).pair (bool_small.pair bool_small)

theorem row_small (h : E e u) (len : E e n) :
    Small e (fun i => Row (Probe (u i)) (n i)) :=
  (probes h).pair (SATBits.fin_small len.succ)

theorem tickets (h : E e u) (len : E e n) :
    Small e (fun i => Ticket (Probe (u i)) (n i)) :=
  (row_small h len).pair ((bool_small.pair bool_small).pair (fixed univ))

theorem board_small (h : E e u) (s : Sized e (fun i => 2^u i)) (len : E e n) :
    Small e (fun i => Board (u i) (n i)) :=
  SATBits.small_sum (item_small h s) (SATBits.small_sum (guard_small h s) (tickets h len))

theorem panel_cost (h : E e u) (s : Sized e (fun i => 2^u i)) (len : E e n)
    (hq : E e q) (hb : E e B) :
    FastRel e (fun i => panel (B i) (checks (n:=n i) (q i)) (looks (q i))) := by
  have items := item_small h s
  have g := guard_small h s
  have r := tickets h len
  apply join_cost items (SATBits.small_sum g r) (marked_cost hb)
    (join_cost g r (K:=fun _ _ _ => True) (guarding_cost u) (checks_cost n hq) trivial_test)
  let G := fun i => Guard (Masks (u i))
  let R := fun i => Ticket (Probe (u i)) (n i)
  let Z := fun i => Item (u i) × (G i ⊕ R i)
  let G' := fun z : Sigma Z => G z.1
  let R' := fun z : Sigma Z => R z.1
  have a := inner e Z
  apply by_part (X:=G') (Y:=R') (g.sets.up Z) (r.sets.up Z)
    (fun z => Sum.elim (shares z.2.1) (looks (q z.1) z.2.1)) a.snd
  · exact (shared_cost u).apply (fun z : Sigma G' => z.1.1)
      (((input e).up Z).up G') (a.fst.up G') (Fast.inner _ G')
  exact (looks_cost n hq).apply (fun z : Sigma R' => z.1.1)
    (((input e).up Z).up R') (a.fst.up R') (Fast.inner _ R')

theorem instance_cost {A : V → Type} [∀ i, Code (A i)] [∀ i, Fintype (A i)]
    {R : ∀ i, A i → A i → Prop} (keys : Small e A) (h : FastRel e R) (len : E e n) :
    Reg e encodeClique (fun i => instanceOf (R i) (n i)) := by
  let N := fun i => Fintype.card (A i)
  let Z := fun i => Pairs (N i)
  have k : Small (extra e Z) (fun z => A z.1) := keys.sets.up Z
  have p := inner e Z
  have fact := h.apply (fun z : Sigma Z => z.1) (outer e Z) (k.atNumber p.fst) (k.atNumber p.snd)
  exact (tape (R:=fun i j l => R i (orderAll (A i) j) (orderAll (A i) l))
    keys.card fact).prod len.nat

theorem build_cost (h : E e u) (s : Sized e (fun i => 2^u i)) (len : E e n)
    (hq : E e q) (hb : E e B) : Reg e encodeClique (fun i => build (n i) (q i) (B i)) :=
  instance_cost (board_small h s len) (panel_cost h s len hq hb)
    ((fixed 2).add ((((h.masks s).card).mul (fixed 2)).add (row_small h len).card))

end Knowing.CliqueBits
