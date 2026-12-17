import ReasonProblem.Diagrams.CompareBothWays

/-! A finite record as a formula. It is a constraint on simultaneous answers
with repeated decisions allowed. No assumption of an actual prior record enters
the construction. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

inductive Response where
  | left
  | right
  | tie

inductive Record where
  | blank
  | decide (p x y : Sign) (reply : Response) (rest : Record)

variable {N V : Type}

def decision (r : V) (p x y : Term N) : Response → Saying N V
  | .left => strict r p x y
  | .right => strict r p y x
  | .tie => .and (weak r p x y) (weak r p y x)

def recorded (r : V) : Record → Saying N V
  | .blank => .imp .absurd .absurd
  | .decide p x y b k => .and (decision r (.lit p) (.lit x) (.lit y) b) (recorded r k)

def extendsRecord (s : Term N) (r : V) (k : Record) : Saying N V :=
  .and (laws s r) (recorded r k)

def consistent (s : Term N) (k : Record) : Saying N V := someP (extendsRecord s none k)

def forces (s : Term N) (k : Record) (p : Saying N (Option V)) : Saying N V :=
  .and (consistent s k) (.allP (.imp (extendsRecord s none k) p))

def answers (r : Row) (p x y : Sign) : Response → Prop
  | .left => Strict r p x y
  | .right => Strict r p y x
  | .tie => Weak r p x y ∧ Weak r p y x

def recordedAt (r : Row) : Record → Prop
  | .blank => True
  | .decide p x y b k => answers r p x y b ∧ recordedAt r k

def Extends (s : Sign) (r : Row) (k : Record) := Lawful s r ∧ recordedAt r k

variable (ρ : N → Sign) (δ : Assign V) (em : ClassicalCases)
  (s : Term N) (r : V) (k : Record)

theorem decisionAt (p x y : Sign) (b : Response) :
    sat ρ δ (decision r (.lit p) (.lit x) (.lit y) b) ↔ answers (δ r) p x y b := by
  have e : sat ρ δ (decision r (.lit p) (.lit x) (.lit y) b) ↔
      answers (δ r) (signs.read p) (signs.read x) (signs.read y) b := by
    cases b <;> exact Iff.rfl
  rw [self_read,self_read,self_read] at e
  exact e

theorem recordedIff : sat ρ δ (recorded r k) ↔ recordedAt (δ r) k := by
  induction k with
  | blank => exact ⟨fun _ => trivial,fun _ => id⟩
  | decide p x y b _ ih => exact and_congr (decisionAt ρ δ r p x y b) ih

include em

theorem extendsAt : sat ρ δ (extendsRecord s r k) ↔ Extends (givenAt ρ s) (δ r) k :=
  and_congr (lawsAt ρ δ em s r) (recordedIff ρ δ r k)

theorem consistentAt : sat ρ δ (consistent s k) ↔ ∃ u, Extends (givenAt ρ s) u k :=
  (predicateAt ρ δ em _).trans (exists_congr fun u => extendsAt ρ (place δ u) em s none k)

theorem forcesAt (p : Saying N (Option V)) :
    sat ρ δ (forces s k p) ↔
      (∃ u, Extends (givenAt ρ s) u k) ∧
      ∀ u, Extends (givenAt ρ s) u k → sat ρ (place δ u) p :=
  and_congr (consistentAt ρ δ em s k)
    ⟨fun h u e => h u trivial ((extendsAt ρ (place δ u) em s none k).mpr e),
     fun h u _ e => h u ((extendsAt ρ (place δ u) em s none k).mp e)⟩

omit em in
theorem existingDecision {s p x y : Sign} {r : Row} {k b}
    (h : Extends s r (.decide p x y b k)) : Ask s p x y := by
  obtain ⟨l,u,_⟩ := h
  cases b with
  | left | tie => exact l.onDomain u.1
  | right => exact (l.onDomain u.1).reverse

end Space

end ReasonProblem.Diagrams.Reflection
