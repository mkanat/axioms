import ReasonProblem.Possibility.Reader

/-! Finite construction. Only one answer is needed to choose a side.
Trimming both ends of that side uses pairings alone. The list is
an account of the comparisons, never an input to the computation. -/
namespace ReasonProblem.Freedom.Read
open ReasonSpace Possibility Reader
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
variable {J K : Type}

def Uses (a b : J) : Term J → Prop
  | .point i => i = a ∨ i = b
  | .joint x y => Uses a b x ∧ Uses a b y

def keep (w : PairOf J) (b : Bool) := (side w b).inner Term.joint

def walk (ask : Term J → Bool) : Term K → PairOf J → Bool × List (Term J)
  | .point _, w => (ask (middle w),[middle w])
  | .joint _ n, w =>
    let b := ask (middle w)
    let result := walk ask n (keep w b)
    (result.1,middle w :: result.2)

/-- The nonadaptive version asks for the two possible continuations.
The first alternative is the one chosen on false. -/
def batch : Term K → PairOf J → List (Term J)
  | .point _, w => [middle w]
  | .joint _ n, w => middle w :: (batch n (keep w false) ++ batch n (keep w true))

def select : Term K → List Bool → Bool × List Bool
  | _, [] => (false,[])
  | .point _, b :: bs => (b,bs)
  | .joint _ n, b :: bs =>
    let l := select n bs
    let r := select n l.2
    (if b then r.1 else l.1,r.2)

private theorem answers (ask : Term J → Bool) (l r : List (Term J)) (bs : List Bool) :
    (l ++ r).map ask ++ bs = l.map ask ++ (r.map ask ++ bs) := by
  induction l with
  | nil => rfl
  | cons x xs ih => exact congrArg (List.cons (ask x)) ih

theorem reconstruct (ask : Term J → Bool) (n : Term K) (w : PairOf J) (bs : List Bool) :
    select n ((batch n w).map ask ++ bs) = ((walk ask n w).1,bs) := by
  induction n generalizing w bs with
  | point => rfl
  | joint x n _ ih =>
    rw [batch,List.map_cons,List.cons_append,answers,select,
      ih,ih,walk]
    cases ask (middle w) <;> rfl

end ReasonProblem.Freedom.Read
