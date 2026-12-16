import ReasonProblem.Logic.Book
import ReasonProblem.Logic.Execution

/-! Compile a finite arithmetic proof, one inference at a time.
The only parameters to the generated code are its explicit input entries.
In particular there is no external evaluation rule for a predicate. -/
namespace ReasonProblem.Written
open Script Current Claim
variable {V : Type} {s t u : Kind} {R : Kind → Type}

def carry (v : V → Code u .num) : V → Code (.both u t) .num :=
  fun i => .thenDo .left (v i)

def withNumber (v : V → Code u .num) :
    Option V → Code (.both u (.both .num t)) .num :=
  bind (carry v) (.thenDo .right .left)

/-- A syntactically complete instruction even on the impossible branch. -/
def unused : {u : Kind} → (t : Kind) → Code u t
  | _,.unit => .skip
  | _,.num => .base
  | _,.both a b => .pair (unused a) (unused b)
  | _,.choice a _ => .first (unused a)
  | _,.give _ b => .keep (unused b)

namespace Book

def compile : {V : Type} → {s t : Kind} → {h : Claim R V s} → {a : Claim R V t} →
    Book h a → {u : Kind} → (V → Code u .num) → Code u s → Code u t
  | _,_,_,_,_,.given,_,_,g => g
  | _,_,_,_,_,.thenShow p q,_,v,g => compile q v (compile p v g)
  | _,_,_,_,_,.impossible _,_,_,_ => unused _
  | _,_,_,_,_,.pair p q,_,v,g => .pair (compile p v g) (compile q v g)
  | _,_,_,_,_,.left p,_,v,g => .thenDo (compile p v g) .left
  | _,_,_,_,_,.right p,_,v,g => .thenDo (compile p v g) .right
  | _,_,_,_,_,.first p,_,v,g => .first (compile p v g)
  | _,_,_,_,_,.second p,_,v,g => .second (compile p v g)
  | _,_,_,_,_,.casesOnEither p l r,_,v,g =>
    .branch (compile p v g)
      (compile l (carry v) (.pair (.thenDo .left g) .right))
      (compile r (carry v) (.pair (.thenDo .left g) .right))
  | _,_,_,_,_,.assumeThat p,_,v,g =>
    .keep (compile p (carry v) (.pair (.thenDo .left g) .right))
  | _,_,_,_,_,.applyTo p q,_,v,g => .fill (compile p v g) (compile q v g)
  | _,_,_,_,_,.generalize p,_,v,g =>
    .keep (compile p (bind (carry v) .right) (.thenDo .left g))
  | _,_,_,_,_,.specialize x p,_,v,g => .fill (compile p v g) (x.write v)
  | _,_,_,_,_,.exhibit x p,_,v,g => .pair (x.write v) (compile p v g)
  | _,_,_,_,_,.openWitness p q,_,v,g =>
    .thenDo (.pair .use (compile p v g))
      (compile q (withNumber v) (.pair (.thenDo .left g) (.thenDo .right .right)))
  | _,_,_,_,_,.same _,_,_,_ => .skip
  | _,_,_,_,_,.replace _ _ p,_,v,g => compile p v g
  | _,_,_,_,_,.compute _,_,_,_ => .skip
  | _,_,_,_,_,.apart _,_,_,_ => .skip
  | _,_,_,_,_,.cancel _,_,_,_ => .skip
  | _,_,_,_,_,.induct z f,_,v,g =>
    .keep (.repeatOn .right (compile z (carry v) (.thenDo .left g))
      (compile f (withNumber (carry v))
        (.pair (.thenDo .left (.thenDo .left g)) (.thenDo .right .right))))

end Book
end ReasonProblem.Written

namespace ReasonProblem.Written
open Script Current Claim
variable {V : Type} {s t u : Kind} {R : Kind → Type}

def Reads (v : V → Code u .num) (e : Value u) (ρ : V → Count) :=
  ∀ i, eval (v i) e = ρ i

variable {v : V → Code u .num} {e : Value u} {ρ : V → Count}

theorem Reads.carryOver (read : Reads v e ρ) (w : Value t) :
    Reads (carry (t := t) v) (e,w) ρ := fun i => read i

theorem Reads.extend (read : Reads v e ρ) (x : Count) :
    Reads (bind (carry (t := .num) v) .right) (e,x) (bind ρ x) := by
  intro i
  cases i with
  | none => rfl
  | some i => exact read i

theorem Reads.extendWith (read : Reads v e ρ) (x : Count) (w : Value t) :
    Reads (withNumber (t := t) v) (e,(x,w)) (bind ρ x) := by
  intro i
  cases i with
  | none => rfl
  | some i => exact read i

namespace Book

def Supplies (C : Check R) {h : Claim R V s} {p : Claim R V t} (d : Book h p) :=
  ∀ {u : Kind} (v : V → Code u .num) (g : Code u s) (e : Value u) (ρ : V → Count),
    Reads v e ρ → supports C ρ h (eval g e) → supports C ρ p (eval (compile d v g) e)

