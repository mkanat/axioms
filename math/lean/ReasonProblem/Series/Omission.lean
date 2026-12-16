import ReasonProblem.Series.Rate
import ReasonProblem.Interpreter.Diagonal
import ReasonProblem.Signed.Supremum

/-! One specific written increasing sequence, bounded by one, with
no written supremum even among signed balances. -/
namespace ReasonProblem.Thirds
open Current CollectionOrderSyntax CollectionRatioSyntax Measure MeasureNotation
  Measure.Balance BalanceNotation Script

namespace Search
variable (s : Search)

def signed (i : Count) := embed (s.items i)

theorem signed_bound : AboveAll s.signed Balance.unit :=
  fun i => (embed_le _ _).mpr (s.cap i)

theorem sign_iff :
    (∃ x, LeastOf s.signed x) ↔ (∃ x, Least s.items x) := by
  constructor
  · rintro ⟨x,h⟩
    refine ⟨x.part,fun i => (embed_le _ _).mp ((h.1 i).chain (bound_self _)),?_⟩
    intro a e
    exact (part_le _ _).mpr (h.2 _ (fun i => (embed_le _ _).mpr (e i)))
  rintro ⟨x,h⟩
  refine ⟨embed x,fun i => (embed_le _ _).mpr (h.1 i),?_⟩
  intro y e
  have k : nil ≤ₛ y := ((embed_le _ _).mpr (Name.bottom _)).chain (e zero)
  have t : Upper s.items y.part :=
    fun i => (embed_le _ _).mp ((e i).chain (bound_self _))
  exact ((embed_le _ _).mpr (h.2 _ t)).chain (to_positive k).2

theorem no_missing_if_rate {r : Code .num .num} (e : s.sequence.CauchyAt r) :
    ∃ x, Least s.items x :=
  ⟨_,((Sequence.near_iff s.rising r).mpr e).least⟩

end Search

def diagonal : Search := ⟨Simulate.hit,Simulate.test⟩

theorem absent : ¬Nonempty diagonal.Decision :=
  fun ⟨e⟩ => Simulate.no_decision e.program e.yes e.no

theorem no_name : ¬∃ x, Least diagonal.items x :=
  fun h => absent (diagonal.name_iff.mp h)

theorem no_signed : ¬∃ x, LeastOf diagonal.signed x :=
  fun h => no_name (diagonal.sign_iff.mp h)

theorem no_locator : ¬Nonempty (Locator (Bounds diagonal.items)) :=
  fun ⟨l⟩ => absent ⟨Search.recover l⟩

theorem no_rate : ¬∃ r, diagonal.sequence.CauchyAt r :=
  fun ⟨_,h⟩ => no_name (diagonal.no_missing_if_rate h)

theorem no_limit : ¬∃ x r, diagonal.sequence.ConvergesAt x r :=
  fun h => no_rate ((Sequence.exact_requirement _).mpr h)

theorem no_witness : ¬Nonempty (Sequence.Witness diagonal.sequence) :=
  fun ⟨w⟩ => no_locator ⟨w.testAt⟩

theorem counterexample :
    diagonal.sequence.Rising ∧ Bounds diagonal.items Ratio.one ∧
      (¬∃ x, Least diagonal.items x) ∧ (¬∃ r, diagonal.sequence.CauchyAt r) :=
  ⟨diagonal.rising,diagonal.cap,no_name,no_rate⟩

end ReasonProblem.Thirds
