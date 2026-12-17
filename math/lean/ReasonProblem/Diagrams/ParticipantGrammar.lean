import ReasonProblem.Diagrams.Trace

/-! A stock lists current individuals. A description is either a reference to
one of them or a bracket with two descriptions. Regrouping applies to
descriptions. The test for actual formation of a Collection additionally asks
whether the two participants differ. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Space
open Sign Raw.Build

open Raw

variable {T : Type} [Build T]

/-- Descriptions. A reference to the same participant twice is permitted in a bracket. -/
def point (i : T) := put nil i
def bracket (x y : T) := put (after nil) (put x y)

/-- The five sorts of grammatical mark. -/
def listed (s i : T) := tag Ink.name (put s i)
def form (s p : T) := tag Ink.literal (put s p)
def uses (p i : T) := tag Ink.pair (put p i)
def same (s p q : T) := tag Ink.same (put s (put p q))
def later (p y t : T) := tag Ink.asks (put p (put y t))

def stockRules : Book :=
  (forTwo fun i s => .mark (listed (put i s) i)) +ᵇ
  (forThree fun j s i => listed s i ⟹ᵇ .mark (listed (put j s) i))

def formation : Book :=
  (forTwo fun s i => listed s i ⟹ᵇ .mark (form s (point i))) +ᵇ
  (forThree fun s x y => form s x ⟹ᵇ form s y ⟹ᵇ .mark (form s (bracket x y)))

def support : Book :=
  (forOne fun i => .mark (uses (point i) i)) +ᵇ
  (forThree fun x y i => uses x i ⟹ᵇ .mark (uses (bracket x y) i)) +ᵇ
  (forThree fun x y i => uses y i ⟹ᵇ .mark (uses (bracket x y) i))

def equivalence : Book :=
  (forTwo fun s x => form s x ⟹ᵇ .mark (same s x x)) +ᵇ
  (forThree fun s x y => same s x y ⟹ᵇ .mark (same s y x)) +ᵇ
  (forFour fun s x y z => same s x y ⟹ᵇ same s y z ⟹ᵇ .mark (same s x z)) +ᵇ
  (forFive fun s x y u v => same s x u ⟹ᵇ same s y v ⟹ᵇ
    .mark (same s (bracket x y) (bracket u v)))

def regroup : Book :=
  (forThree fun s x y => form s x ⟹ᵇ form s y ⟹ᵇ
    .mark (same s (bracket x y) (bracket y x))) +ᵇ
  (forFive fun s x y u v => form s x ⟹ᵇ form s y ⟹ᵇ form s u ⟹ᵇ form s v ⟹ᵇ
    .mark (same s (bracket (bracket x y) (bracket u v)) (bracket (bracket x u) (bracket y v)))) +ᵇ
  (forTwo fun s x => form s x ⟹ᵇ .mark (same s (bracket x x) x))

def iteration : Book :=
  (forTwo fun p y => .mark (later p y (bracket p y))) +ᵇ
  (forThree fun p y t => later p y t ⟹ᵇ .mark (later p y (bracket t y)))

def grammar :=
  stockRules +ᵇ formation +ᵇ support +ᵇ equivalence +ᵇ regroup +ᵇ iteration

end Space

end ReasonProblem.Diagrams.Reflection
