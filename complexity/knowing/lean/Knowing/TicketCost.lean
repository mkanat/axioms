import Knowing.PartCost

/-! # Testing selected literals and guard connections on tapes -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits

variable {V : Type} {e : V → Word} {n u : V → ℕ} {q : ∀ i, Jobs (Probe (u i))}
    {B : ∀ i, Table (Masks (u i))}

theorem literal_cost {F : V → ThreeSATInstance} {p : V → Fin 3}
    (h : Reg e encodeThreeSAT F) (j : E e n) (a : E e p) :
    E e (fun i => literal (F i) (n i) (p i)) := by
  have left := (h.binary j.nat computableInPolyTime_clauseLit1Var).number.pair
    (h.binary j.nat computableInPolyTime_clauseLit1Pol).bit
  have mid := (h.binary j.nat computableInPolyTime_clauseLit2Var).number.pair
    (h.binary j.nat computableInPolyTime_clauseLit2Pol).bit
  have last := (h.binary j.nat computableInPolyTime_clauseLit3Var).number.pair
    (h.binary j.nat computableInPolyTime_clauseLit3Pol).bit
  exact (a.eq (fixed 0)).choose left ((a.eq (fixed 1)).choose mid last)

theorem agree_cost {F : V → ThreeSATInstance} {p t : V → Fin 3} {j k : V → ℕ}
    (h : Reg e encodeThreeSAT F) (l : E e j) (r : E e k) (a : E e p) (b : E e t) :
    Test e (fun i => agreeAt (F i) (j i) (k i) (p i) (t i)) := by
  have m := (h.map computableInPolyTime_numClauses_threeSAT).number
  have x := literal_cost h l a
  have y := literal_cost h r b
  exact (l.lt m).imp ((r.lt m).imp ((x.fst.eq y.fst).imp (x.snd.eq y.snd)))

theorem checks_cost (n : V → ℕ) (h : E e q) :
    FastRel e (fun i => checks (n:=n i) (q i)) := by
  let A := fun i => Ticket (Probe (u i)) (n i)
  let D := fun i => A i × A i
  have x := (inner e D).fst
  have y := (inner e D).snd
  have f := ((h.up D).apply (x.fst.fst.pair x.snd.fst)).raw.map Tape.formula.readP
  have ok := agree_cost f x.fst.snd.val y.fst.snd.val x.snd.snd y.snd.snd
  exact (x.fst.eq y.fst).not.and
    ((x.fst.fst.eq y.fst.fst).imp ((x.snd.fst.eq y.snd.fst).and ok))

theorem looks_cost (n : V → ℕ) (h : E e q) :
    FastRel e (fun i => looks (n:=n i) (q i)) := by
  let D := fun i => Item (u i) × Ticket (Probe (u i)) (n i)
  have x := (inner e D).fst
  have v := (inner e D).snd
  have f := ((h.up D).apply (v.fst.fst.pair v.snd.fst)).raw.map Tape.formula.validP
  have a := (bit_cost x v.fst.fst.fst).eq v.snd.fst.fst
  have b := (bit_cost x v.fst.fst.snd).eq v.snd.fst.snd
  exact f.test.and (a.or b)

theorem guarding_cost (u : V → ℕ) :
    FastRel e (fun i => guarding (A:=Masks (u i))) := by
  let A := fun i => Guard (Masks (u i))
  have x := (inner e (fun i => A i × A i)).fst
  have y := (inner e (fun i => A i × A i)).snd
  exact (x.fst.eq y.fst).not.and (x.snd.fst.test.imp (y.snd.fst.test.imp
    ((x.snd.snd.eq y.snd.snd).imp (x.fst.fst.eq y.fst.fst))))

theorem shared_cost (u : V → ℕ) : FastRel e (fun i => shares (A:=Masks (u i))) := by
  have a := inner e (fun i => Item (u i) × Guard (Masks (u i)))
  exact (a.fst.fst.eq a.snd.fst.fst).imp a.snd.snd.fst.test

theorem marked_cost (h : E e B) : FastRel e (fun i => marked (B i)) := by
  let A := fun i => Pair (u i)
  have a := inner e A
  exact (a.fst.fst.eq a.snd.fst).not.and ((h.up A).apply a).test

end Knowing.CliqueBits
