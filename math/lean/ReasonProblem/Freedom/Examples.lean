import ReasonProblem.Freedom.Together
import ReasonProblem.Freedom.Bounded
import ReasonProblem.Possibility.Decode
import ReasonProblem.Freedom.Forced

/-! Nonempty examples and the relation to the preceding two papers. -/
namespace ReasonProblem.Freedom
open ReasonSpace.Paper Possibility Completions StabilitySearch
noncomputable section
variable {J : Type} [Fintype J]

/-- A nonempty record on exactly three labels. -/
def entry : Entry I := ⟨A,X,B,initial,true,false,Or.inl rfl⟩

theorem entry_ok (s : World) : Matches [entry] s ↔ premise s := by
  simp [Matches,Fits,entry,Entry.holds,premise,Laws.favors]

theorem example_many : Multiple (Matches [entry]) := by
  have good (z : Replies) := (entry_ok _).mpr (initial_preference z)
  refine ⟨_,_,good (fun _ => true),good (fun _ => false),fun k => ?_⟩
  exact Bool.false_ne_true (congrFun (Possibility.injective k.symm) 0)

theorem example_sharp : ∃ d w, Universal (Matches [entry]) d w ∧ Upper d w ∧
    Optimal (Matches [entry]) d w ∧ BatchUpper d w ∧ BatchLower (Matches [entry]) d w :=
  together (record _) example_many

/-- Fixing all actual answers has exactly one completion. -/
theorem examples_fixed (s : Laws J) :
    ∃ l : Question J → List (Entry J), ∀ t, (∀ q, Matches (l q) t) ↔ t = s := by
  refine ⟨fun q => [FiniteRecord.heard s q],fun t => ?_⟩
  simp only [Matches,Fits,List.forall_mem_singleton,FiniteRecord.heard_iff]
  exact ⟨fun k => (separate k).symm,fun e q => by rw [e]⟩

/-- The classification in the theorem applies even to infinitely
many simultaneous records on the same finite stock. -/
theorem arbitrary {T : Type} (l : T → List (Entry J)) :
    let C := fun s => ∀ i, Matches (l i) s
    (BoundedRuns C ↔ ¬Multiple C) ∧
    (Multiple C → Cardinal.mk {s // C s} = Cardinal.continuum ∧
      ∃ d w, Universal C d w ∧ Upper d w ∧ Optimal C d w ∧
        BatchUpper d w ∧ BatchLower C d w) :=
  ⟨bounded (family l),fun a => ⟨size (family l) a,together (family l) a⟩⟩

end
end ReasonProblem.Freedom
