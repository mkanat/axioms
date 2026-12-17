import ReasonProblem.Recognition.Replay
import ReasonProblem.Recognition.Exact

/-! One control table for the whole comparison model. Its two
certificate inputs compute initialization and the next instruction.
An indicated Similarity test is performed separately in the same system. -/
namespace ReasonProblem.Recognition.Control
open ReasonSpace.Paper Completions Possibility FiniteRecord Current Simulate Implementation
noncomputable section
variable {n : ℕ} {J X : Type} [Fintype J] [Primcodable X]

def Executes (m : Device) (e : J ≃ Fin n) (s : Laws J) (a b c : J)
    (init step : Certificate) (i : ℕ) (v : Bool) :=
  ∃ y, Gives m s a b c init (Encodable.encode i) y ∧ Runs e m s a b c step y v

def Implements (m : Device) (e : J ≃ Fin n) (a b c : J)
    (r : Rule J X) (start : ℕ → X) (init step : Certificate) :=
  ∃ f : X → Instruction n, (∀ x, Correct e a r x (f x)) ∧
    ∀ s : Laws J, Calculates m s a b c init start ∧ Calculates m s a b c step f ∧
      ∀ i v, Executes m e s a b c init step i v ↔
        Decision.Returns answer r s (start i) v

theorem table :
    ∃ m : Device, m.Accurate ∧
      ∀ {n : ℕ} {J X : Type} [Fintype J] [Primcodable X] (e : J ≃ Fin n) (a b c : J),
        a ≠ b → a ≠ c → b ≠ c → ∀ (r : Rule J X) (start : ℕ → X),
          Program r → Computable start → ∃ init step, Implements m e a b c r start init step := by
  obtain ⟨m,g⟩ := Implementation.single
  refine ⟨m,g,?_⟩
  intro n J X _ _ e a b c ab ac bc r start p k
  obtain ⟨f,t,h⟩ := makes e a r p ⟨_,_,_,ask_atoms ab ac bc⟩
  obtain ⟨init,y⟩ := calculate g k
  obtain ⟨step,z⟩ := calculate g t
  refine ⟨init,step,f,h,fun s => ?_⟩
  have u := y s _ _ _ ab ac bc
  have v := z s _ _ _ ab ac bc
  refine ⟨u,v,fun i o => ?_⟩
  constructor
  · rintro ⟨j,w,l⟩
    exact backward v h l ((u i j).mp w)
  exact fun l => ⟨_,(u i _).mpr rfl,forward v h l⟩

/-- In particular this is a realization of the search from a written
list of finite tests, without an input prepared with a table of answers. -/
theorem search {C : Laws J → Prop} {P : ℕ → Laws J → Prop} (q : Question J)
    (l : Listed C P) :
    ∃ (m : Device) (a b c : J) (init step : Certificate),
      m.Accurate ∧ a ≠ b ∧ a ≠ c ∧ b ≠ c ∧ ∀ i s, C s →
        (P i s ↔ Executes m (Fintype.equivFin J) s a b c init step i true) := by
  obtain ⟨m,g,h⟩ := table
  obtain ⟨X,_,r,start,p,k,w⟩ := (recognition q).mpr l
  obtain ⟨a,b,c,_,_,_,ab,ac,bc⟩ := q.ok.reps
  obtain ⟨init,step,_,_,e⟩ := h (Fintype.equivFin J) a b c ab ac bc r start p k
  exact ⟨m,a,b,c,init,step,g,ab,ac,bc,fun i s t =>
    (w i s t).trans ((e s).2.2 i true).symm⟩

end
end ReasonProblem.Recognition.Control
