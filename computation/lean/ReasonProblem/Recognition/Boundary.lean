import ReasonProblem.Recognition.Lengths
import ReasonProblem.Recognition.Splitting
import ReasonProblem.FiniteRecord.Limits
import ReasonProblem.Freedom.Bounded

/-! No lower bound on the number of labels. In the degenerate case
without a question there is at most one possible answer relation. -/
namespace ReasonProblem.Recognition
open ReasonSpace.Paper Completions Possibility Decision FiniteRecord Evidence
noncomputable section
open Classical
variable {J : Type} [Fintype J] {C P : Laws J → Prop}

theorem small (h : ¬Freedom.Multiple C) (P : Laws J → Prop) :
    Decided C (fun _ => P) := by
  let A (_ : ℕ) := ∃ t, C t ∧ P t
  have test : ComputablePred A :=
    decide_via (Computable.const (decide (A 0))) (by simp [A])
  refine ⟨ℕ,inferInstance,finish J A,id,simple test,Computable.id,fun n s c =>
    ⟨⟨_,.done rfl⟩,?_⟩⟩
  have e : A n ↔ P s := by
    refine ⟨?_,fun a => ⟨s,c,a⟩⟩
    rintro ⟨t,d,p⟩
    have eq : t = s := by_contra fun ne => h ⟨t,s,d,c,ne⟩
    exact eq ▸ p
  intro b a
  have stay : move (finish J A) s = id := rfl
  obtain ⟨k,u⟩ := execution.mp a
  simp only [stay,Function.iterate_id,id_eq,finish,Sum.inl.injEq] at u
  rw [← u,decide_eq_true_eq,e]

theorem yes_of_decision (d : Decided C (fun _ => P)) : Recognized C (fun _ => P) := by
  obtain ⟨S,i,r,x,p,k,g⟩ := d
  refine ⟨S,i,r,x,p,k,fun n s h => ?_⟩
  obtain ⟨⟨b,t⟩,e⟩ := g n s h
  exact ⟨fun a => (e b t).mpr a ▸ t,fun z => (e _ z).mp rfl⟩

theorem single (h : ¬Freedom.Multiple C) : Finite {s // C s} := by
  have : Subsingleton {s // C s} :=
    ⟨fun a b => Subtype.ext (by_contra fun ne => h ⟨_,_,a.property,b.property,ne⟩)⟩
  infer_instance

theorem available (h : Freedom.Multiple C) : Nonempty (Question J) := by
  obtain ⟨s,t,_,_,ne⟩ := h
  obtain ⟨q,_⟩ := not_forall.mp (mt separate ne)
  exact ⟨q⟩

theorem recognition_boundary : RecognizesAll C ↔ Finite {s // C s} := by
  by_cases h : Freedom.Multiple C
  · exact positive_iff (available h).some
  exact iff_of_true (fun P _ => yes_of_decision (small h P)) (single h)

theorem decision_boundary : DecidesAll C ↔ BoundedRuns C := by
  by_cases h : Freedom.Multiple C
  · exact both_iff (available h).some
  exact iff_of_true (fun P _ => small h P) (finite_bounded (single h))

theorem by_stability : DecidesAll C ↔ Observable answer (fun s => ¬C s) ∧ Possibility.Uniform C :=
  decision_boundary.trans runs_iff

theorem by_cover : DecidesAll C ↔ FiniteCover C :=
  by_stability.trans cover_iff.symm

theorem prescribed (h : Freedom.Prescribed C) : DecidesAll C ↔ ¬Freedom.Multiple C :=
  decision_boundary.trans (Freedom.bounded h)

theorem gap (h : Freedom.Prescribed C) (a : Freedom.Multiple C) :
    ∃ P, TwoSided C P ∧ Eludes C P :=
  unbounded_gap (available a).some (fun b => (Freedom.bounded h).mp b a)

end
end ReasonProblem.Recognition
