import ReasonProblem.Diagrams.UnaskedReply

/-! At each named state a tester can ask for any one answer and jump according
to the reply or stop with a verdict. Termination at other inputs and a bound on
the number of questions are both unnecessary. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

inductive Instruction where
  | done (value : Bool)
  | ask (address yes no : Sign)

abbrev Plan := Sign → Instruction

inductive Stops (P : Plan) (r : Rule) : Sign → Bool → Prop where
  | done {i b} : P i = .done b → Stops P r i b
  | yes {i x j k b} : P i = .ask x j k → r.Yes x → Stops P r j b → Stops P r i b
  | no {i x j k b} : P i = .ask x j k → ¬r.Yes x → Stops P r k b → Stops P r i b

def Local (f : Rule → Prop) :=
  ∀ r, f r → ∃ s, ∀ t, r.Matches t s → f t

variable {P : Plan} {r : Rule} {i : Sign} {b : Bool}

theorem observed (P : Plan) (i : Sign) (b : Bool) : Local (fun r => Stops P r i b) := by
  intro r h
  induction h with
  | done e => exact ⟨tip,fun _ _ => .done e⟩
  | @yes _ x j k _ e y _ ih =>
    obtain ⟨s,g⟩ := ih
    exact ⟨fork x s,fun _ w =>
      .yes e ((w _ (.here _ _)).mp y) (g _ (fun _ d => w _ (.more _ d)))⟩
  | @no _ x j k _ e n _ ih =>
    obtain ⟨s,g⟩ := ih
    exact ⟨fork x s,fun _ w =>
      .no e (fun a => n ((w _ (.here _ _)).mpr a)) (g _ (fun _ d => w _ (.more _ d)))⟩

theorem openAnswers {f : Rule → Prop} (g : Local f) (h : f r) :
    ∃ x, ∃ a b : Rule, f a ∧ f b ∧ a.Yes x ∧ ¬b.Yes x := by
  obtain ⟨s,k⟩ := g _ h
  obtain ⟨x,_,a,b,l,m,d,e⟩ := r.twoAnswers s
  exact ⟨x,a,b,k _ l,k _ m,d,e⟩

theorem noRecognition (r : Rule) (P : Plan) (i : Sign) (b : Bool) :
    ¬∀ t, Stops P t i b ↔ r.Same t := by
  intro e
  obtain ⟨x,a,c,h,g,y,n⟩ := openAnswers (observed P i b) ((e _).mpr r.self)
  exact n (((e c).mp g x).mp (((e a).mp h x).mpr y))

theorem hidesOne (h : Stops P Rule.never i b) :
    ∃ x, Stops P (Rule.just x) i b ∧ ¬Rule.never.Same (Rule.just x) := by
  obtain ⟨s,m⟩ := observed P i b _ h
  exact ⟨s,m _ (Rule.missingYes s).1,(Rule.missingYes s).2⟩

end Patterns

end ReasonProblem.Diagrams.Reflection
