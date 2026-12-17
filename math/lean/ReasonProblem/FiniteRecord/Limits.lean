import ReasonProblem.FiniteRecord.Programs
import ReasonProblem.Possibility.Forcing
import ReasonProblem.Translation.Occurrence

/-! Any program agreeing on a task across all completions can be
tested on the effective one. Even one-sided recognition of arithmetic
truth would then give an arithmetic truth predicate. -/
namespace ReasonProblem.FiniteRecord
open ReasonSpace.Paper Classical Completions Possibility Decision
open Current Numbering Questions Written
noncomputable section
variable {J S : Type} [Fintype J] [Primcodable S]
  {r : Rule J S} {start : ℕ → S} {l : List (Entry J)}

def Solves (l : List (Entry J)) (r : Rule J S) (start : ℕ → S) (P : ℕ → Prop) :=
  ∀ s : Laws J, Fits s.r l → ∀ n, (Returns answer r s (start n) true ↔ P n) ∧
    (Returns answer r s (start n) false ↔ ¬P n)

theorem necessary (h : ∃ s : Laws J, Fits s.r l)
    (p : Program r) (a : Computable start) {P : ℕ → Prop} (t : Solves l r start P) :
    ComputablePred P := by
  obtain ⟨s,f,b⟩ := completion l h
  exact ComputablePred.computable_iff_re_compl_re'.mpr
    ⟨(p.enumerable b a true).of_eq fun n => (t s f n).1,
      (p.enumerable b a false).of_eq fun n => (t s f n).2⟩

def finish (J : Type) [Fintype J] (P : ℕ → Prop) : Rule J ℕ := fun n => .inl (decide (P n))

theorem simple {P : ℕ → Prop} (h : ComputablePred P) : Program (finish J P) := by
  have e (v : Question J → W J) : Computed (fieldOf (finish J P) v) :=
    fun _ => Calc.zero
  exact ⟨fun b => (relation Primrec.eq h.decide (Computable.const b)).of_eq
    (by simp [finish]),e _,e _,e _,Computable.id,Computable.id,Computable.id⟩

/-- For the reverse implication the halt test can compute the predicate.
The separate implementation theorem realizes this calculation by a
fixed table on three individuals. -/
theorem exactly (h : ∃ s : Laws J, Fits s.r l) (P : ℕ → Prop) :
    ComputablePred P ↔ ∃ (S : Type) (_ : Primcodable S) (r : Rule J S) (start : ℕ → S),
      Program r ∧ Computable start ∧ Solves l r start P := by
  constructor
  · intro p
    refine ⟨ℕ,inferInstance,finish J P,id,simple p,Computable.id,?_⟩
    intro s _ n
    have e : move (finish J P) s = id := rfl
    simp [execution,e,finish]
  rintro ⟨S,c,r,a,p,k,t⟩
  exact necessary h p k t

def ReadsTruth (m : Mode) (P : ℕ → Prop) :=
  ∀ {k : Script.Kind} (q : Claim Closed Empty k),
    P (standard (Sentences.code q)) ↔ m.interprets q absent

theorem beyond_search {P : ℕ → Prop} (m : Mode) (h : REPred P) : ¬ReadsTruth m P := by
  intro good
  obtain ⟨u,e⟩ := (Interpret.Recursive.occurrence P).mp h
  cases m
  · exact Truth.no_test u (fun q => ((e _).trans (good q)).mpr)
      (fun q => mt ((e _).trans (good q)).mp)
  apply Truth.no_negative_truth (Describe.query u).text
  intro k q
  have y := (Describe.query u).negativeAt (bind absent (claim empty q))
  exact (good q).symm.trans ((e _).symm.trans (not_not.symm.trans y.symm))

/-- One completion of this record defeats every such strategy,
even if only recognition of the true sentences is required. -/
theorem no_record (h : ∃ s : Laws J, Fits s.r l) :
    ∃ s : Laws J, Fits s.r l ∧ ∀ (m : Mode) {S : Type} [Primcodable S] (r : Rule J S)
      (start : ℕ → S), Program r → Computable start →
      ¬ReadsTruth m (fun n => Returns answer r s (start n) true) := by
  obtain ⟨s,a,b⟩ := completion l h
  exact ⟨s,a,fun m _ _ _ _ p k => beyond_search m (p.enumerable b k true)⟩

end
end ReasonProblem.FiniteRecord
