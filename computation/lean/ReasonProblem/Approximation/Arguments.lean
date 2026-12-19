import ReasonProblem.Approximation.Parameters
import ReasonProblem.Rules.Repair

/-! Accept any pair of typed instructions. Optimize on *all* written
arguments after correction. The original task is recovered exactly on
its stated domain. -/
namespace ReasonProblem.Measure.Repair
open Current Arithmetic Quantity CollectionOrderSyntax CollectionRatioSyntax Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open MeasureNotation Optimize BinaryRule

theorem identical {x y : Name} (e : ∀ i, x.reply i = y.reply i) : x ≃ₘ y := by
  constructor
  · intro i j
    unfold Name.lo
    rw [e i]
    exact y.overlap _ _
  intro i j
  unfold Name.hi
  rw [e j]
  exact y.overlap _ _

abbrev Pattern := Code .num .num
def argument (p : Pattern) : Argument := ⟨(asPattern p).code,binary p⟩

theorem reports (q : Code Request Report) (a : Argument) (i : Count) :
    eval q (i,eval (argument a.code).code) = eval q (i,eval a.code) :=
  congrArg₂ Prod.mk
    (congrArg₂ Prod.mk
      (same_run (.thenDo q (.thenDo .left .left)) a.code a.binary i)
      (same_run (.thenDo q (.thenDo .left .right)) a.code a.binary i))
    (congrArg₂ Prod.mk
      (same_run (.thenDo q (.thenDo .right .left)) a.code a.binary i)
      (same_run (.thenDo q (.thenDo .right .right)) a.code a.binary i))

theorem recovers (u : Family) (a : Argument) (i : Count) :
    (u.atRule (argument a.code)).reply i = (u.atRule a).reply i :=
  congrArg band (reports u.code a i)

variable (q : Code Request Report)
def valueAt (p : Pattern) := (family q).atRule (argument p)

theorem unchanged_at (u : Family) (a : Argument) (i : Count) :
    (valueAt u.code a.code).output i = (u.atRule a).reply i :=
  (every_family u _ i).trans (recovers u a i)

theorem maximum_bound : Least (valueAt q) (family q).sup := by
  refine ⟨fun p => (family q).least.1 _,?_⟩
  intro u h
  apply (family q).least.2
  intro a
  exact (identical (recovers (family q) a)).2.chain (h a.code)

theorem within_requested (n : Count) :
    let a := content (run (family q).trial.maximize.code (.num n)).1
    ∀ p, (valueAt q p).Within (valueAt q (rowCode a)) (Ratio.eps n) := by
  let u := family q
  let a := content (run u.trial.maximize.code (.num n)).1
  intro _ p
  exact Name.Le.chain (u.attained_at_precision n (argument p))
    (Name.Le.add (identical (recovers u (finiteRow a))).2 (Name.refl _))

end ReasonProblem.Measure.Repair
