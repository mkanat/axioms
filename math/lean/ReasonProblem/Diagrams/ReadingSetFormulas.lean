import ReasonProblem.Diagrams.ReadingVariables

/-! The parser checks the slots under each binder, the number of arguments, and
all connective tags. Every typed formula is recovered from its writing. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

universe u v w z

def two {A : Type u} {B : Type v} {C : Type w} (f : A → B → C)
    (a : Option A) (b : Option B) : Option C :=
  a.bind fun x => b.map (f x)

def three {A : Type u} {B : Type v} {C : Type w} {D : Type z} (f : A → B → C → D)
    (a : Option A) (b : Option B) (c : Option C) : Option D :=
  a.bind fun x => two (f x) b c

def parse : {V : Type} → Block V → Sign → Option (Formula V)
  | _,_,tip => some .bot
  | _,s,fork Ink.name (fork i j) => two Formula.equal (slot s i) (slot s j)
  | _,s,fork Ink.literal (fork i j) => two Formula.member (slot s i) (slot s j)
  | _,s,fork Ink.pair (fork a b) => two Formula.and (parse s a) (parse s b)
  | _,s,fork Ink.same (fork a b) => two Formula.or (parse s a) (parse s b)
  | _,s,fork Ink.asks (fork a b) => two Formula.imp (parse s a) (parse s b)
  | _,s,fork Ink.both t => (parse (.more s) t).map Formula.all
  | _,s,fork Ink.arrow t => (parse (.more s) t).map Formula.ex
  | _,_,_ => none

theorem parsed {V : Type} (s : Block V) (p : Formula V) : parse s (text s p) = some p := by
  induction p with
  | bot => rfl
  | equal i j =>
    change two Formula.equal (slot s (notationAt s i)) (slot s (notationAt s j)) = _
    rw [atVariable,atVariable]
    rfl
  | member i j =>
    change two Formula.member (slot s (notationAt s i)) (slot s (notationAt s j)) = _
    rw [atVariable,atVariable]
    rfl
  | and p q l r =>
    change two Formula.and (parse s (text s p)) (parse s (text s q)) = _
    rw [l,r]
    rfl
  | or p q l r =>
    change two Formula.or (parse s (text s p)) (parse s (text s q)) = _
    rw [l,r]
    rfl
  | imp p q l r =>
    change two Formula.imp (parse s (text s p)) (parse s (text s q)) = _
    rw [l,r]
    rfl
  | all p k =>
    change (parse (.more s) (text (.more s) p)).map Formula.all = _
    rw [k]
    rfl
  | ex p k =>
    change (parse (.more s) (text (.more s) p)).map Formula.ex = _
    rw [k]
    rfl

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
