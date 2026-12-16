import ReasonProblem.Questions.Transform

/-! A second presentation for checking proofs. Every initial
line is derived in the two-sorted deduction system. The only
additional rule for the classical system is marked explicitly. -/
namespace ReasonProblem.Questions
open Current Arithmetic Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Form

inductive Line (m : Mode) {V W : Type} : Form V W → Type 1 where
  | retain : Line m (.give a (.give b a))
  | distribute : Line m (.give (.give a (.give b c)) (.give (.give a b) (.give a c)))
  | pair : Line m (.give a (.give b (.both a b)))
  | left : Line m (.give (.both a b) a)
  | right : Line m (.give (.both a b) b)
  | first : Line m (.give a (.either a b))
  | second : Line m (.give b (.either a b))
  | cases : Line m (.give (.give a c) (.give (.give b c) (.give (.either a b) c)))
  | falsehood : Line m (.give .empty a)
  | universal (p : Form (Option V) W) (x : Expr V) : Line m (.give (.all p) (p.put x))
  | existential (p : Form (Option V) W) (x : Expr V) : Line m (.give (p.put x) (.witness p))
  | distributeAll (a : Form V W) (p : Form (Option V) W) :
      Line m (.give (.all (.give a.weaken p)) (.give a (.all p)))
  | discharge (p : Form (Option V) W) (b : Form V W) :
      Line m (.give (.all (.give p b.weaken)) (.give (.witness p) b))
  | each (p : Form V (Option W)) (j : W) : Line m (.give (.every p) (p.supply j))
  | proposed (p : Form V (Option W)) (j : W) : Line m (.give (p.supply j) (.someQ p))
  | distributeEvery (a : Form V W) (p : Form V (Option W)) :
      Line m (.give (.every (.give a.raise p)) (.give a (.every p)))
  | release (p : Form V (Option W)) (b : Form V W) :
      Line m (.give (.every (.give p b.raise)) (.give (.someQ p) b))
  | refl (x : Expr V) : Line m (.eq x x)
  | replace (p : Form (Option V) W) (x y : Expr V) :
      Line m (.give (.eq x y) (.give (p.put x) (p.put y)))
  | equation : Equation x y → Line m (.eq x y)
  | separate : Line m (.give (.eq (.step x) .base) .empty)
  | injective : Line m (.give (.eq (.step x) (.step y)) (.eq x y))
  | induction (p : Form (Option V) W) :
      Line m (.give (.both (p.put .base) (.all (.give p p.following))) (.all p))
  | comprehension (a : Form (Option V) W) : a.numerical → Line m a.comprehension
  | classical (a : Form V W) : m = .translated → Line m (.give a.deny.deny a)

inductive Argument (m : Mode) : {V W : Type} → Form V W → Type 1 where
  | start : Line m a → Argument m a
  | use : Argument m (.give a b) → Argument m a → Argument m b
  | close : Argument m p → Argument m (.all p)
  | bindQuestion : Argument m p → Argument m (.every p)

variable {m : Mode} {V W : Type} {h a b c : Form V W}

def Line.derive : Line m a → Proof m h a
  | .retain => .assumeThat (.assumeThat (.right (.left .given)))
  | .distribute => .assumeThat (.assumeThat (.assumeThat
      (.applyTo (.applyTo (.right (.left (.left .given))) (.right .given))
        (.applyTo (.right (.left .given)) (.right .given)))))
  | .pair => .assumeThat (.assumeThat (.pair (.right (.left .given)) (.right .given)))
  | .left => .assumeThat (.left (.right .given))
  | .right => .assumeThat (.right (.right .given))
  | .first => .assumeThat (.first (.right .given))
  | .second => .assumeThat (.second (.right .given))
  | .cases => .assumeThat (.assumeThat (.assumeThat
      (.divide (.right .given)
        (.applyTo (.right (.left (.left (.left .given)))) (.right .given))
        (.applyTo (.right (.left (.left .given))) (.right .given)))))
  | .falsehood => .assumeThat (.impossible (.right .given))
  | .universal p x => .assumeThat (.specialize x (p := p) (.right .given))
  | .existential p x => .assumeThat (.exhibit x (p := p) (.right .given))
  | .distributeAll a p => .assumeThat (.assumeThat (.generalize
      (.applyTo (.fresh (p := .give a.weaken p) (.right (.left .given))) (.right .given))))
  | .discharge p b => .assumeThat (.assumeThat
      (.openWitness (.right .given)
        (.applyTo (.fresh (p := .give p b.weaken) (.right (.left (.left .given))))
          (.right .given))))
  | .each p j => .assumeThat (.ask j (p := p) (.right .given))
  | .proposed p j => .assumeThat (.propose j (p := p) (.right .given))
  | .distributeEvery a p => .assumeThat (.assumeThat (.arbitrary
      (.applyTo (.freshQ (p := .give a.raise p) (.right (.left .given))) (.right .given))))
  | .release p b => .assumeThat (.assumeThat
      (.openQuestion (.right .given)
        (.applyTo (.freshQ (p := .give p b.raise) (.right (.left (.left .given))))
          (.right .given))))
  | .refl x => .same x
  | .replace p _ _ => .assumeThat (.assumeThat
      (.replace p (.right (.left .given)) (.right .given)))
  | .equation e => .compute e
  | .separate => .assumeThat (.apart (.right .given))
  | .injective => .assumeThat (.cancel (.right .given))
  | .induction p => .assumeThat (.induct (.left (.right .given))
      (.applyTo (.fresh (p := .give p p.following) (.right (.right (.left .given))))
        (.right .given)))
  | .comprehension a e => .comprehend a e
  | .classical _ g => .assumeThat (.remove g (.right .given))

