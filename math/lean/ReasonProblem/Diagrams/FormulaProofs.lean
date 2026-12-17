import ReasonProblem.Diagrams.SlotProofs

/-! A uniform construction of finite substitution certificates through any
fixed formula. This includes the quantifier case on each kind of variable. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

namespace Check
variable {N V : Type} {s z : Sign} {n m : N → Sign} {v w : V → Sign}

def renames (s : Sign) (n m : N → Sign) := ∀ i, Lookup s (n i) (letter (m i))
def reindexes (z : Sign) (v w : V → Sign) := ∀ i, LookupP z (v i) (w i)

theorem nextN (h : renames s n m) : renames (lift s) (Ink.push n) (Ink.push m) := by
  rintro (_|i)
  · exact underN s
  exact furtherN (h i) (variableAt (skipN _))

theorem nextP (h : reindexes z v w) :
    reindexes (lift z) (Ink.push v) (Ink.push w) := by
  rintro (_|i)
  · exact underP z
  exact furtherP (h i)

theorem term (p : Pattern N) (h : renames s n m) :
    MapTerm s (p.write n) (p.write m) := by
  induction p with
  | var i => exact variableAt (h i)
  | lit _ => exact literal _ _
  | pair _ _ l r => exact combineAt l r

theorem formula (p : Sentence N V) (h : renames s n m) (k : reindexes z v w) :
    Change s z (p.write n v) (p.write m w) := by
  induction p generalizing s z with
  | eq a b => exact equality _ (term a h) (term b h)
  | bit i a => exact bitAt (k i) (term a h)
  | absurd => exact falseAt _ _
  | and _ _ l r => exact andAt (l h k) (r h k)
  | imp _ _ l r => exact impliesAt (l h k) (r h k)
  | allN _ l => exact allNAt (l (nextN h) k)
  | allP _ l => exact allPAt (l h (nextP k))

theorem fixedN (n : N → Sign) : renames keep n n := fun _ => sameN _
theorem fixedP (v : V → Sign) : reindexes keep v v := fun _ => sameP _
theorem riseN (n : N → Sign) : renames skip n (fun i => after (n i)) := fun _ => skipN _
theorem riseP (v : V → Sign) : reindexes skip v (fun i => after (v i)) := fun _ => skipP _

theorem readN (n : N → Sign) (j : Sign) :
    renames (give (letter j)) (Ink.push n) (place n j) := by
  rintro (_|i)
  · exact frontN _
  exact behindN _ _

theorem readP (v : V → Sign) (j : Sign) :
    reindexes (give j) (Ink.push v) (place v j) := by
  rintro (_|i)
  · exact frontP _
  exact behindP _ _

end Check

namespace Under
variable {N V : Type} {c : Sign} {n : N → Sign} {v : V → Sign}

theorem atN {p : Sentence (Option N) V} (j : Sign)
    (h : Under c ((Sentence.allN p).write n v)) :
    Under c (p.write (place n j) v) :=
  h.specializeN (Check.formula p (Check.readN n j) (Check.fixedP v))

theorem atP {p : Sentence N (Option V)} (j : Sign)
    (h : Under c ((Sentence.allP p).write n v)) :
    Under c (p.write n (place v j)) :=
  h.specializeP (Check.formula p (Check.fixedN n) (Check.readP v j))

end Under

end Raw

end ReasonProblem.Diagrams.Reflection
