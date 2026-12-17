import ReasonProblem.Possibility.Bounds
import ReasonSpace.Foundations.Entries

/-! Specialization to exactly the records and the readings used in the
space formalization. A family's index can be infinite. Each record is finite. -/
namespace ReasonProblem.Possibility
open ReasonSpace.Paper Completions Evidence
variable {J T : Type} [Fintype J]

def questions (l : List (Entry J)) : List (Question J) :=
  l.map fun e => ⟨_,_,_,e.legal⟩

def Matches (l : List (Entry J)) (s : Laws J) := Fits s.r l

theorem matches_iff {s t : Laws J} {l : List (Entry J)}
    (h : Agree answer (questions l) s t) : Matches l s ↔ Matches l t := by
  have eq (e : Entry J) (m : e ∈ l) : e.holds s.r ↔ e.holds t.r := by
    have a := h ⟨_,_,_,e.legal⟩ (List.mem_map.mpr ⟨e,m,rfl⟩)
    let q : Question J := ⟨_,_,_,e.legal⟩
    change ((e.forward ↔ (answer s q).1) ∧ (e.backward ↔ (answer s q).2)) ↔
      ((e.forward ↔ (answer t q).1) ∧ (e.backward ↔ (answer t q).2))
    rw [show answer s q = answer t q from a]
  exact ⟨fun u e m => (eq e m).mp (u e m),fun u e m => (eq e m).mpr (u e m)⟩

theorem excludes (l : List (Entry J)) : Observable answer (fun t => ¬Matches l t) :=
  fun _ h => ⟨questions l,fun _ e => mt (matches_iff e).mpr h⟩

theorem records (r : T → List (Entry J)) :
    (∃ t : Laws J, ∀ i, Fits t.r (r i)) ↔ BoundedFit (fun i => Matches (r i)) :=
  consistent_iff (fun i => excludes (r i))

theorem runs (l : List (Entry J)) : BoundedRuns (Matches l) ↔ Uniform (Matches l) :=
  runs_on_closed (excludes l)

end ReasonProblem.Possibility
