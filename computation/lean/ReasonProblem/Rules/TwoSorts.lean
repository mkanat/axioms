import ReasonProblem.Rules.Arguments

/-! Number variables, predicate variables and the bounded-number
fragment of second-order arithmetic. The predicate quantifiers are
unrestricted within the domain being compared. -/
namespace ReasonProblem.Arity
open Current Quantity CollectionOrderSyntax Script Observe BinaryRule Written Quantify
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

inductive Formula : Type → Type → Type 1 where
  | equal (x y : Expr V) : Formula V S
  | belongs (x : Expr V) (i : S) : Formula V S
  | neg (p : Formula V S) : Formula V S
  | conj (p q : Formula V S) : Formula V S
  | disj (p q : Formula V S) : Formula V S
  | imp (p q : Formula V S) : Formula V S
  | allN (n : Expr V) (p : Formula (Option V) S) : Formula V S
  | exN (n : Expr V) (p : Formula (Option V) S) : Formula V S
  | allS (p : Formula V (Option S)) : Formula V S
  | exS (p : Formula V (Option S)) : Formula V S

def trueAt (D : Domain) : {V S : Type} → Formula V S → (V → Count) →
    (S → Count → Count) → Prop
  | _,_,.equal x y,r,_ => x.read r = y.read r
  | _,_,.belongs x i,r,w => w i (x.read r) = one
  | _,_,.neg p,r,w => ¬trueAt D p r w
  | _,_,.conj p q,r,w => trueAt D p r w ∧ trueAt D q r w
  | _,_,.disj p q,r,w => trueAt D p r w ∨ trueAt D q r w
  | _,_,.imp p q,r,w => trueAt D p r w → trueAt D q r w
  | _,_,.allN n p,r,w => ∀ i, i <ₙ n.read r → trueAt D p (bind r i) w
  | _,_,.exN n p,r,w => ∃ i, i <ₙ n.read r ∧ trueAt D p (bind r i) w
  | _,_,.allS p,r,w => ∀ g, BinaryRule.Binary g → D g → trueAt D p r (bind w g)
  | _,_,.exS p,r,w => ∃ g, BinaryRule.Binary g ∧ D g ∧ trueAt D p r (bind w g)

def lower : {V S : Type} → Formula V S → Slots V → Slots S → Question
  | _,_,.equal x y,a,_ => .ask (same a x y)
  | _,_,.belongs x i,a,b => .ask (probe a b x i)
  | _,_,.neg p,a,b => .deny (lower p a b)
  | _,_,.conj p q,a,b => .both (lower p a b) (lower q a b)
  | _,_,.disj p q,a,b => .either (lower p a b) (lower q a b)
  | _,_,.imp p q,a,b => .implies (lower p a b) (lower q a b)
  | _,_,.allN n p,a,b => .eachNumber (number a n) (lower p (extend a) b)
  | _,_,.exN n p,a,b => .someNumber (number a n) (lower p (extend a) b)
  | _,_,.allS p,a,b => .eachRule (lower p a (interleave b))
  | _,_,.exS p,a,b => .someRule (lower p a (interleave b))

variable {V S : Type} {D : Domain}

theorem same_meaning (p : Formula V S) {a : Slots V} {b : Slots S}
    {n : Count} {r : V → Count} {f : Count → Count} {w : S → Count → Count}
    (h : Has a n r) (e : Matches b f w) :
    holds D (lower p a b) n f ↔ trueAt D p r w := by
  induction p generalizing n f with
  | equal x y => exact same_at h x y f
  | belongs x i =>
    change f (eval (b i) (eval (x.write a) n)) = one ↔ w i (x.read r) = one
    erw [Expr.computes h,e]
  | neg p ih => exact not_congr (ih h e)
  | conj _ _ u v => exact and_congr (u h e) (v h e)
  | disj _ _ u v => exact or_congr (u h e) (v h e)
  | imp _ _ u v => exact imp_congr (u h e) (v h e)
  | allN m p ih =>
    have g : atInput (number a m) n f = m.read r := Expr.computes h m
    exact forall_congr' fun i => imp_congr
      (iff_of_eq (congrArg (Quantity.Lt i) g)) (ih (extend_at h i) e)
  | exN m p ih =>
    have g : atInput (number a m) n f = m.read r := Expr.computes h m
    exact exists_congr fun i => and_congr
      (iff_of_eq (congrArg (Quantity.Lt i) g)) (ih (extend_at h i) e)
  | allS p ih =>
    exact forall_congr' fun g => imp_congr Iff.rfl
      (imp_congr Iff.rfl (ih h (interleave_at e g)))
  | exS p ih =>
    exact exists_congr fun g => and_congr Iff.rfl
      (and_congr Iff.rfl (ih h (interleave_at e g)))

