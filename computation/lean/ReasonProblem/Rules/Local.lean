import ReasonProblem.Rules.Observe

/-! The transformed program respects any comparison rule whose arguments
agree through the reported bound. The proof treats stored bodies too. -/
namespace ReasonProblem.Observe
open Current Script Quantity CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Safe (k : Count) : (t : Kind) → Value (watched t) → Value t → Prop
  | .unit,_,_ => True
  | .num,x,y => x = y
  | .both a b,x,y => Safe k a x.1 y.1 ∧ Safe k b x.2 y.2
  | .choice a _,.inl x,.inl y => Safe k a x y
  | .choice _ b,.inr x,.inr y => Safe k b x y
  | .choice _ _,.inr _,.inl _ => False
  | .choice _ _,.inl _,.inr _ => False
  | .give a b,f,g => ∀ x y, Safe k a x y →
      (f x).2 ≤ₙ k → Safe k b (f x).1 (g y)

abbrev Sound (k : Count) (t : Kind) (x : Value (Out t)) (y : Value t) :=
  x.2 ≤ₙ k → Safe k t x.1 y

variable {s t u v : Kind} {k : Count}

theorem low {x y : Count} (h : plus x y ≤ₙ k) : x ≤ₙ k := (le_sum x y).chain h
theorem high {x y : Count} (h : plus x y ≤ₙ k) : y ≤ₙ k := (le_sum_right x y).chain h

abbrev Tracks (p : Code s t) := ∀ (x : Value (watched s)) (y : Value s),
  Safe k s x y → Sound k t (eval (trace p) x) (eval p y)

theorem branch_ok {r : Code s (.choice t u)} {p : Code (.both s t) v}
    {q : Code (.both s u) v} (hr : Tracks (k := k) r) (hp : Tracks (k := k) p)
    (hq : Tracks (k := k) q) : Tracks (k := k) (.branch r p q) := by
  intro x y g
  erw [trace,useEither_at]
  intro h
  have same := hr x y g (high h)
  have bound : (side (trace r) (trace p) (trace q) x).2 ≤ₙ k := low h
  change Safe k v (side (trace r) (trace p) (trace q) x).1
    (Sum.elim (fun a => eval p (y,a)) (fun b => eval q (y,b)) (eval r y))
  unfold side at bound ⊢
  cases e : (eval (trace r) x).1 with
  | inl a =>
    erw [e] at same bound ⊢
    cases d : eval r y with
    | inl b =>
      rw [d] at same
      exact hp (x,a) (y,b) ⟨g,same⟩ bound
    | inr b =>
      rw [d] at same
      exact False.elim same
  | inr a =>
    erw [e] at same bound ⊢
    cases d : eval r y with
    | inl b =>
      rw [d] at same
      exact False.elim same
    | inr b =>
      rw [d] at same
      exact hq (x,a) (y,b) ⟨g,same⟩ bound

theorem loop_ok {n : Code s .num} {z : Code s t} {f : Code (.both s (.both .num t)) t}
    (hn : Tracks (k := k) n) (hz : Tracks (k := k) z) (hf : Tracks (k := k) f) :
    Tracks (k := k) (.repeatOn n z f) := by
  intro x y g
  erw [trace,loop,total_at]
  let a := fun i d => eval (loopBody _ _ (trace f)) (x,i,d)
  let b := fun i d => eval f (y,i,d)
  let left := Attach.recOn (eval (trace z) x) a
  let right := Attach.recOn (eval z y) b
  have ok : ∀ i, Sound k t (left i) (right i) := by
    apply Attach.every (fun i => Sound k t (left i) (right i)) (hz x y g)
    intro i ih
    have l : left (next i) = a i (left i) := Attach.continue_at (P := fun _ => Value (Out t)) _ _ i
    have r : right (next i) = b i (right i) := Attach.continue_at (P := fun _ => Value t) _ _ i
    rw [l,r]
    unfold a
    erw [body_at]
    intro h
    exact hf (x,i,(left i).1) (y,i,right i) ⟨g,rfl,ih (high h)⟩ (low h)
  intro h
  have e : (eval (trace n) x).1 = eval n y := hn x y g (high h)
  change Safe k t (left (eval (trace n) x).1).1 (right (eval n y))
  rw [← e]
  exact ok _ (low h)

theorem tracks (p : Code s t) (k : Count) : Tracks (k := k) p := by
  induction p with
  | use => exact fun _ _ h _ => h
  | skip => exact fun _ _ _ _ => True.intro
  | thenDo p q a b =>
    intro x y h
    erw [trace,dependent_at]
    exact fun d => b _ _ (a x y h (high d)) (low d)
  | pair p q a b =>
    intro x y h
    erw [trace,together_at]
    exact fun d => ⟨a x y h (low d),b x y h (high d)⟩
  | left => exact fun _ _ h _ => h.1
  | right => exact fun _ _ h _ => h.2
  | first p ih | second p ih => exact fun x y h d => ih x y h d
  | branch _ _ _ a b c => exact branch_ok a b c
  | keep p ih => exact fun x y h _ a b g => ih (x,a) (y,b) ⟨h,g⟩
  | fill p q a b =>
    intro x y h
    erw [trace,call_at]
    exact fun d => a x y h (low (high d)) _ _ (b x y h (high (high d))) (low d)
  | base => exact fun _ _ _ _ => rfl
  | step p a => exact fun x y h d => congrArg next (a x y h d)
  | repeatOn _ _ _ a b c => exact loop_ok a b c

end ReasonProblem.Observe

namespace ReasonProblem.Observe
open Current Script Quantity CollectionOrderSyntax

abbrev Stream := Kind.give .num .num
abbrev Reader := Code Stream .num
def Agree (k : Count) (f g : Count → Count) := ∀ i, i <ₙ k → f i = g i

def start : Code Stream (watched Stream) := .keep (.pair (.fill .left .right) (.step .right))
def measured (p : Reader) : Code Stream (.both .num .num) := .thenDo start (trace p)
def extent (p : Reader) : Reader := .thenDo (measured p) .right
def own (p : Reader) (f : Count → Count) := eval (extent p) f

theorem safe_start {k : Count} {f g : Count → Count} (h : Agree k f g) :
    Safe k Stream (eval start f) g := by
  intro i j e b
  change i = j at e
  exact (h i b).trans (congrArg g e)

theorem one_answer (p : Reader) (f g : Count → Count) (h : Agree (own p f) f g) :
    (eval (measured p) f).1 = eval p g :=
  tracks p (own p f) (eval start f) g (safe_start h) (le_self _)

theorem fixed (p : Reader) (f g : Count → Count) (h : Agree (own p f) f g) :
    eval p f = eval p g :=
  (one_answer p f f (fun _ _ => rfl)).symm.trans (one_answer p f g h)

def feed (c : Code .num .num) : Code .unit Stream := .keep (.thenDo .right c)
def apply (p : Reader) (c : Code .num .num) := Code.thenDo (feed c) p
def answer (p : Reader) (c : Code .num .num) : Count := content (run (apply p c) .unit).1

theorem answer_eq (p : Reader) (c : Code .num .num) :
    answer p c = eval p (eval c) := Script.answer _ _

theorem fixed_run (p : Reader) (a b : Code .num .num)
    (h : Agree (answer (extent p) a) (eval a) (eval b)) :
    answer p a = answer p b := by
  rw [answer_eq] at h
  rw [answer_eq,answer_eq]
  exact fixed p _ _ h

end ReasonProblem.Observe
