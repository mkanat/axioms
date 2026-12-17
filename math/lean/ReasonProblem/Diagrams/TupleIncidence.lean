import ReasonProblem.Diagrams.TupleRecognition

/-! The validity and incidence of names are formulas even when many tuples
describe the same set. No selection of representatives is needed. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin
open Sign

namespace Interpretation
variable {I J A B N V X : Type} (F : Interpretation I J A B)

variable (η : Values A B)

def encodes (r : Sign) (x : Values I J) :=
  F.In η x ∧ Codes F.writings F.predicates r x

def namesItem (r : Sign) (x : (F.candidate η).D) :=
  Codes F.writings F.predicates r x.val

theorem encodesChange {r : Sign} {a b : Values I J} (e : Fits a b) :
    F.encodes η r a ↔ F.encodes η r b :=
  and_congr (F.invariant η e) ⟨fun k => k.respects e,fun k => k.respects e.symm⟩

theorem encodingFormula {C : Scope} {r : C.X → Sign} {x : C.X → Values I J}
    (f : Letter C r) (k : Components C x) :
    Definable C (fun u => F.encodes η (r u) (x u)) :=
  (F.domainFormula η k).and (Codes.definable _ _ f k)

theorem validName (em : Space.ClassicalCases) : Express1 (fun i => ∃ x, F.namesItem η i x) := by
  intro C i h
  have g := existsTuple em F.writings F.predicates (fun u x => F.encodes η (i u) x)
    (fun _ _ _ => F.encodesChange η)
    (fun _ _ e _ k => F.encodingFormula η (e.rows h) k)
  exact g.change (fun _ => ⟨fun ⟨x,a,b⟩ => ⟨⟨x,a⟩,b⟩,fun ⟨x,b⟩ => ⟨x.val,x.property,b⟩⟩)

def incidence (i j : Sign) (x y : Values I J) :=
  F.encodes η i x ∧ F.encodes η j y ∧ Rel F.member η x y

theorem incidenceChange {i j : Sign} {a b c d : Values I J} (e : Fits a b) (f : Fits c d) :
    F.incidence η i j a c ↔ F.incidence η i j b d :=
  and_congr (F.encodesChange η e) (and_congr (F.encodesChange η f) (relInvariant η _ e f))

theorem nameIncidence (em : Space.ClassicalCases) :
    Express2 (fun i j => ∃ x y, F.namesItem η i x ∧ F.namesItem η j y ∧
      (F.candidate η).mem x y) := by
  intro C i j h k
  have g : Definable C (fun u => ∃ x y, F.incidence η (i u) (j u) x y) := by
    apply existsTuple em F.writings F.predicates
    · exact fun _ _ _ e => exists_congr fun _ => F.incidenceChange η e (.self _)
    intro D f e x a
    apply existsTuple em F.writings F.predicates
    · exact fun _ _ _ l => F.incidenceChange η (.self _) l
    intro H d l y b
    have m := e.thenUse l
    exact (F.encodingFormula η (m.rows h) (a.along l)).and
      ((F.encodingFormula η (m.rows k) b).and (relFormula η _ (a.along l) b))
  apply g.change
  intro u
  constructor
  · rintro ⟨x,y,⟨p,hx⟩,⟨q,hy⟩,r⟩
    exact ⟨⟨x,p⟩,⟨y,q⟩,hx,hy,r⟩
  rintro ⟨x,y,hx,hy,r⟩
  exact ⟨x.val,y.val,⟨x.property,hx⟩,⟨y.property,hy⟩,r⟩

def names (em : Space.ClassicalCases) (ext : (F.candidate η).Tests
    FiniteProof.SetLanguage.extensionality) : (F.candidate η).Names where
  describes := F.namesItem η
  onto x := Codes.exists em _ _ x.val
  respects e h := Codes.change h e
  only {i x y} h k := by
    have a : (F.candidate η).eq x x := ext x x (fun _ => ⟨id,id⟩)
    exact (relInvariant η F.equal (.self _) (Codes.same h k)).mp a
  valid := F.validName η em
  incidence := F.nameIncidence η em

end Interpretation

end Henkin

end ReasonProblem.Diagrams.Reflection
