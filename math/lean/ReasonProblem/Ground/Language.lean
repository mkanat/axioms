import ReasonProblem.Formation.Inscription
import ReasonProblem.Questions.Arithmetic

/-! State the meaning of a formula on legal participants directly.
In these definitions the variables for both sorts are filled by terms
of the space paper. No selection of representatives, number type or
satisfaction predicate on numbers is used. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

/-- The finite grammar fixes a spelling. A participant may be given
in a different legal spelling of the very same Collection. -/
def Number (a b : I) (x : Term I) :=
  Legal x ∧ ∃ t, Numeral a b t ∧ Regroup x t

abbrev Clause := Reading.Formula (Option Empty)

def Bears (a b : I) (x : Term I) (q : Clause) :=
  Legal x ∧ Regroup x (spell a b (marks q))

def Question (a b : I) (x : Term I) := ∃ q, Bears a b x q

/-- Build a literal numeral for this particular occurrence.
The equality signs here describe syntax. Only regrouping compares
participants. Legal formation of every result is proved separately. -/
def Build (a b : I) (r : V → Term I) : Expr V → Term I → Prop
  | .var j,t => Legal (r j) ∧ Numeral a b t ∧ Regroup (r j) t
  | .base,t => t = .point b
  | .step p,t => ∃ x, Build a b r p x ∧ t = wrap a x
  | .add p q,t => ∃ x y, Build a b r p x ∧ Build a b r q y ∧ t = Numerals.add a x y
  | .mul p q,t => ∃ x y, Build a b r p x ∧ Build a b r q y ∧ t = Numerals.mul a b x y

def Equation (a b : I) (r : V → Term I) (p q : Expr V) :=
  ∃ x y, Build a b r p x ∧ Build a b r q y ∧ Regroup x y

/-- First give the logical clauses with the range and meaning of questions
left open. The arithmetic fragment below has no such applications.
The outer reading fills this slot with the arithmetic reading. -/
def Evaluate (a b : I) (m : Mode) (domain : Term I → Prop)
    (apply : Term I → Term I → Prop) :
    {V W : Type} → Form V W → (V → Term I) → (W → Term I) → Prop
  | _,_,.empty,_,_ => m.wrap False
  | _,_,.eq x y,r,_ => m.wrap (Equation a b r x y)
  | _,_,.test j e,r,d => ∃ x, Build a b r e x ∧ apply (d j) x
  | _,_,.both p q,r,d => m.wrap (Evaluate a b m domain apply p r d ∧ Evaluate a b m domain apply q r d)
  | _,_,.either p q,r,d => m.wrap (Evaluate a b m domain apply p r d ∨ Evaluate a b m domain apply q r d)
  | _,_,.give p q,r,d => Evaluate a b m domain apply p r d → Evaluate a b m domain apply q r d
  | _,_,.all p,r,d => ∀ x, Number a b x → Evaluate a b m domain apply p (bind r x) d
  | _,_,.witness p,r,d => m.wrap (∃ x, Number a b x ∧ Evaluate a b m domain apply p (bind r x) d)
  | _,_,.every p,r,d => ∀ u, domain u → Evaluate a b m domain apply p r (bind d u)
  | _,_,.someQ p,r,d => m.wrap (∃ u, domain u ∧ Evaluate a b m domain apply p r (bind d u))

def arithmetic (a b : I) (m : Mode) {s : Script.Kind}
    (p : Claim Closed V s) (r : V → Term I) :=
  Evaluate a b m (fun _ => False) (fun _ _ => False) (includeClaim Empty p) r Empty.elim

def Applies (a b : I) (m : Mode) (u x : Term I) :=
  Number a b x ∧ ∃ q, Bears a b u q ∧ arithmetic a b m q.2 (bind Empty.elim x)

def Says (a b : I) (m : Mode) (p : Form V W) (r : V → Term I) (d : W → Term I) :=
  Evaluate a b m (Question a b) (Applies a b m) p r d

def Sentence (a b : I) (m : Mode) (p : Form Empty Empty) :=
  Says a b m p Empty.elim Empty.elim

end ReasonProblem.Ground
