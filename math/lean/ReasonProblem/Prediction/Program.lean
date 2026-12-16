import ReasonProblem.Prediction.Sign
import ReasonProblem.Logic.Execution

/-! Three inputs, one output. Zero means forbidden. Otherwise
one means no and two means yes. All three inputs are read before
any comparison is made. A rejected spelling is never used to form
the participant it attempts to describe. -/
namespace ReasonProblem.Prediction
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Written Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open ReasonSpace Rewriting
open Write (ThreeOf)

def codeFor (ok answer : Bool) : Count :=
  if ok then (if answer then next (next zero) else next zero) else zero

def classify (p x y : Row) := codeFor (permit p x y) (forecast p x y)

def verdict : Makes (ThreeOf Record)
    (fun u => classify (fromRecord u.1) (fromRecord u.2.1) (fromRecord u.2.2)) :=
  let a := Write.read.after (previous Record (.both Record Record))
  let b := Write.read.after ((previous Record Record).after (last Record _))
  let c := Write.read.after ((last Record Record).after (last Record _))
  conditional (Write.canAsk a b c)
    (conditional (Write.predict a b c) (value _ (next (next zero))) (value _ (next zero)))
    (value _ zero)

abbrev Input := ThreeOf .num

def examine (i : Value Input) :=
  classify (fromRecord (traverse.readAt i.1))
    (fromRecord (traverse.readAt i.2.1)) (fromRecord (traverse.readAt i.2.2))

def reader (p : Gives .num Record traverse.readAt) : Makes Input examine :=
  let a := p.after (previous .num Duo)
  let b := p.after ((previous .num .num).after (last .num Duo))
  let c := p.after ((last .num .num).after (last .num Duo))
  let v := verdict.after (a.withOther (b.withOther c))
  v

def predict := reader traverse.program
def input (p x y : Word) : Data Input :=
  .both (.num (number p)) (.both (.num (number x)) (.num (number y)))
def resultOf (p x y : Word) := codeFor (ask p x y) (forecast (info p) (info x) (info y))

theorem answers (p x y : Word) : eval predict.code (number p,number x,number y) = resultOf p x y := by
  apply (predict.ok _).trans
  change classify (fromRecord (traverse.readAt (number p))) (fromRecord (traverse.readAt (number x)))
    (fromRecord (traverse.readAt (number y))) = _
  rw [calculated,calculated,calculated,recorded,recorded,recorded,classify,check_question]
  rfl

theorem covers (i j k : Count) :
    ∃ p x y, (number p,number x,number y) = (i,j,k) ∧ eval predict.code (i,j,k) = resultOf p x y := by
  obtain ⟨p,rfl⟩ := every_input i
  obtain ⟨x,rfl⟩ := every_input j
  obtain ⟨y,rfl⟩ := every_input k
  exact ⟨p,x,y,rfl,answers _ _ _⟩

theorem denied (p x y : Word) : resultOf p x y = zero ↔ ¬Permitted p x y := by
  apply Iff.trans _ (not_congr (allowed_iff p x y))
  change codeFor (ask p x y) (forecast (info p) (info x) (info y)) = zero ↔ ¬ask p x y = true
  cases ask p x y with
  | false => exact ⟨fun _ => Bool.false_ne_true,fun _ => rfl⟩
  | true =>
    cases forecast (info p) (info x) (info y) <;>
      exact ⟨fun h => (no_zero _ h).elim,fun h => (h rfl).elim⟩

theorem execution (p x y : Word) {d : Data .num} (r : Run predict.code (input p x y) d) :
    d = .num (resultOf p x y) := by
  have h := (correct r).symm.trans (answers p x y)
  have e : d = .num (content d) := (supplies d).down
  exact e.trans (congrArg Data.num h)

theorem finished (p x y : Word) :
    (run predict.code (input p x y)).1 = .num (resultOf p x y) :=
  execution p x y (run predict.code (input p x y)).2

end ReasonProblem.Prediction
