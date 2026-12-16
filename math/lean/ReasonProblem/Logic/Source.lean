import ReasonProblem.Logic.Substitution

/-! The comparison language is a Hilbert presentation, written with
the same scoped roles. These constructors describe the proofs to be
translated. They are not new premises of the Observer's calculus. -/
namespace ReasonProblem.Written
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false

/-- A formula serving as an initial line of a conventional source proof. -/
inductive Initial {R : Kind → Type} {V : Type} :
    {s : Kind} → Claim R V s → Type 1 where
  | retain : Initial (.give a (.give b a))
  | distribute : Initial (.give (.give a (.give b c)) (.give (.give a b) (.give a c)))
  | pair : Initial (.give a (.give b (.both a b)))
  | left : Initial (.give (.both a b) a)
  | right : Initial (.give (.both a b) b)
  | first : Initial (.give a (.either a b))
  | second : Initial (.give b (.either a b))
  | cases : Initial (.give (.give a c) (.give (.give b c) (.give (.either a b) c)))
  | falsehood : Initial (.give .empty a)
  | universal (p : Claim R (Option V) s) (x : Expr V) : Initial (.give (.all p) (put p x))
  | existential (p : Claim R (Option V) s) (x : Expr V) : Initial (.give (put p x) (.witness p))
  | distributeAll : Initial (.give (.all (.give (weaken a) p)) (.give a (.all p)))
  | discharge : Initial (.give (.all (.give p (weaken b))) (.give (.witness p) b))
  | refl (x : Expr V) : Initial (.eq x x)
  | replace (p : Claim R (Option V) s) (x y : Expr V) :
      Initial (.give (.eq x y) (.give (put p x) (put p y)))
  | equation : Equation x y → Initial (.eq x y)
  | separate : Initial (.give (.eq (.step x) .base) .empty)
  | injective : Initial (.give (.eq (.step x) (.step y)) (.eq x y))
  | induction (p : Claim R (Option V) s) :
      Initial (.give (.both (put p .base) (.all (.give p (following p)))) (.all p))

/-- Proofs by generalization and detachment. -/
inductive Source {R : Kind → Type} : {V : Type} → {s : Kind} → Claim R V s → Type 1 where
  | start : Initial p → Source p
  | use : Source (.give p q) → Source p → Source q
  | close : Source p → Source (.all p)

variable {V : Type} {R : Kind → Type} {s t : Kind} {h : Claim R V s}

def Book.fresh {h : Claim R (Option V) s} {p : Claim R (Option V) t} (d : Book h (weaken (all p))) :
    Book h p :=
  recover p ▸ Book.specialize (.var none) (p := sub (Expr.under Expr.shift) p) d

end ReasonProblem.Written

namespace ReasonProblem.Written
open Claim Script
variable {V : Type} {R : Kind → Type} {s t : Kind} {h : Claim R V s}

def Initial.derive {p : Claim R V t} (d : Initial p) : Book h p :=
  match d with
  | .retain => .assumeThat (.assumeThat (.right (.left .given)))
  | .distribute => .assumeThat (.assumeThat (.assumeThat
      (.applyTo
        (.applyTo (.right (.left (.left .given))) (.right .given))
        (.applyTo (.right (.left .given)) (.right .given)))))
  | .pair => .assumeThat (.assumeThat (.pair (.right (.left .given)) (.right .given)))
  | .left => .assumeThat (.left (.right .given))
  | .right => .assumeThat (.right (.right .given))
  | .first => .assumeThat (.first (.right .given))
  | .second => .assumeThat (.second (.right .given))
  | .cases => .assumeThat (.assumeThat (.assumeThat
      (.casesOnEither (.right .given)
        (.applyTo (.right (.left (.left (.left .given)))) (.right .given))
        (.applyTo (.right (.left (.left .given))) (.right .given)))))
  | .falsehood => .assumeThat (.impossible (.right .given))
  | .universal p x => .assumeThat (.specialize x (p := p) (.right .given))
  | .existential p x => .assumeThat (.exhibit x (p := p) (.right .given))
  | @Initial.distributeAll _ _ _ a _ p => .assumeThat (.assumeThat (.generalize
      (.applyTo (.fresh (p := .give (weaken a) p) (.right (.left .given))) (.right .given))))
  | @Initial.discharge _ _ _ p _ b => .assumeThat (.assumeThat
      (.openWitness (.right .given)
        (.applyTo (.fresh (p := .give p (weaken b)) (.right (.left (.left .given))))
          (.right .given))))
  | .refl x => .same x
  | .replace p _ _ => .assumeThat (.assumeThat
      (.replace p (.right (.left .given)) (.right .given)))
  | .equation e => .compute e
  | .separate => .assumeThat (.apart (.right .given))
  | .injective => .assumeThat (.cancel (.right .given))
  | .induction p => .assumeThat (.induct (.left (.right .given))
      (.applyTo (.fresh (p := .give p (following p)) (.right (.right (.left .given))))
        (.right .given)))

