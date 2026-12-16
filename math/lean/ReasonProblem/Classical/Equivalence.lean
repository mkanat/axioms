import ReasonProblem.Classical.Conclusion

/-! Recover the source proof from the ordinary negative translation
by deriving the conversions in the source calculus itself. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {V W : Type} {s t u v w : Kind} {d : Formula V u}
  {a : Formula V s} {b : Formula V t} {h : Formula V v} {c : Formula V w}

namespace PA

def through (p : PA a) (e : Book a b) : PA b := .apply (ofDirect e.deduce) p

def pair (p : PA a) (q : PA b) : PA (.both a b) :=
  .apply (.apply (.initial .pair) p) q

def chain (p : PA (.give a b)) (q : PA (.give b c)) : PA (.give a c) :=
  (p.pair q).through (.assumeThat (.applyTo (.right (.left .given))
    (.applyTo (.left (.left .given)) (.right .given))))

def product (p : PA (.give a b)) (q : PA (.give h c)) :
    PA (.give (.both a h) (.both b c)) :=
  (p.pair q).through (.assumeThat (.pair
    (.applyTo (.left (.left .given)) (.left (.right .given)))
    (.applyTo (.right (.left .given)) (.right (.right .given)))))

def sum (p : PA (.give a b)) (q : PA (.give h c)) :
    PA (.give (.either a h) (.either b c)) :=
  (p.pair q).through (.assumeThat (.casesOnEither (.right .given)
    (.first (.applyTo (.left (.left (.left .given))) (.right .given)))
    (.second (.applyTo (.right (.left (.left .given))) (.right .given)))))

def arrow (p : PA (.give b a)) (q : PA (.give h c)) :
    PA (.give (.give a h) (.give b c)) :=
  (p.pair q).through (.assumeThat (.assumeThat (.applyTo (.right (.left (.left .given)))
    (.applyTo (.right (.left .given)) (.applyTo (.left (.left (.left .given))) (.right .given))))))

def forAll {x : Formula (Option V) s} {y : Formula (Option V) t} (f : PA (.give x y)) :
    PA (.give (.all x) (.all y)) :=
  f.close.through (.assumeThat (.generalize (.applyTo
    (.fresh (p := .give x y) (.left .given)) (.fresh (p := x) (.right .given)))))

def someValue {x : Formula (Option V) s} {y : Formula (Option V) t} (f : PA (.give x y)) :
    PA (.give (.witness x) (.witness y)) := by
  apply PA.through f.close
  apply Book.assumeThat
  apply Book.openWitness (.right .given)
  apply Book.exhibit (.var none) (p := sub (Expr.under Expr.shift) y)
  rw [Claim.recover]
  exact .applyTo (.fresh (p := .give x y) (.left (.left .given))) (.right .given)

end PA

structure Agree (a : Formula V s) (b : Formula V t) where
  up : PA (.give a b)
  down : PA (.give b a)

def Agree.same (a : Formula V s) : Agree a a :=
  ⟨PA.ofDirect (Source.identity a),PA.ofDirect (Source.identity a)⟩

def Agree.wrap (p : Agree a b) : Agree a (twice .empty b) :=
  ⟨p.up.chain (PA.ofDirect (Book.deduce (h := b) (enter .empty .given))),
   (PA.remove b).chain p.down⟩

def corresponds : {V : Type} → {s : Kind} → (a : Formula V s) → Agree a (change .empty a)
  | _,_,.empty => (Agree.same .empty).wrap
  | _,_,.eq x y => (Agree.same (.eq x y)).wrap
  | _,_,.test i _ => Empty.elim i
  | _,_,.both p q =>
    let f := corresponds p
    let g := corresponds q
    Agree.wrap ⟨f.up.product g.up,f.down.product g.down⟩
  | _,_,.either p q =>
    let f := corresponds p
    let g := corresponds q
    Agree.wrap ⟨f.up.sum g.up,f.down.sum g.down⟩
  | _,_,.give p q =>
    let f := corresponds p
    let g := corresponds q
    ⟨f.down.arrow g.up,f.up.arrow g.down⟩
  | _,_,.all p =>
    let f := corresponds p
    ⟨f.up.forAll,f.down.forAll⟩
  | _,_,.witness p =>
    let f := corresponds p
    Agree.wrap ⟨f.up.someValue,f.down.someValue⟩

def returnProof (a : Formula V s) (d : Source (change .empty a)) : PA a :=
  .apply (corresponds a).down (.ofDirect d)

theorem iff_negative (a : Formula V s) :
    Nonempty (PA a) ↔ Nonempty (Source (change .empty a)) :=
  ⟨fun ⟨p⟩ => ⟨p.negative⟩,fun ⟨d⟩ => ⟨returnProof a d⟩⟩

end ReasonProblem.Written.ClassicalProof
