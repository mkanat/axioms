import Knowing.PathCost

/-! # Uniform construction and evaluation of the printed instance -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability

variable {V : Type} {e : V → Word} {n d : V → ℕ}
    {x : ∀ i, Bits (d i)} {c : ∀ i, Choice (d i)} {q : ∀ i, Questions (d i)}

theorem forbid_cost (n : V → ℕ) {p : ∀ i, Triple (Data (d i))} (h : E e p) :
    E e (fun i => forbid (n i) (p i)) :=
  ((data_cost n h.fst).pair (fixed false)).pair
    (((data_cost n h.snd.fst).pair (fixed false)).pair
     ((data_cost n h.snd.snd).pair (fixed false)))

theorem store_cost (n : V → ℕ) (hd : E e d) (hx : E e x) :
    E e (fun i => store (n i) (x i)) := by
  let T := fun i => Triple (Data (d i))
  let S := fun i => (univ : Finset (T i)).filter (fun p => x i p = true)
  have selected : E e S := (triple_small hd).select (p:=fun i p => x i p = true)
    ((hx.up T).apply (inner e T)).test
  exact selected.image (f:=fun i => forbid (n i))
    (forbid_cost (fun z : Σ i, ↥(S i) => n z.1) (item e S))

theorem board_cost (hd : E e d) (hn : E e n) (hq : E e q) (hx : E e x) :
    E e (fun i => encodeThreeSAT (formula (board (n i) (q i) (x i)))) := by
  let A := fun i => Addr (d i)
  have a := inner e A
  have rows := join_all (addr_small hd) (f:=fun i j => localRows (n i) j (q i j))
    (local_cost (hn.up A) a ((hq.up A).apply a))
  apply explicit (wire_small hd hn)
  exact (((paths_cost n hd).union (links_cost n hd)).union (store_cost n hd hx)).union rows

theorem picks_cost (hc : E e c) : E e (fun i => picks (c i)) := by
  let J := fun _ : V => Fin 3
  have positions : Small e (fun _ => Fin 3) := fixed univ
  have a := inner e J
  exact map_all positions (f:=fun i => address (c i))
    (((hc.up J).apply (a.pair (fixed false))).pair ((hc.up J).apply (a.pair (fixed true))))

theorem allowed_cost (hd : E e d) (hx : E e x) (hc : E e c) :
    Test e (fun i => allowed (x i) (c i)) := by
  let T := fun i => Triple (Data (d i))
  have p := inner e T
  have a := (picks_cost hc).up T
  have check := ((hx.up T).apply p).test
  exact (triple_small hd).forallAll (q:=fun i t => x i t = true → t.1 ∈ picks (c i) →
      t.2.1 ∈ picks (c i) → t.2.2 ∈ picks (c i) → False)
    (check.imp ((a.mem p.fst).imp ((a.mem p.snd.fst).imp (a.mem p.snd.snd).not)))

end Knowing.SATBits