def Source.toBook : {V : Type} → {t : Kind} → {p : Claim R V t} → Source p →
    {s : Kind} → {h : Claim R V s} → Book h p
  | _,_,_,.start a,_,_ => a.derive
  | _,_,_,.use f a,_,_ => .applyTo f.toBook a.toBook
  | _,_,_,.close p,_,_ => .generalize p.toBook

theorem translated_derivation {p : Claim R V t} :
    Nonempty (Source p) → Nonempty (Book h p) := fun ⟨d⟩ => ⟨d.toBook⟩

end ReasonProblem.Written

namespace ReasonProblem.Written
open Claim Script
variable {V : Type} {R : Kind → Type} {s t u v : Kind}
    {h : Claim R V s} {a : Claim R V t} {b : Claim R V u} {c : Claim R V v}

namespace Source

def hold (d : Source a) : Source (give h a) := .use (.start .retain) d

def identity (a : Claim R V t) : Source (give a a) :=
  .use (.use (.start .distribute)
    (show Source (.give a (.give (.give a a) a)) from .start .retain)) (.start .retain)

def under (f : Source (give h (give a b))) (x : Source (give h a)) :
    Source (give h b) :=
  .use (.use (.start .distribute) f) x

def combine (f : Source (give a b)) (x : Source (give h a)) :
    Source (give h b) := under f.hold x

def gather (x : Source (give h a)) (y : Source (give h b)) :
    Source (give h (.both a b)) := under (combine (.start .pair) x) y

def bothUnder (f : Source (give h (give a (give b c))))
    (x : Source (give h (give a b))) : Source (give h (give a c)) :=
  under (combine (.start .distribute) f) x

def curry (f : Source (give (.both h a) b)) : Source (give h (give a b)) :=
  bothUnder f.hold.hold
    (bothUnder (bothUnder (.hold (.hold (.start .pair))) (.start .retain))
      (.hold (identity a)))

def allIn {p : Claim R (Option V) u} (d : Source (give h.weaken p)) :
    Source (give h (.all p)) :=
  .use (.start .distributeAll) (.close d)

end Source

open Source

def Book.deduce : {V : Type} → {s t : Kind} → {h : Claim R V s} → {a : Claim R V t} →
    Book h a → Source (give h a)
  | _,_,_,_,_,.given => Source.identity _
  | _,_,_,_,_,.thenShow p q => combine q.deduce p.deduce
  | _,_,_,_,_,.impossible p => combine (.start .falsehood) p.deduce
  | _,_,_,_,_,.pair p q => gather p.deduce q.deduce
  | _,_,_,_,_,.left p => combine (.start .left) p.deduce
  | _,_,_,_,_,.right p => combine (.start .right) p.deduce
  | _,_,_,_,_,.first p => combine (.start .first) p.deduce
  | _,_,_,_,_,.second p => combine (.start .second) p.deduce
  | _,_,_,_,_,.casesOnEither p l r =>
    under (under (combine (.start .cases) (curry l.deduce)) (curry r.deduce)) p.deduce
  | _,_,_,_,_,.assumeThat p => curry p.deduce
  | _,_,_,_,_,.applyTo p q => under p.deduce q.deduce
  | _,_,_,_,_,.generalize p => allIn p.deduce
  | _,_,_,_,_,.specialize x p => combine (.start (.universal _ x)) p.deduce
  | _,_,_,_,_,.exhibit x p => combine (.start (.existential _ x)) p.deduce
  | _,_,_,_,_,.openWitness a f =>
    under (combine (.start .discharge) (allIn (curry f.deduce))) a.deduce
  | _,_,_,_,_,.same x => .hold (.start (.refl x))
  | _,_,_,_,_,.replace p e a =>
    under (combine (.start (.replace p _ _)) e.deduce) a.deduce
  | _,_,_,_,_,.compute e => .hold (.start (.equation e))
  | _,_,_,_,_,.apart a => combine (.start .separate) a.deduce
  | _,_,_,_,_,.cancel a => combine (.start .injective) a.deduce
  | _,_,_,_,_,.induct z f =>
    combine (.start (.induction _)) (gather z.deduce (allIn (curry f.deduce)))

def Book.discharge (d : Book (R := R) (V := V) yes a) : Source a :=
  .use d.deduce (.start (.refl .base))

theorem same_theorems (p : Claim R V t) :
    Nonempty (Book yes p) ↔ Nonempty (Source p) :=
  ⟨fun ⟨d⟩ => ⟨d.discharge⟩,fun ⟨d⟩ => ⟨d.toBook⟩⟩

end ReasonProblem.Written