theorem induction_supplies (C : Check R) {h : Claim R V s} {p : Claim R (Option V) t}
    (z : Book h (put p .base)) (f : Book (.both (weaken h) p) (following p))
    (base : Supplies C z) (step : Supplies C f) : Supplies C (.induct z f) := by
  intro u v g e ρ read ok n
  let b := compile z (carry (t := .num) v) (.thenDo .left g)
  let more := compile f (withNumber (carry (t := .num) v))
    (.pair (.thenDo .left (.thenDo .left g)) (.thenDo .right .right))
  let update := fun i w => eval more ((e,n),(i,w))
  let result := Attach.recOn (eval b (e,n)) update
  have kept := read.carryOver (t := .num) n
  have start : supports C (bind ρ zero) p (result zero) :=
    (supports_put C ρ p .base _).mp (base (u := .both u .num) (carry v) (.thenDo .left g) (e,n) ρ kept ok)
  apply Attach.every (fun i => supports C (bind ρ i) p (result i)) start _ n
  intro i ih
  have eq : result (next i) = update i (result i) :=
    Attach.continue_at (P := fun _ => Value t) _ _ i
  rw [eq]
  exact (supports_next C ρ p i _).mp
    (step (u := .both (.both u .num) (.both .num t)) (withNumber (carry v)) (.pair (.thenDo .left (.thenDo .left g)) (.thenDo .right .right))
      ((e,n),(i,result i)) (bind ρ i) (kept.extendWith (t := t) i (result i))
      ⟨(supports_weaken C ρ h i _).mpr ok,ih⟩)

end Book
end ReasonProblem.Written

namespace ReasonProblem.Written.Book
open Script Current Claim
variable {V : Type} {s t u : Kind} {R : Kind → Type}

theorem supplies (C : Check R) {h : Claim R V s} {p : Claim R V t}
    (d : Book h p) : Supplies C d := by
  induction d with
  | given => exact fun _ _ _ _ _ k => k
  | thenShow p q a b =>
    intro u v g e ρ read ok
    exact b v (compile p v g) e ρ read (a v g e ρ read ok)
  | impossible _ a =>
    intro u v g e ρ read ok
    exact False.elim (a v g e ρ read ok)
  | pair _ _ a b =>
    intro u v g e ρ read ok
    exact ⟨a v g e ρ read ok,b v g e ρ read ok⟩
  | left _ a =>
    intro u v g e ρ read ok
    exact (a v g e ρ read ok).1
  | right _ a =>
    intro u v g e ρ read ok
    exact (a v g e ρ read ok).2
  | first _ a | second _ a =>
    intro u v g e ρ read ok
    exact a v g e ρ read ok
  | @casesOnEither V s h t p w q k result c l r a b d =>
    intro u v g e ρ read ok
    have split := a v g e ρ read ok
    let leftBody := compile l (carry v) (.pair (.thenDo .left g) .right)
    let rightBody := compile r (carry v) (.pair (.thenDo .left g) .right)
    change supports C ρ result
      (Sum.elim (fun x => eval leftBody (e,x)) (fun x => eval rightBody (e,x))
        (eval (compile c v g) e))
    cases eq : eval (compile c v g) e with
    | inl x =>
      rw [eq] at split
      exact b (u := .both u t) (carry v) (.pair (.thenDo .left g) .right)
        (e,x) ρ (read.carryOver x) ⟨ok,split⟩
    | inr x =>
      rw [eq] at split
      exact d (u := .both u w) (carry v) (.pair (.thenDo .left g) .right)
        (e,x) ρ (read.carryOver x) ⟨ok,split⟩
  | @assumeThat V s h t p _ _ d f =>
    intro u v g e ρ read ok
    refine ⟨fun a => sound d (affirmed C) ρ ⟨established C ρ _ _ ok,a⟩,?_⟩
    intro x q
    exact f (u := .both u t) (carry v) (.pair (.thenDo .left g) .right)
      (e,x) ρ (read.carryOver x) ⟨ok,q⟩
  | applyTo _ _ a b =>
    intro u v g e ρ read ok
    exact (a v g e ρ read ok).2 _ (b v g e ρ read ok)
  | generalize _ f =>
    intro u v g e ρ read ok n
    exact f (u := .both u .num) (bind (carry v) .right) (.thenDo .left g)
      (e,n) (bind ρ n) (read.extend n) ((supports_weaken C ρ _ n _).mpr ok)
  | @specialize _ _ _ _ x p d a =>
    intro u v g e ρ read ok
    apply (supports_put C ρ p x _).mpr
    change supports C (bind ρ (x.read ρ)) p
      (eval (compile d v g) e (eval (x.write v) e))
    rw [Expr.computes read x]
    exact a v g e ρ read ok _
  | @exhibit _ _ _ _ x p d a =>
    intro u v g e ρ read ok
    change supports C (bind ρ (eval (x.write v) e)) p (eval (compile d v g) e)
    rw [Expr.computes read x]
    exact (supports_put C ρ p x _).mp (a v g e ρ read ok)
  | @openWitness _ _ h t p _ b d f a l =>
    intro u v g e ρ read ok
    let answer := eval (compile d v g) e
    exact (supports_weaken C ρ b answer.1 _).mp
      (l (u := .both u (.both .num t)) (withNumber v)
        (.pair (.thenDo .left g) (.thenDo .right .right)) (e,answer) (bind ρ answer.1)
        (read.extendWith (t := t) _ _) ⟨(supports_weaken C ρ h _ _).mpr ok,a v g e ρ read ok⟩)
  | same => exact fun _ _ _ _ _ _ => rfl
  | @replace _ _ _ _ p x y _ d a b =>
    intro u v g e ρ read ok
    have eq : x.read ρ = y.read ρ := a v g e ρ read ok
    exact (supports_put C ρ p y (eval (compile d v g) e)).mpr
      (eq ▸ (supports_put C ρ p x _).mp (b v g e ρ read ok))
  | compute a => exact fun _ _ _ _ _ _ => a.read _
  | apart _ a =>
    intro u v g e ρ read ok
    exact Arithmetic.no_zero _ (a v g e ρ read ok)
  | cancel _ a =>
    intro u v g e ρ read ok
    exact Arithmetic.cancel (a v g e ρ read ok)
  | induct z f a b => exact induction_supplies C z f a b

end ReasonProblem.Written.Book
