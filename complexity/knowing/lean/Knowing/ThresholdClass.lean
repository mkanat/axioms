import Knowing.WalshComparable

/-!
# From one unknown threshold per length to P = NP

Compile one parity mask before fixing a table dimension. When there is
one projected output, all the parity answers on combinations of a batch
are the signs of a single Walsh column. The feature table rules out
one such column. This supplies exactly the hypothesis of the existing
list and search algorithm.
-/

noncomputable section
open Computability ComplexityTheory
namespace Knowing
open Blocks Fast Finset Table Batch
open scoped Classical

theorem PrintedTests.walsh {D : Word → Bool} (tests : PrintedTests D) :
    WalshComparable D := by
  obtain ⟨d,hd,U,time,good⟩ := tests
  let B := fun n => WalshBatch (arity (d n))
  let v := fun n (q : B n) (z : Position (d n)) => U n (q z)
  have size : Sized unary (fun n => 2^arity (d n)) := by
    simpa only [Position,Masks,Fintype.card_fun,Fintype.card_fin,Fintype.card_bool] using
      hd.positions.card.bound
  refine ⟨_,hd.arity,size,fun n q => Table.missing (v n q),?_,?_⟩
  · let G := fun x : Sigma B => Position (d x.1)
    have small : Small (extra unary B) G := hd.positions.sets.up B
    apply (hd.up B).missing
    apply small.tabulate
    exact ((time.up B).up G).eval (((inner unary B).up G).apply (inner _ _))
  intro n q le
  obtain ⟨w,ok⟩ := good n
  by_contra! equal
  apply cannot_fit (v n q) w
  intro z
  have test := ok (q z) (le z)
  rw [equal z] at test
  exact test

theorem PrintedTests.lists (tests : PrintedTests Book.counter) : ListsProjections :=
  tests.walsh.lists

theorem equal_of_printed_hard {D : Word → Bool} (tests : PrintedTests D)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP := equal_of_lists (tests.pull hard).lists

theorem equal_of_lt1_hard {D : Word → Bool} (tests : LT1 D)
    (hard : PolyTimeManyOneReducible raw raw (language Book.counter) (language D)) :
    P = NP := equal_of_printed_hard tests.printed hard

theorem printed_iff : PrintedTests Book.counter ↔ P = NP :=
  ⟨fun h => equal_of_lists h.lists,fun h => (lt1_of_p (Book.search_iff.mp h)).printed⟩

theorem lt1_iff : LT1 Book.counter ↔ P = NP :=
  ⟨fun h => printed_iff.mp h.printed,fun h => lt1_of_p (Book.search_iff.mp h)⟩

end Knowing
