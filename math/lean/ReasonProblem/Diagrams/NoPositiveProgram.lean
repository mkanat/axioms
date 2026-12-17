import ReasonProblem.Diagrams.CheckingAnActualRun

/-! Compile the start and step of the program into one
verifier. The positive certificate obstruction excludes recognition of
membership by any such program, even with an available pattern. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Target.Evidence
open Sign Carrier SelfNames

variable {U : Universe} [Fragment U] {K : Carrier U}

namespace Machine

variable {q : Sign → Bool} {f : Sign → Obj U}

theorem translated (g : Available K q) (P : Program) :
    ∃ V : Verifier K, ∀ i j, P.accepts q i j ↔
      ∃ w, V.test (K.literal (fork i j)) (K.literal w) := by
  obtain ⟨s,a,u⟩ := oneStep g P.initial
  obtain ⟨r,h,t⟩ := oneStep g P.step
  let v (k w : Obj U) := ∃ x, s k x ∧ check K h x w
  have k : Relation v := by
    intro C i j x y
    unfold v
    apply Says.existsOne
    exact (a x.old (.here _)).and (formula K h (.here _) y.old)
  refine ⟨⟨v,k⟩,fun i j => exists_congr fun w => ?_⟩
  let m := P.initial.eval q (fork i j)
  apply (follows h t m w).symm.trans
  refine ⟨fun b => ⟨_,(u _ _).mpr (.refl _),b⟩,?_⟩
  rintro ⟨_,l,b⟩
  exact (Relation.respects (formula K h) ((u _ _).mp l) (.refl _)).mp b

theorem relative (g : Available K q) (c : SelfNames.Covers f) (P : Program) :
    ¬∀ i j, f i ∈ᵛ f j ↔ P.accepts q i j := by
  obtain ⟨V,k⟩ := translated g P
  exact fun h => Search.noCertificates K c V (fun i j => (h i j).trans (k i j))

theorem noProgram (c : SelfNames.Covers f) (P : Program) :
    ¬∀ i j, f i ∈ᵛ f j ↔ P.accepts silent i j := by
  obtain ⟨K⟩ := carrier (U := U)
  exact relative (always K) c P

open Henkin SetProof

theorem obstruction {B : Candidate} (h : B.Sound) (s : ∀ p, Tested p → B.Tests p)
    (f : Sign → B.D) (c : ∀ x, ∃ i, B.eq (f i) x) (P : Program) :
    ¬∀ i j, B.mem (f i) (f j) ↔ P.accepts silent i j := by
  let _ : Fragment (B.universeOf h) :=
    fragment (fun p k => (Candidate.tested h _).mp (s p k))
  have a : SelfNames.Covers (fun i => Candidate.read h (f i)) := by
    intro x
    obtain ⟨b,e⟩ := Candidate.represents h x
    obtain ⟨i,v⟩ := c b
    exact ⟨i,((Candidate.equalAt h _ _).mp v).trans e⟩
  exact fun t => noProgram a P
    (fun i j => (Candidate.memberAt h _ _).symm.trans (t i j))

end Machine

end Target.Evidence

end ReasonProblem.Diagrams.Reflection
