import Knowing.DigitLabels

/-! # Encoding a digit test and a proposed address without search -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Batch

variable {V : Type} {e : V → Word} {u : V → ℕ}

theorem digit_small : Small e (fun _ => Digit) := fixed univ

theorem place_small (h : E e u) : Small e (fun i => Place (u i)) :=
  digit_small.pair ((show Small e (fun i => Fin (u i)) from h.finset).pair (fixed univ))

theorem width_cost (h : E e u) : E e (fun i => Width (u i)) :=
  (place_small h).card

theorem digit_cost {a : ∀ i, Fin (Alphabet (u i))} {p : ∀ i, Fin (u i) × Bool}
    (h : E e u) (s : Sized e (fun i => 2^u i)) (ha : E e a) (hp : E e p) :
    E e (fun i => digitAt (a i) (p i)) :=
  ((((h.masks s).atNumber ha).apply hp.fst).eq hp.snd).decide

theorem query_cost {a : ∀ i, Addr (Alphabet (u i))}
    (h : E e u) (s : Sized e (fun i => 2^u i)) (ha : E e a) :
    E e (fun i => query (a i)) := by
  let w := fun i => Width (u i)
  have p : Small (indexed e w) (fun x => Place (u x.1)) := (place_small h).sets.ix w
  have j := p.atNumber (atIndex _ w)
  have sm := ((h.pow_two s).ix w).bound
  have bit := digit_cost (h.ix w) sm (ha.snd.ix w) j.snd
  apply functions (width_cost h)
  exact ((j.fst.eq (ha.fst.ix w)).decide.test.and bit.test).decide.congr fun _ =>
    Bool.eq_iff_iff.mpr (by rw [decide_eq_true_eq]; exact Bool.and_eq_true_iff.symm)

theorem target_cost {c : ∀ i, Choice (Alphabet (u i))}
    (h : E e u) (s : Sized e (fun i => 2^u i)) (hc : E e c) :
    E e (fun i => target (c i)) := by
  let w := fun i => Width (u i)
  have p : Small (indexed e w) (fun x => Place (u x.1)) := (place_small h).sets.ix w
  have j := p.atNumber (atIndex _ w)
  exact functions (width_cost h) (digit_cost (h.ix w) ((h.pow_two s).ix w).bound
    ((hc.ix w).apply j.fst) j.snd)

end Knowing.SATBits
