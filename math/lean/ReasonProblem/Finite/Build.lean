import ReasonProblem.Finite.Digits

/-! Combine already checked instructions. The subscript of every
constructor is its specification. Extracting the code forgets that subscript. -/
namespace ReasonProblem.Instructions
open Current Quantity CollectionOrderSyntax Arithmetic Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Gives (s t : Kind) (f : Value s → Value t) where
  code : Code s t
  ok : ∀ x, eval code x = f x

abbrev Makes (s : Kind) := Gives s .num
abbrev answerKind := Kind.choice .unit .unit
def reply : Bool → Value answerKind
  | true => .inl ()
  | false => .inr ()

abbrev Asks (s : Kind) (p : Value s → Bool) := Gives s answerKind (fun x => reply (p x))

variable {s t u v : Kind} {f : Value s → Value t} {g : Value s → Value u}

def written (p : Code s t) : Gives s t (eval p) := ⟨p,fun _ => rfl⟩

def Gives.also {h : Value s → Value t} (a : Gives s t f) (e : ∀ x, f x = h x) :
    Gives s t h := ⟨a.code,fun x => (a.ok x).trans (e x)⟩

def use (s : Kind) : Gives s s (fun x => x) := written .use
def previous (s t : Kind) : Gives (.both s t) s (fun x => x.1) := written .left
def last (s t : Kind) : Gives (.both s t) t (fun x => x.2) := written .right

def Gives.after {k : Value v → Value s} (a : Gives s t f) (b : Gives v s k) :
    Gives v t (fun x => f (k x)) :=
  ⟨.thenDo b.code a.code,fun x => (a.ok _).trans (congrArg f (b.ok x))⟩

def Gives.extend (a : Gives s t f) (v : Kind) :
    Gives (.both s v) t (fun x => f x.1) := a.after (previous s v)

def Gives.withOther (a : Gives s t f) (b : Gives s u g) :
    Gives s (.both t u) (fun x => (f x,g x)) :=
  ⟨.pair a.code b.code,fun x => congrArg₂ Prod.mk (a.ok x) (b.ok x)⟩

def givenAnswer (s : Kind) (b : Bool) : Asks s (fun _ => b) :=
  match b with
  | true => written (.first .skip)
  | false => written (.second .skip)

def conditional {p : Value s → Bool} {k : Value s → Value t}
    (c : Asks s p) (a : Gives s t f) (b : Gives s t k) :
    Gives s t (fun x => if p x then f x else k x) := by
  refine ⟨.branch c.code (.thenDo .left a.code) (.thenDo .left b.code),?_⟩
  intro x
  change Sum.elim (fun _ => eval a.code x) (fun _ => eval b.code x) (eval c.code x) = _
  rw [c.ok,a.ok,b.ok]
  cases p x <;> rfl

def value (s : Kind) (x : Count) : Makes s (fun _ => x) :=
  ⟨.atValue x,Code.literal _⟩

variable {m n : Value s → Count}

def more (a : Makes s m) : Makes s (fun x => next (m x)) :=
  ⟨.step a.code,fun x => congrArg next (a.ok x)⟩

def add (a : Makes s m) (b : Makes s n) : Makes s (fun x => plus (m x) (n x)) :=
  ⟨.plus a.code b.code,fun x => (Code.sum _ _ _).trans (congrArg₂ plus (a.ok x) (b.ok x))⟩

def multiply (a : Makes s m) (b : Makes s n) : Makes s (fun x => times (m x) (n x)) :=
  ⟨.times a.code b.code,fun x => (Code.product _ _ _).trans (congrArg₂ times (a.ok x) (b.ok x))⟩

abbrev Loop (s t : Kind) := Kind.both s (.both .num t)
def env (s t : Kind) : Gives (Loop s t) s (fun x => x.1) := previous _ _
def index (s t : Kind) : Makes (Loop s t) (fun x => x.2.1) :=
  (previous .num t).after (last s _)
def result (s t : Kind) : Gives (Loop s t) t (fun x => x.2.2) :=
  (last .num t).after (last s _)

def repeatFor {step : Value s → Count → Value t → Value t}
    (bound : Makes s n) (z : Gives s t f)
    (stepCode : Gives (Loop s t) t (fun x => step x.1 x.2.1 x.2.2)) :
    Gives s t (fun x => Attach.recOn (f x) (step x) (n x)) := by
  refine ⟨.repeatOn bound.code z.code stepCode.code,?_⟩
  intro x
  change Attach.recOn (eval z.code x) (fun i y => eval stepCode.code (x,(i,y)))
      (eval bound.code x) = _
  rw [bound.ok,z.ok]
  exact (Attach.unique_rec (f x) (fun i y => eval stepCode.code (x,(i,y))) (Attach.recOn (f x) (step x)) rfl
    (fun i => (Attach.continue_at (P := fun _ => Value t) _ _ i).trans
      (stepCode.ok (x,i,Attach.recOn (f x) (step x) i)).symm) _).symm

def iterateFor {step : Value s → Value t → Value t}
    (bound : Makes s n) (z : Gives s t f)
    (stepCode : Gives (Loop s t) t (fun x => step x.1 x.2.2)) :
    Gives s t (fun x => Attach.iterate (f x) (step x) (n x)) :=
  (repeatFor (step := fun x _ => step x) bound z stepCode).also
    (fun x => (Attach.unique_rec _ _ (Attach.iterate (f x) (step x)) rfl (fun _ => rfl) _).symm)

end ReasonProblem.Instructions
