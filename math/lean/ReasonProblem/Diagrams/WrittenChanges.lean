import ReasonProblem.Diagrams.ChangingAnswers

/-! A written state test and change relation with arbitrary parameters in the
model of the proof rules. An instruction is a writing and either state is a
full predicate. Valid inputs can have many possible outputs. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Change
open Sign Space

open Henkin

def ExpressStep (q : Word → Sign → Sign → Prop) :=
  ∀ {C : Scope} {x : C.X → Word} {i j : C.X → Sign},
    Named C x → Letter C i → Letter C j → Definable C (fun u => q (x u) (i u) (j u))

structure Policy where
  initial : Sign
  valid : Sign → Prop
  step : Word → Sign → Sign → Prop
  validDef : Express1 valid
  stepDef : ExpressStep step
  same : ∀ {i j}, Agree i j → valid i → valid j
  transport : ∀ {x y i j r s}, Eqv x y → Agree i j → Agree r s → step x i r → step y j s

namespace Policy
variable {N V : Type}

def read (initial : Sign) (u : Sentence N (Option V))
    (v : Sentence (Option N) (MoreTwo V)) (ρ : N → Word) (δ : V → Sign) : Policy where
  initial := initial
  valid i := Means u ρ (place δ i)
  step x i j := Means v (place ρ x) (place (place δ i) j)
  validDef := by
    intro C i t
    apply definableMeans u (fun _ => ρ) (fun w => place δ (i w)) (fun _ => .given _)
    rintro (_|_)
    · exact t
    exact .given _
  stepDef := by
    intro C x i j l a b
    apply definableMeans v (fun w => place ρ (x w)) (fun w => place (place δ (i w)) (j w))
    · rintro (_|_)
      · exact l
      exact .given _
    rintro (_|_|_)
    · exact b
    · exact a
    exact .given _
  same := by
    intro i j k
    apply (sameMeaning (fun _ => Eqv.self _) _ u).mp
    rintro (_|_)
    · exact k
    exact .self _
  transport := by
    intro x y i j r s l a b
    apply (sameMeaning _ _ v).mp
    · rintro (_|_)
      · exact l
      exact .self _
    rintro (_|_|_)
    · exact b
    · exact a
    exact .self _

variable (P : Policy)

def CanContinue := P.valid P.initial ∧
  ∀ x i, P.valid i → ∃ j, P.valid j ∧ P.step x i j

def Determined := ∀ x i j k, P.valid i → P.valid j → P.valid k →
  P.step x i j → P.step x i k → Agree j k

def Good (d r : Sign) :=
  (∀ x, Has d x → ∃ i, Slice r x i ∧ P.valid i) ∧
  (Has d alphabet.blank → Slice r alphabet.blank P.initial) ∧
  (∀ a x, Has d (.pair a x) → Has d x ∧
    ∃ i j, Slice r x i ∧ Slice r (.pair a x) j ∧ P.step a i j)

def Reached (x : Word) (i : Sign) := ∃ d r, P.Good d r ∧ Has d x ∧ Slice r x i
def Covers (x : Word) := ∃ i, P.Reached x i

def Run (r : Sign) :=
  (∀ x, ∃ i, Slice r x i ∧ P.valid i) ∧ Slice r alphabet.blank P.initial ∧
    ∀ a x, ∃ i j, Slice r x i ∧ Slice r (.pair a x) j ∧ P.step a i j

end Policy

end Change

end ReasonProblem.Diagrams.Reflection
