import ReasonProblem.Classical.Negative

/-! The tests below are derived proofs in the constructive arithmetic
calculus. No decision rule for arithmetic sentences is used. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {V W : Type} {s t u v w : Kind} {d : Formula V u}
  {a : Formula V s} {b : Formula V t} {h : Formula V v} {c : Formula V w}

def split (a : Formula V s) := either a (deny a)
abbrev Decides (a : Formula V s) := Book yes (split a)

def splitUnder (p : Decides a) (h : Formula V v) : Book h (split a) :=
  .thenShow (.same .base) p

def along (p : Decides a) (f : Book (.both h a) b) (g : Book (.both h (deny a)) b) :
    Book h b :=
  .casesOnEither (splitUnder p h) f g

def Decides.up {x y : Expr V} (p : Book h (split (.eq x y))) :
    Book h (split (.eq (.step x) (.step y))) :=
  .casesOnEither p (.first (.stepEq (.right .given)))
    (.second (.assumeThat (.applyTo (.right (.left .given)) (.cancel (.right .given)))))

open Examples

def equality : Book h (.all (.all (split (.eq y x)))) := by
  apply Book.induct
  · apply Book.induct
    · exact .first (.same .base)
    exact .second (.assumeThat (.apart (.reverseEq (.right .given))))
  apply Book.induct
  · exact .second (.assumeThat (.apart (.right .given)))
  apply Decides.up
  exact .specialize x (p := split (.eq (.var (some (some none))) x)) (.right (.left .given))

def equal (a b : Expr V) : Decides (.eq a b) := by
  let p : Formula (Option V) (.choice .unit (.give .unit .unit)) :=
    split (.eq (a.sub Expr.shift) x)
  have f : Book (yes (R := Closed) (V := V)) (.all p) :=
    .specialize a (p := .all (split (.eq y x))) equality
  have e := Book.specialize b (p := p) f
  change Book yes (split (.eq (Expr.sub (Expr.plug b) (a.sub Expr.shift)) b)) at e
  rw [Expr.plug_shift] at e
  exact e

def Decides.conjunction (p : Decides a) (q : Decides b) : Decides (.both a b) :=
  along p (along q
    (.first (.pair (.right (.left .given)) (.right .given)))
    (.second (.assumeThat (.applyTo (.right (.left .given)) (.right (.right .given))))))
    (.second (.assumeThat (.applyTo (.right (.left .given)) (.left (.right .given)))))

def Decides.disjunction (p : Decides a) (q : Decides b) : Decides (.either a b) :=
  along p (.first (.first (.right .given))) (along q (.first (.second (.right .given)))
    (.second (.assumeThat (.casesOnEither (.right .given)
      (.applyTo (.right (.left (.left (.left .given)))) (.right .given))
      (.applyTo (.right (.left (.left .given))) (.right .given))))))

def Decides.implication (p : Decides a) (q : Decides b) : Decides (.give a b) :=
  along p (along q (.first (.assumeThat (.right (.left .given))))
    (.second (.assumeThat (.applyTo (.right (.left .given))
      (.applyTo (.right .given) (.right (.left (.left .given))))))))
    (.first (.assumeThat (.impossible (.applyTo (.right (.left .given)) (.right .given)))))

inductive Elementary : {t : Kind} → Formula V t → Type 1 where
  | empty : Elementary .empty
  | eq (x y : Expr V) : Elementary (.eq x y)
  | both : Elementary l → Elementary r → Elementary (.both l r)
  | either : Elementary l → Elementary r → Elementary (.either l r)
  | give : Elementary l → Elementary r → Elementary (.give l r)

def Elementary.decides : {s : Kind} → {p : Formula V s} → Elementary p → Decides p
  | _,_,.empty => .second (.assumeThat (.right .given))
  | _,_,.eq x y => equal x y
  | _,_,.both p q => Decides.conjunction p.decides q.decides
  | _,_,.either p q => Decides.disjunction p.decides q.decides
  | _,_,.give p q => Decides.implication p.decides q.decides

end ReasonProblem.Written.ClassicalProof
