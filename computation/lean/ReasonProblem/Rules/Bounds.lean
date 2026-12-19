import ReasonProblem.Rules.Local
import ReasonProblem.Logic.Compile

/-! Bound every output by a program depending only on input bounds.
A bound on either possible reply is a pair of bounds, one for each side. -/
namespace ReasonProblem.Majorant
open Current Script Quantity CollectionOrderSyntax Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def shape : Kind → Kind
  | .unit => .unit
  | .num => .num
  | .both a b => .both (shape a) (shape b)
  | .choice a b => .both (shape a) (shape b)
  | .give a b => .give (shape a) (shape b)

def Bounds : (s : Kind) → Value s → Value (shape s) → Prop
  | .unit,_,_ => True
  | .num,x,y => x ≤ₙ y
  | .both a b,x,y => Bounds a x.1 y.1 ∧ Bounds b x.2 y.2
  | .choice a _,.inl x,y => Bounds a x y.1
  | .choice _ b,.inr x,y => Bounds b x y.2
  | .give a b,f,g => ∀ x y, Bounds a x y → Bounds b (f x) (g y)

abbrev Square (s : Kind) := Kind.both s s

def larger (x y : Count) := if below x y then y else x
def biggest : Makes (Square .num) (fun x => larger x.1 x.2) :=
  conditional (le (previous .num .num) (last .num .num)) (last _ _) (previous _ _)

theorem larger_left (x y : Count) : x ≤ₙ larger x y := by
  unfold larger
  cases e : below x y
  · exact le_self _
  exact (below_iff _ _).mp e

theorem larger_right (x y : Count) : y ≤ₙ larger x y := by
  unfold larger
  cases e : below x y
  · exact (split_order x y).resolve_left (fun h =>
      Bool.false_ne_true (e.symm.trans ((below_iff _ _).mpr h.le)))
  exact le_self _

abbrev Merge (s : Kind) := Code (Square (shape s)) (shape s)

def parts {a b : Kind} (l : Merge a) (r : Merge b) :
    Code (Square (.both (shape a) (shape b))) (.both (shape a) (shape b)) :=
  .pair (.thenDo (.pair (.thenDo .left .left) (.thenDo .right .left)) l)
    (.thenDo (.pair (.thenDo .left .right) (.thenDo .right .right)) r)

def merge : (s : Kind) → Merge s
  | .unit => .skip
  | .num => biggest.code
  | .both a b => parts (merge a) (merge b)
  | .choice a b => parts (merge a) (merge b)
  | .give _ b => .keep (.thenDo
      (.pair (.fill (.thenDo .left .left) .right) (.fill (.thenDo .left .right) .right))
      (merge b))

theorem merged (s : Kind) (x : Value s) (a b : Value (shape s)) :
    Bounds s x a ∨ Bounds s x b → Bounds s x (eval (merge s) (a,b)) := by
  induction s with
  | unit => exact fun _ => True.intro
  | num =>
    intro h
    change x ≤ₙ eval biggest.code (a,b)
    erw [biggest.ok]
    exact h.elim (fun k => Le.chain k (larger_left a b))
      (fun k => Le.chain k (larger_right a b))
  | both s t l r =>
    intro h
    exact ⟨l x.1 a.1 b.1 (h.imp And.left And.left),r x.2 a.2 b.2 (h.imp And.right And.right)⟩
  | choice s t l r =>
    cases x with
    | inl x => exact l x a.1 b.1
    | inr x => exact r x a.2 b.2
  | give s t _ ih =>
    intro h u v g
    exact ih (x u) (a v) (b v) (h.imp (fun c => c u v g) (fun c => c u v g))

variable {s t u v : Kind}

def combine (t : Kind) (p q : Code s (shape t)) : Code s (shape t) :=
  .thenDo (.pair p q) (merge t)

