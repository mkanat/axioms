import Knowing.ProbeEdge

/-! # An inclusion test requests two bits of two addresses -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits

abbrev Place (u : ℕ) := Bool × Pos u × Bool
abbrev Width (u : ℕ) := Fintype.card (Place u)

theorem width (u : ℕ) : Width u = 8*u := by
  simp [Width,Place,Pos]
  ring

variable {u : ℕ}

def carrier (x : Item u) (p : Pos u × Bool) := decide (atBit x p.1 = p.2)

def target (c : Pair u) : Masks (Width u) := fun i =>
  let p := orderAll (Place u) i
  if p.1 then carrier c.2 p.2 else carrier c.1 p.2

def query (a : Probe u × Reply) : Masks (Width u) := fun i =>
  let p := orderAll (Place u) i
  if p.1 then decide (p.2 = (a.1.2,a.2.2)) else decide (p.2 = (a.1.1,a.2.1))

theorem query_spec (p : Probe u) (b : Reply) (c : Pair u) :
    SATBits.includes (Width u) (query (p,b),target c) = true ↔ b = correct c p := by
  rw [SATBits.includes,decide_eq_true_eq]
  constructor
  · intro h
    apply Prod.ext
    · have eq := h ((orderAll (Place u)).symm (false,p.1,b.1))
      simpa [target,query,carrier,correct,eq_comm] using eq
    have eq := h ((orderAll (Place u)).symm (true,p.2,b.2))
    simpa [target,query,carrier,correct,eq_comm] using eq
  rintro rfl i
  cases h : orderAll (Place u) i with
  | mk s a =>
    cases s <;> simp [target,query,h,correct,carrier] <;> rintro rfl <;> rfl

variable {V : Type} {e : V → Word} {w : V → ℕ}

theorem bool_small : Small e (fun _ => Bool) := fixed univ

theorem positions (h : E e w) : Small e (fun i => Pos (w i)) :=
  bool_small.pair (SATBits.fin_small h)

theorem probes (h : E e w) : Small e (fun i => Probe (w i)) :=
  (positions h).pair (positions h)

theorem places (h : E e w) : Small e (fun i => Place (w i)) :=
  bool_small.pair ((positions h).pair bool_small)

theorem item_small (h : E e w) (s : Sized e (fun i => 2^w i)) :
    Small e (fun i => Item (w i)) := (h.masks s).pair (h.masks s)

theorem bit_cost {x : ∀ i, Item (w i)} {p : ∀ i, Pos (w i)}
    (h : E e x) (j : E e p) : E e (fun i => atBit (x i) (p i)) :=
  j.fst.test.choose (h.snd.apply j.snd) (h.fst.apply j.snd)

theorem target_cost (h : E e w) {c : ∀ i, Pair (w i)} (hc : E e c) :
    E e (fun i => target (c i)) := by
  let m := fun i => Width (w i)
  have p : Small (indexed e m) (fun x => Place (w x.1)) := (places h).sets.ix m
  have a := p.atNumber (atIndex e m)
  have l := (bit_cost (hc.fst.ix m) a.snd.fst).eq a.snd.snd
  have r := (bit_cost (hc.snd.ix m) a.snd.fst).eq a.snd.snd
  exact functions (places h).card (a.fst.test.choose r.decide l.decide)

theorem query_cost (h : E e w) {q : ∀ i, Probe (w i) × Reply} (hq : E e q) :
    E e (fun i => query (q i)) := by
  let m := fun i => Width (w i)
  have p : Small (indexed e m) (fun x => Place (w x.1)) := (places h).sets.ix m
  have a := p.atNumber (atIndex e m)
  have v := hq.ix m
  have l := a.snd.eq (v.fst.fst.pair v.snd.fst)
  have r := a.snd.eq (v.fst.snd.pair v.snd.snd)
  exact functions (places h).card (a.fst.test.choose r.decide l.decide)

end Knowing.CliqueBits
