import ReasonProblem.Series.Equivalent

/-! The additional premise in the construction from two searches
is explicit. Two negative statements alone would supply no witness
with which to run either search to completion. -/
namespace ReasonProblem.Thirds.Search
open Current Quantity Instructions Measure
variable {s : Search}

/-- Both searches can use the same candidate slot. -/
def fromBoth (s t : Search) (e : ∀ i, t.Appears i ↔ ¬s.Appears i)
    (cover : ∀ i, s.Appears i ∨ t.Appears i) : Replies s := by
  refine ⟨fun i k => s.check i k || t.check i k,s.check,or s.test t.test,s.test,?_,?_⟩
  · intro i
    rcases cover i with ⟨k,h⟩|⟨k,h⟩
    · exact ⟨k,(one_iff _ _).mpr (.inl h)⟩
    exact ⟨k,(one_iff _ _).mpr (.inr h)⟩
  intro i k h
  exact ⟨fun a => ((one_iff _ _).mp h).resolve_right
    (fun v => (e i).mp ⟨k,v⟩ a),fun n u => n ⟨k,u⟩⟩

theorem both_ways (s : Search) (dec : ∀ i, s.Appears i ∨ ¬s.Appears i) :
    Nonempty s.Replies ↔ ∃ t : Search, ∀ i, t.Appears i ↔ ¬s.Appears i := by
  constructor
  · rintro ⟨d⟩
    exact ⟨⟨d.reject,d.rejects⟩,d.negative⟩
  rintro ⟨t,e⟩
  exact ⟨fromBoth s t e fun i => (dec i).imp_right (e i).mpr⟩

end ReasonProblem.Thirds.Search