def expanded : {s t : Kind} → Code s t → Code (shape s) (shape t)
  | _,_,.use => .use
  | _,_,.thenDo a b => .thenDo (expanded a) (expanded b)
  | _,_,.skip => .skip
  | _,_,.pair a b => .pair (expanded a) (expanded b)
  | _,_,.left => .left
  | _,_,.right => .right
  | _,_,.first p => .pair (expanded p) (Written.unused _)
  | _,_,.second p => .pair (Written.unused _) (expanded p)
  | _,v,.branch r a b =>
    .thenDo (.pair .use (expanded r)) (combine v
      (.thenDo (.pair .left (.thenDo .right .left)) (expanded a))
      (.thenDo (.pair .left (.thenDo .right .right)) (expanded b)))
  | _,_,.keep p => .keep (expanded p)
  | _,_,.fill p q => .fill (expanded p) (expanded q)
  | _,_,.base => .base
  | _,_,.step p => .step (expanded p)
  | _,t,.repeatOn n z f =>
    .repeatOn (expanded n) (expanded z) (combine t (.thenDo .right .right) (expanded f))

abbrev Works (p : Code s t) :=
  ∀ (x : Value s) (y : Value (shape s)), Bounds s x y → Bounds t (eval p x) (eval (expanded p) y)

theorem twice_possible {r : Code s (.choice t u)} {p : Code (.both s t) v}
    {q : Code (.both s u) v} (hr : Works r) (hp : Works p) (hq : Works q) :
    Works (.branch r p q) := by
  intro x y g
  have h := hr x y g
  let b := eval (expanded r) y
  change Bounds v (Sum.elim (fun a => eval p (x,a)) (fun a => eval q (x,a)) (eval r x))
    (eval (merge v) (eval (expanded p) (y,b.1),eval (expanded q) (y,b.2)))
  apply merged
  cases e : eval r x with
  | inl a =>
    rw [e] at h
    exact .inl (hp (x,a) (y,b.1) ⟨g,h⟩)
  | inr a =>
    rw [e] at h
    exact .inr (hq (x,a) (y,b.2) ⟨g,h⟩)

theorem accumulated {n : Code s .num} {z : Code s t} {f : Code (.both s (.both .num t)) t}
    (hn : Works n) (hz : Works z) (hf : Works f) :
    Works (.repeatOn n z f) := by
  intro x y g
  let a := fun i d => eval f (x,i,d)
  let b := fun i d => eval (merge t) (d,eval (expanded f) (y,i,d))
  let left := Attach.recOn (eval z x) a
  let right := Attach.recOn (eval (expanded z) y) b
  have ok : ∀ j i, i ≤ₙ j → Bounds t (left i) (right j) := by
    apply Attach.every (fun j => ∀ i, i ≤ₙ j → Bounds t (left i) (right j))
    · intro i h
      rw [zero_iff h]
      exact hz x y g
    intro j ih i e
    have r : right (next j) = b j (right j) :=
      Attach.continue_at (P := fun _ => Value (shape t)) _ _ j
    rw [r]
    apply merged
    rcases e.cases with rfl|e
    · right
      have l : left (next j) = a j (left j) :=
        Attach.continue_at (P := fun _ => Value t) _ _ j
      rw [l]
      exact hf (x,j,left j) (y,j,right j) ⟨g,le_self _,ih j (le_self _)⟩
    exact .inl (ih i (lt_next.mp e))
  exact ok _ _ (hn x y g)

theorem works (p : Code s t) : Works p := by
  induction p with
  | use => exact fun _ _ e => e
  | thenDo p q a b => exact fun x y g => b _ _ (a x y g)
  | skip => exact fun _ _ _ => True.intro
  | pair p q a b => exact fun x y g => ⟨a x y g,b x y g⟩
  | left => exact fun _ _ h => h.1
  | right => exact fun _ _ h => h.2
  | first p ih | second p ih => exact fun x y h => ih x y h
  | branch _ _ _ a b c => exact twice_possible a b c
  | keep p ih => exact fun x y g a b h => ih (x,a) (y,b) ⟨g,h⟩
  | fill p q a b => exact fun x y h => a x y h _ _ (b x y h)
  | base => exact fun _ _ _ => le_self _
  | step p a => exact fun x y h => Le.raise (a x y h)
  | repeatOn _ _ _ a b c => exact accumulated a b c

end ReasonProblem.Majorant