def Argument.proof : {V W : Type} → {a : Form V W} → Argument m a → {h : Form V W} → Proof m h a
  | _,_,_,.start a,_ => a.derive
  | _,_,_,.use f a,_ => .applyTo f.proof a.proof
  | _,_,_,.close p,_ => .generalize p.proof
  | _,_,_,.bindQuestion p,_ => .arbitrary p.proof

namespace Argument

def hold (d : Argument m a) : Argument m (give h a) := .use (.start .retain) d

def identity (a : Form V W) : Argument m (give a a) :=
  .use (.use (.start .distribute)
    (show Argument m (.give a (.give (.give a a) a)) from .start .retain)) (.start .retain)

def under (f : Argument m (give h (give a b))) (x : Argument m (give h a)) :
    Argument m (give h b) :=
  .use (.use (.start .distribute) f) x

def combine (f : Argument m (give a b)) (x : Argument m (give h a)) :
    Argument m (give h b) := under f.hold x

def gather (x : Argument m (give h a)) (y : Argument m (give h b)) :
    Argument m (give h (.both a b)) := under (combine (.start .pair) x) y

def bothUnder (f : Argument m (give h (give a (give b c))))
    (x : Argument m (give h (give a b))) : Argument m (give h (give a c)) :=
  under (combine (.start .distribute) f) x

def curry (f : Argument m (give (.both h a) b)) : Argument m (give h (give a b)) :=
  bothUnder f.hold.hold
    (bothUnder (bothUnder (.hold (.hold (.start .pair))) (.start .retain))
      (.hold (identity a)))

def allIn {p : Form (Option V) W} (d : Argument m (give h.weaken p)) :
    Argument m (give h (.all p)) :=
  .use (.start (.distributeAll _ _)) (.close d)

def everyIn {p : Form V (Option W)} (d : Argument m (give h.raise p)) :
    Argument m (give h (.every p)) :=
  .use (.start (.distributeEvery _ _)) (.bindQuestion d)

end Argument

open Argument

def Proof.deduce : {V W : Type} → {h : Form V W} → {a : Form V W} →
    Proof m h a → Argument m (give h a)
  | _,_,_,_,.given => Argument.identity _
  | _,_,_,_,.pass p q => combine q.deduce p.deduce
  | _,_,_,_,.impossible p => combine (.start .falsehood) p.deduce
  | _,_,_,_,.pair p q => gather p.deduce q.deduce
  | _,_,_,_,.left p => combine (.start .left) p.deduce
  | _,_,_,_,.right p => combine (.start .right) p.deduce
  | _,_,_,_,.first p => combine (.start .first) p.deduce
  | _,_,_,_,.second p => combine (.start .second) p.deduce
  | _,_,_,_,.divide p l r =>
    under (under (combine (.start .cases) (curry l.deduce)) (curry r.deduce)) p.deduce
  | _,_,_,_,.assumeThat p => curry p.deduce
  | _,_,_,_,.applyTo p q => under p.deduce q.deduce
  | _,_,_,_,.generalize p => allIn p.deduce
  | _,_,_,_,.specialize x p => combine (.start (.universal _ x)) p.deduce
  | _,_,_,_,.exhibit x p => combine (.start (.existential _ x)) p.deduce
  | _,_,_,_,.openWitness a f =>
    under (combine (.start (.discharge _ _)) (allIn (curry f.deduce))) a.deduce
  | _,_,_,_,.arbitrary p => everyIn p.deduce
  | _,_,_,_,.ask j p => combine (.start (.each _ j)) p.deduce
  | _,_,_,_,.propose j p => combine (.start (.proposed _ j)) p.deduce
  | _,_,_,_,.openQuestion a f =>
    under (combine (.start (.release _ _)) (everyIn (curry f.deduce))) a.deduce
  | _,_,_,_,.same x => .hold (.start (.refl x))
  | _,_,_,_,.replace p e a =>
    under (combine (.start (.replace p _ _)) e.deduce) a.deduce
  | _,_,_,_,.compute e => .hold (.start (.equation e))
  | _,_,_,_,.apart a => combine (.start .separate) a.deduce
  | _,_,_,_,.cancel a => combine (.start .injective) a.deduce
  | _,_,_,_,.induct z f =>
    combine (.start (.induction _)) (gather z.deduce (allIn (curry f.deduce)))
  | _,_,_,_,.comprehend a e => .hold (.start (.comprehension a e))
  | _,_,_,_,.remove e p => combine (.start (.classical _ e)) p.deduce

def Proof.discharge (d : Proof m .yes a) : Argument m a :=
  .use d.deduce (.start (.refl .base))

theorem same_theorems (m : Mode) (a : Form V W) :
    Nonempty (Proof m .yes a) ↔ Nonempty (Argument m a) :=
  ⟨fun ⟨d⟩ => ⟨d.discharge⟩,fun ⟨d⟩ => ⟨d.proof⟩⟩

end ReasonProblem.Questions
