import ReasonProblem.Diagrams.RuleLanguage

/-! Write a question about all the rows closed under the rules. The argument of
the question becomes its own input label. No substitution or proof search
program is an input. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Ink
open Sign

@[match_pattern] def more (i : Sign) := fork tip i
@[match_pattern] def name := tip
@[match_pattern] def literal := more name
@[match_pattern] def pair := more literal
@[match_pattern] def same := more pair
@[match_pattern] def asks := more same
@[match_pattern] def both := more asks
@[match_pattern] def arrow := more both
@[match_pattern] def each := more arrow
@[match_pattern] def every := more each
@[match_pattern] def goal := more every

def push {N : Type} (f : N → Sign) := place (fun i => more (f i)) tip

end Ink

variable {D N V : Type}

def Pattern.write (v : N → Sign) : Pattern N → Sign
  | .var i => .fork Ink.name (v i)
  | .lit t => .fork Ink.literal t
  | .pair a b => .fork Ink.pair (.fork (a.write v) (b.write v))

def Sentence.write :
    {N V : Type} → Sentence N V → (N → Sign) → (V → Sign) → Sign
  | _,_,.eq a b,n,_ => .fork Ink.same (.fork (a.write n) (b.write n))
  | _,_,.bit i a,n,v => .fork Ink.asks (.fork (v i) (a.write n))
  | _,_,.absurd,_,_ => .tip
  | _,_,.and p q,n,v => .fork Ink.both (.fork (p.write n v) (q.write n v))
  | _,_,.imp p q,n,v => .fork Ink.arrow (.fork (p.write n v) (q.write n v))
  | _,_,.allN p,n,v => .fork Ink.each (p.write (Ink.push n) v)
  | _,_,.allP p,n,v => .fork Ink.every (p.write n (Ink.push v))

abbrev Unary := Sentence (Option Empty) Empty

def text (p : Unary) := p.write (Ink.push Empty.elim) Empty.elim

def claim (A : Alphabet D) (a b : D) := A.join (A.read Ink.goal) (A.join a b)

def atInput (p : Unary) (s : Sign) := Sign.fork Ink.goal (.fork s (text p))

theorem read_claim (A : Alphabet D) (p : Unary) (s : Sign) :
    A.read (atInput p s) = claim A (A.read s) (A.read (text p)) := rfl

def self : Pattern (Option Empty) :=
  .pair (.lit Ink.goal) (.pair (.var none) (.var none))

def question (r : Book) : Unary :=
  .imp (.allP (.imp ((r.change some).say none) (.bit none self))) .absurd

def atSelf (r : Book) := atInput (question r) (text (question r))

def Says (A : Alphabet D) (P : Range D) (p : Unary) (x : D) :=
  p.eval A P (place Empty.elim x) Empty.elim

theorem question_at (A : Alphabet D) (P : Range D) (r : Book) (x : D) :
    Says A P (question r) x ↔ ¬Forced A P r (claim A x x) := by
  have k (U : D → Prop) :
      ((r.change some).say (none : Option Empty)).eval A P
        (place Empty.elim x) (place Empty.elim U) ↔ Closed A r U := by
    apply (Rules.says _ _ _ _ _ _).trans
    exact r.changed A U (fun i => i.elim)
  constructor
  · intro n h
    apply n
    exact fun U u g => h U u ((k U).mp g)
  intro n h
  exact n fun U u g => h U u ((k U).mpr g)

theorem fixed (A : Alphabet D) (P : Range D) (r : Book) :
    Says A P (question r) (A.read (text (question r))) ↔
      ¬Forced A P r (A.read (atSelf r)) :=
  question_at A P r _

end ReasonProblem.Diagrams.Reflection