/-- Free numerical argument, free predicate, no restriction on how
many bound variables occur, how they are nested or how often used. -/
abbrev Single := Formula (Option Empty) (Option Empty)
def slots : Slots (Option Empty) := bind Empty.elim .use
def problem (p : Single) := lower p slots slots
def means (D : Domain) (p : Single) (n : Count) (f : Count → Count) :=
  trueAt D p (bind absent n) (bind Empty.elim f)

theorem problem_ok (D : Domain) (p : Single) (n : Count) (f : Count → Count) :
    holds D (problem p) n f ↔ means D p n f := by
  apply same_meaning
  · intro i
    cases i with
    | none => rfl
    | some i => exact i.elim
  · intro i
    cases i with
    | none => exact fun _ => rfl
    | some i => exact i.elim

theorem solved (h : IncludesRows D) (p : Single) (n : Count)
    (c : Code .num .num) (b : BinaryRule.Binary (eval c)) :
    Quantify.execute (problem p) n c = one ↔ means D p n (eval c) :=
  (Quantify.decides h _ _ _ b).trans (problem_ok D _ _ _)

end ReasonProblem.Arity

namespace ReasonProblem.Arity
open Current Quantity CollectionOrderSyntax Script Observe BinaryRule Quantify

/-- Given a written predicate parameter, produce the program for the
predicate defined by the formula, uniformly over the numeral argument. -/
def collect (p : Single) (c : Code .num .num) : Code .num .num :=
  .thenDo (.pair .use (.thenDo .skip (feed c))) (solve (problem p)).program

theorem collection_binary (p : Single) (c : Code .num .num) :
    Binary (eval (collect p c)) := by
  intro n
  let d := solve (problem p)
  have e : eval (collect p c) n = BinaryRule.number (d.bit (n,eval c)) :=
    (numeral d.test).ok _
  rw [e]
  exact number_bit _

theorem as_run (p : Single) (c : Code .num .num) (n : Count) :
    content (run (collect p c) (.num n)).1 = execute (problem p) n c := by
  rw [Script.answer,execute,Script.answer]
  rfl

theorem comprehension {D : Domain} (h : IncludesRows D) (p : Single) (c : Code .num .num)
    (b : Binary (eval c)) (n : Count) :
    eval (collect p c) n = one ↔ means D p n (eval c) :=
  ((solve (problem p)).answered n (eval c)).trans
    ((solve_ok h _ _ _ b).trans (problem_ok _ _ _ _))

theorem uniqueness {D : Domain} (h : IncludesRows D) (p : Single) (c : Code .num .num)
    (b : Binary (eval c)) {g : Count → Count} (k : Binary g)
    (same : ∀ n, g n = one ↔ means D p n (eval c)) (n : Count) :
    g n = eval (collect p c) n := by
  have e := (same n).trans (comprehension h p c b n).symm
  rcases alternative (k n) with left|left
  · rcases alternative (collection_binary p c n) with right|right
    · exact left.trans right.symm
    exact (Arithmetic.no_zero _ ((e.mpr right).symm.trans left)).elim
  exact left.trans (e.mp left).symm

theorem closed_under_definitions (p : Single) (c : Code .num .num) (b : Binary (eval c)) :
    ∃ g, written g ∧ Binary g ∧ ∀ n, g n = one ↔ means written p n (eval c) :=
  ⟨eval (collect p c),⟨_,fun _ => rfl⟩,collection_binary p c,
    comprehension written_include p c b⟩

end ReasonProblem.Arity
