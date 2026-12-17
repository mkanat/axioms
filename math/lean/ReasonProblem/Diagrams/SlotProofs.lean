import ReasonProblem.Diagrams.Assume

/-! Each operation builds a substitution mark in the smaller book. The only
inputs for a variable occurrence are lookup proofs for its exact slot. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

abbrev Lookup (s i t : Sign) := Written bare (nlookup s i t)
abbrev LookupP (s i j : Sign) := Written bare (plookup s i j)
abbrev MapTerm (s t u : Sign) := Written bare (mapped s t u)
abbrev Change (s z p q : Sign) := Written bare (moved s z p q)

namespace Check
variable {s z p q a b i j t u : Sign}

private theorem n : Closed signs readSign (Written bare) := bareRules.1.1
private theorem v : Closed signs readPredicate (Written bare) := bareRules.1.2.1
private theorem e : Closed signs writeTerm (Written bare) := bareRules.1.2.2.1
private theorem g : Closed signs writeAtom (Written bare) := bareRules.1.2.2.2.1
private theorem c : Closed signs writeFormula (Written bare) := bareRules.1.2.2.2.2

theorem sameN (i : Sign) : Lookup keep i (letter i) := n.1 i
theorem skipN (i : Sign) : Lookup skip i (letter (after i)) := n.2.1 i
theorem frontN (t : Sign) : Lookup (give t) tip t := n.2.2.1 t
theorem behindN (t i : Sign) : Lookup (give t) (after i) (letter i) := n.2.2.2.1 t i
theorem underN (s : Sign) : Lookup (lift s) tip (letter tip) := n.2.2.2.2.1 s
theorem furtherN (h : Lookup s i t) (g : MapTerm skip t u) :
    Lookup (lift s) (after i) u := n.2.2.2.2.2 s i t u h g

theorem sameP (i : Sign) : LookupP keep i i := v.1 i
theorem skipP (i : Sign) : LookupP skip i (after i) := v.2.1 i
theorem frontP (j : Sign) : LookupP (give j) tip j := v.2.2.1 j
theorem behindP (j i : Sign) : LookupP (give j) (after i) i := v.2.2.2.1 j i
theorem underP (s : Sign) : LookupP (lift s) tip tip := v.2.2.2.2.1 s
theorem furtherP (h : LookupP z i j) : LookupP (lift z) (after i) (after j) :=
  v.2.2.2.2.2 z i j h

theorem variableAt (h : Lookup s i t) : MapTerm s (letter i) t := e.1 s i t h
theorem literal (s t : Sign) : MapTerm s (quote t) (quote t) := e.2.1 s t
theorem combineAt (h : MapTerm s a p) (k : MapTerm s b q) :
    MapTerm s (combine a b) (combine p q) := e.2.2 s a b p q h k

theorem falseAt (s z : Sign) : Change s z tip tip := g.1 s z
theorem equality (z : Sign) (h : MapTerm s a p) (k : MapTerm s b q) :
    Change s z (eqn a b) (eqn p q) := g.2.1 s z a b p q h k
theorem bitAt (h : LookupP z i j) (k : MapTerm s a b) :
    Change s z (bit i a) (bit j b) := g.2.2 s z i j a b h k

theorem andAt (h : Change s z a p) (k : Change s z b q) :
    Change s z (both a b) (both p q) := c.1 s z a b p q h k
theorem impliesAt (h : Change s z a p) (k : Change s z b q) :
    Change s z (arrow a b) (arrow p q) := c.2.1 s z a b p q h k
theorem allNAt (h : Change (lift s) z p q) :
    Change s z (allN p) (allN q) := c.2.2.1 s z p q h
theorem allPAt (h : Change s (lift z) p q) :
    Change s z (allP p) (allP q) := c.2.2.2 s z p q h

end Check

end Raw

end ReasonProblem.Diagrams.Reflection
