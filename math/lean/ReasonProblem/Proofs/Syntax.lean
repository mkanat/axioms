import ReasonProblem.Proofs.Rules

/-! The first two pages generate only terms and formulas with the
specified free places. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Derivation
namespace Sound
variable {n x y : Count}

theorem var (x y : Count) : Valid (line .expression (Current.plus (next x) y) (Numbering.var x)) := by
  apply post
  intro V v h
  obtain ⟨i,rfl⟩ := v.present x ⟨y,h.symm⟩
  exact ⟨.var i,rfl⟩

theorem startTerm (n : Count) : Valid (line .expression n start) :=
  post fun _ _ => ⟨.base,rfl⟩

theorem successor (h : Valid (line .expression n x)) : Valid (line .expression n (step x)) := by
  apply post
  rintro V v rfl
  obtain ⟨a,rfl⟩ := expressionAt v h
  exact ⟨.step a,rfl⟩

theorem binaryTerm (h : Valid (line .expression n x)) (k : Valid (line .expression n y)) :
    Valid (line .expression n (sum x y)) ∧ Valid (line .expression n (product x y)) := by
  refine ⟨post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨a,rfl⟩ := expressionAt v h
    obtain ⟨b,rfl⟩ := expressionAt v k
  · exact ⟨.add a b,rfl⟩
  exact ⟨.mul a b,rfl⟩

theorem terms (r : Typing.Row) : Table.terms.closed r Valid :=
  ⟨var r.b r.c,startTerm r.a,fun h => ⟨successor h,binaryTerm h⟩⟩

theorem absurdity (n : Count) : Valid (line .formula n start) :=
  post fun _ _ => ⟨_,.empty,rfl⟩

theorem equation (h : Valid (line .expression n x)) (k : Valid (line .expression n y)) :
    Valid (line .formula n (equal x y)) := by
  apply post
  rintro V v rfl
  obtain ⟨a,rfl⟩ := expressionAt v h
  obtain ⟨b,rfl⟩ := expressionAt v k
  exact ⟨_,.eq a b,rfl⟩

theorem binaryClaim (h : Valid (line .formula n x)) (k : Valid (line .formula n y)) :
    Valid (line .formula n (both x y)) ∧ Valid (line .formula n (either x y)) ∧
    Valid (line .formula n (give x y)) := by
  refine ⟨post ?_,post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨_,a,rfl⟩ := formulaAt v h
    obtain ⟨_,b,rfl⟩ := formulaAt v k
  · exact ⟨_,.both a b,rfl⟩
  · exact ⟨_,.either a b,rfl⟩
  exact ⟨_,.give a b,rfl⟩

theorem bind (h : Valid (line .formula (next n) x)) :
    Valid (line .formula n (all x)) ∧ Valid (line .formula n (witness x)) := by
  refine ⟨post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨_,p,rfl⟩ := formulaAt v.more h
  · exact ⟨_,.all p,rfl⟩
  exact ⟨_,.witness p,rfl⟩

theorem claims (r : Typing.Row) : Table.claims.closed r Valid :=
  ⟨absurdity r.a,equation,binaryClaim,bind⟩

end Sound
end ReasonProblem.Numbering
