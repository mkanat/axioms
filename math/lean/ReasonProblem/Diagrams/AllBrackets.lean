import ReasonProblem.Diagrams.TwoExtensions

/-! Starting at the one-entry list, retain the old entries and add every
bracket that can be made from two of them, allowing repeated references in the
writing. Each particular writing occurs in a finite list. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Space

namespace Batch

def row (x : Sign) : Sign → Sign
  | tip => tip
  | fork y r => fork (fork x y) (row x r)

def rows (s : Sign) : Sign → Sign
  | tip => tip
  | fork x r => Patterns.join (row x s) (rows s r)

def grow (s : Sign) := Patterns.join s (rows s s)

theorem rowEntry {x y s : Sign} (t : Listed s y) : Listed (row x s) (fork x y) := by
  induction t with
  | here => exact .here _ _
  | more _ _ h => exact .more _ h

theorem entry {x y s r : Sign} (a : Listed r x) (b : Listed s y) :
    Listed (rows s r) (fork x y) := by
  induction a with
  | here => exact Patterns.joined.mpr (.inl (rowEntry b))
  | more _ _ h => exact Patterns.joined.mpr (.inr h)

theorem keeps {s x : Sign} (h : Listed s x) : Listed (grow s) x :=
  Patterns.joined.mpr (.inl h)

theorem bracket {s x y : Sign} (a : Listed s x) (b : Listed s y) :
    Listed (grow s) (fork x y) :=
  Patterns.joined.mpr (.inr (entry a b))

end Batch

inductive Reach {D : Type 1} (r : D → D → Prop) : D → D → Prop where
  | here {a} : Reach r a a
  | thenGo {a b c} : r a b → Reach r b c → Reach r a c

namespace Reach
variable {D : Type 1} {r : D → D → Prop} {a b c : D} {R : Prop}

theorem compose (u : Reach r a b) (v : Reach r b c) : Reach r a c := by
  induction u with
  | here => exact v
  | thenGo h _ k => exact .thenGo h (k v)

theorem compare (h : ∀ {x y z}, r x y → r x z → y = z ∨ R)
    (u : Reach r a b) (v : Reach r a c) : Reach r b c ∨ Reach r c b ∨ R := by
  induction u generalizing c with
  | here => exact .inl v
  | thenGo g t k =>
    cases v with
    | here => exact .inr (.inl (.thenGo g t))
    | thenGo j f =>
      rcases h g j with e|a
      · cases e
        exact k f
      exact .inr (.inr a)

end Reach

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
