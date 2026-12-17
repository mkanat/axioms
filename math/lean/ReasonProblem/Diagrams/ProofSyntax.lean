import ReasonProblem.Diagrams.LastRule

/-! First-order syntax with one extra test, possession of a finite derivation
in a specified grammar. Its arguments are written terms. No formula constructor
takes a proposition or a semantic predicate. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace FiniteProof
open Sign

variable {V W X : Type}

abbrev Expr := Pattern

def atom (i : V) : Expr V := .var i
def blank : Expr V := .lit tip
def head : Expr (Option V) := .var none

def replace (σ : V → Expr W) : Expr V → Expr W
  | .var i => σ i
  | .lit t => .lit t
  | .pair x y => .pair (replace σ x) (replace σ y)

def shift (i : V) : Expr (Option V) := .var (some i)
def up (p : Expr V) : Expr (Option V) := replace shift p
def under (σ : V → Expr W) := place (fun i => up (σ i)) head
def plug (p : Expr V) : Option V → Expr V := place atom p

inductive Claim : Type → Type 1 where
  | ff {V : Type} : Claim V
  | eq {V : Type} (x y : Expr V) : Claim V
  | mark {V : Type} (t : Expr V) : Claim V
  | both {V : Type} (p q : Claim V) : Claim V
  | alt {V : Type} (p q : Claim V) : Claim V
  | imp {V : Type} (p q : Claim V) : Claim V
  | any {V : Type} (p : Claim (Option V)) : Claim V
  | ex {V : Type} (p : Claim (Option V)) : Claim V

def sub : {V W : Type} → (V → Expr W) → Claim V → Claim W
  | _,_,_,.ff => .ff
  | _,_,σ,.eq x y => .eq (replace σ x) (replace σ y)
  | _,_,σ,.mark x => .mark (replace σ x)
  | _,_,σ,.both p q => .both (sub σ p) (sub σ q)
  | _,_,σ,.alt p q => .alt (sub σ p) (sub σ q)
  | _,_,σ,.imp p q => .imp (sub σ p) (sub σ q)
  | _,_,σ,.any p => .any (sub (under σ) p)
  | _,_,σ,.ex p => .ex (sub (under σ) p)

def raise (p : Claim V) := sub shift p
def put (p : Claim (Option V)) (t : Expr V) := sub (plug t) p
def no (p : Claim V) : Claim V := .imp p .ff
def yes : Claim V := .imp .ff .ff
def iffOf (p q : Claim V) : Claim V := .both (.imp p q) (.imp q p)

def casesOf : {W V : Type} → Rules W → (W → Expr V) → Expr V → Claim V
  | _,_,.mark p,σ,t => .eq t (replace σ p)
  | _,_,.given p r,σ,t => .both (.mark (replace σ p)) (casesOf r σ t)
  | _,_,.both r s,σ,t => .alt (casesOf r σ t) (casesOf s σ t)
  | _,_,.every r,σ,t => .ex (casesOf r (under σ) (up t))

def last (b : Book) (t : Expr V) := casesOf b Empty.elim t

theorem replace_atom (t : Expr V) : replace atom t = t := by
  induction t with
  | var | lit => rfl
  | pair _ _ h k => exact congrArg₂ Pattern.pair h k

theorem replace_ext {σ τ : V → Expr W} (g : ∀ i, σ i = τ i) (t : Expr V) :
    replace σ t = replace τ t := by
  induction t with
  | var i => exact g i
  | lit => rfl
  | pair _ _ h k => exact congrArg₂ Pattern.pair h k

theorem combine (σ : V → Expr W) (τ : W → Expr X) (t : Expr V) :
    replace τ (replace σ t) = replace (fun i => replace τ (σ i)) t := by
  induction t with
  | var | lit => rfl
  | pair _ _ h k => exact congrArg₂ Pattern.pair h k

theorem up_put (x t : Expr V) : replace (plug x) (up t) = t :=
  (combine shift (plug x) t).trans (replace_atom t)

end FiniteProof

end ReasonProblem.Diagrams.Reflection
