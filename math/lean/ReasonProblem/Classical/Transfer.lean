import ReasonProblem.Classical.Stability

/-! Translate an arbitrary proof with its assumption. Witness
elimination and induction move the chosen conclusion past one binder. -/
namespace ReasonProblem.Written.ClassicalProof
open Claim Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {V W : Type} {s t u v w : Kind} {d : Formula V u}
  {a : Formula V s} {b : Formula V t} {h : Formula V v} {c : Formula V w}

def changeBoth (d : Formula V u) {f : Formula V w}
    (p : Book (change d (.both a b)) f) : Book (.both (change d a) (change d b)) f :=
  .thenShow (enter d .given) p

def branchArm (p : Book (.both h a) c) (b : Formula V t) :
    Book (.both (.both h b) a) c :=
  .thenShow (.pair (.left (.left .given)) (.right .given)) p

def casesProved (e : Book h (twice d (.either a b))) (l : Book (.both h a) c)
    (r : Book (.both h b) c) (ok : Stable d c) : Book h c :=
  bindTwice e (.casesOnEither (.right .given) (branchArm l _) (branchArm r _)) ok

def openProved {p : Formula (Option V) s} (e : Book h (twice d (.witness p)))
    (f : Book (.both (weaken h) p) (weaken c)) (ok : Stable d c) : Book h c :=
  bindTwice e (.openWitness (.right .given) (branchArm f _)) ok

def exchange {x y : Expr V} {p : Formula (Option V) s}
    (e : Book h (twice d (.eq x y))) (f : Book h (change d (put p x))) :
    Book h (change d (put p y)) := by
  apply bindTwice e _ (stable d _)
  rw [← instance_at]
  apply Book.replace (change d.weaken p) (.right .given)
  rw [instance_at]
  exact .thenShow (.left .given) f

def transfer : {V : Type} → {u s t : Kind} → (d : Formula V u) →
    {h : Formula V s} → {a : Formula V t} → Book h a →
      Book (change d h) (change d a)
  | _,_,_,_,_,_,_,.given => .given
  | _,_,_,_,d,_,_,.thenShow e f => .thenShow (transfer d e) (transfer d f)
  | _,_,_,_,d,_,a,.impossible e => fromAnswer a (recoverAnswer (transfer d e))
  | _,_,_,_,d,_,_,.pair e f => enter d (.pair (transfer d e) (transfer d f))
  | _,_,_,_,d,_,a,.left e => .thenShow (push (.left .given) (transfer d e)) (stable d a)
  | _,_,_,_,d,_,a,.right e => .thenShow (push (.right .given) (transfer d e)) (stable d a)
  | _,_,_,_,d,_,_,.first e => enter d (.first (transfer d e))
  | _,_,_,_,d,_,_,.second e => enter d (.second (transfer d e))
  | _,_,_,_,d,_,a,.casesOnEither e l r =>
    casesProved (transfer d e) (changeBoth d (transfer d l)) (changeBoth d (transfer d r))
      (stable d a)
  | _,_,_,_,d,_,_,.assumeThat e => .assumeThat (changeBoth d (transfer d e))
  | _,_,_,_,d,_,_,.applyTo e f => .applyTo (transfer d e) (transfer d f)
  | _,_,_,_,d,h,_,.generalize e => by
    apply Book.generalize
    rw [later]
    exact transfer d.weaken e
  | _,_,_,_,d,_,_,.specialize x e => instance_at d _ x ▸ Book.specialize x (transfer d e)
  | _,_,_,_,d,_,_,.exhibit x e => enter d (.exhibit x ((instance_at d _ x).symm ▸ transfer d e))
  | _,_,_,_,d,h,c,.openWitness e f => by
    refine openProved (transfer d e) ?_ (stable d c)
    rw [later,later]
    exact changeBoth d.weaken (transfer d.weaken f)
  | _,_,_,_,d,_,_,.same x => enter d (.same x)
  | _,_,_,_,d,_,_,.replace p e f => exchange (p := p) (transfer d e) (transfer d f)
  | _,_,_,_,d,_,_,.compute e => enter d (.compute e)
  | _,_,_,_,d,_,_,.apart e => push (.apart .given) (transfer d e)
  | _,_,_,_,d,_,_,.cancel e => push (.cancel .given) (transfer d e)
  | _,_,_,_,d,_,_,.induct z f => by
    apply Book.induct
    · rw [instance_at]
      exact transfer d z
    rw [later,at_next]
    exact changeBoth d.weaken (transfer d.weaken f)

end ReasonProblem.Written.ClassicalProof
