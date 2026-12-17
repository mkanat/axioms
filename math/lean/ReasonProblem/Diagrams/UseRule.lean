import ReasonProblem.Diagrams.FormulaProofs

/-! Derivations with a rule predicate as a temporary assumption. Supplying a
variable to a rule is a universal specialization inside the smaller book. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

variable {N V M W : Type}

theorem writtenPattern {f : N → M} {n : N → Sign} {m : M → Sign}
    (h : ∀ i, m (f i) = n i) (p : Pattern N) :
    (p.change f).write m = p.write n := by
  induction p with
  | var i => exact congrArg letter (h i)
  | lit _ => exact rfl
  | pair _ _ l r => exact congrArg₂ combine l r

theorem writtenRules {f : N → M} {n : N → Sign} {m : M → Sign}
    {v : V → Sign} {w : W → Sign} {i : V} {j : W}
    (h : ∀ u, m (f u) = n u) (k : w j = v i) (r : Rules N) :
    ((r.change f).say j).write m w = (r.say i).write n v := by
  induction r generalizing M with
  | mark p => exact congrArg₂ bit k (writtenPattern h p)
  | given p _ g => exact congrArg₂ arrow (congrArg₂ bit k (writtenPattern h p)) (g h)
  | both _ _ l r => exact congrArg₂ both (l h) (r h)
  | every _ g =>
    apply congrArg allN
    apply g
    rintro (_|u)
    · rfl
    exact congrArg after (h u)

def code (r : Rules N) (n : N → Sign) (i : Sign) :=
  (r.say (none : Option Empty)).write n (fun _ => i)

def closedCode (r : Book) (i : Sign) := code r Empty.elim i
def accepted (r : Book) (t : Sign) := allP (arrow (closedCode r tip) (bit tip t))

theorem permittedCode (n : N → Sign) (v : V → Sign) (t : Pattern N) :
    (Space.permitted t).write n v = accepted Space.grammar (t.write n) :=
  congrArg allP (congrArg (fun c => arrow c (bit tip (t.write n)))
    (writtenRules (fun i => i.elim) rfl Space.grammar))

namespace Check
variable {s z i j t : Sign}

theorem sameTest (r : Book) (s : Sign) (h : LookupP z i j) :
    Change s z (closedCode r i) (closedCode r j) :=
  formula (r.say (none : Option Empty)) (fun a => a.elim) (fun _ => h)

theorem sameTested (r : Book) (z : Sign) (h : MapTerm s t t) :
    Change s z (accepted r t) (accepted r t) :=
  allPAt (impliesAt (sameTest r _ (underP z)) (bitAt (underP z) h))

end Check

namespace Under
variable {c t i : Sign} {r : Book}

theorem instantiate {p : Rules (Option N)} (n : N → Sign) (x : Sign)
    (h : Under c (code (.every p) n i)) : Under c (code p (place n x) i) :=
  h.specializeN (Check.formula (p.say (none : Option Empty)) (Check.readN n x)
    (Check.fixedP (fun _ => i)))

theorem openTest (h : Under c (accepted r t)) (i : Sign) (m : MapTerm keep t t)
    (k : Under c (closedCode r i)) : Under c (bit i t) :=
  mp (h.specializeP (Check.impliesAt (Check.sameTest r _ (Check.frontP i))
    (Check.bitAt (Check.frontP i) m))) k

end Under

end Raw

end ReasonProblem.Diagrams.Reflection
