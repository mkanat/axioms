import ReasonProblem.Finite.Build

/-! Answer order and equality by finite traversals. Comparisons of
numeral descriptions do not ask for an identity test on individuals. -/
namespace ReasonProblem.Quantity
open Current Arithmetic CollectionOrderSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def prior := Attach.recOn zero (fun i _ => i)
theorem prior_zero : prior zero = zero := rfl
theorem prior_next (i : Count) : prior (next i) = i :=
  Attach.continue_at (P := fun _ => Count) zero (fun i _ => i) i

def cut (x y : Count) := Attach.iterate x prior y
theorem cut_step (x : Count) : ∀ y, cut x (next y) = cut (prior x) y :=
  Attach.every (fun y => cut x (next y) = cut (prior x) y) rfl
    (fun _ h => congrArg prior h)

theorem cut_both (x y : Count) : cut (next x) (next y) = cut x y := by
  rw [cut_step, prior_next]

theorem cut_all (x : Count) : cut zero x = zero :=
  Attach.every (fun y => cut zero y = zero) rfl
    (fun _ h => (congrArg prior h).trans prior_zero) x

theorem cut_sum (r : Count) : ∀ x, cut (plus x r) x = r :=
  Attach.every (fun x => cut (plus x r) x = r) rfl (fun _ h => (cut_both _ _).trans h)

theorem cut_zero : ∀ y x, cut x y = zero ↔ x ≤ₙ y := by
  apply Attach.every (fun y => ∀ x, cut x y = zero ↔ x ≤ₙ y)
  · exact fun x => ⟨fun h => (show x = zero from h).symm ▸ le_self _,zero_iff⟩
  intro y ih x
  rcases split x with rfl|⟨i,rfl⟩
  · exact ⟨fun _ => first _,fun _ => cut_all _⟩
  rw [cut_both]
  exact ⟨fun h => ((ih _).mp h).raise,fun h => (ih _).mpr h.lower⟩

def isFirst (x : Count) := Attach.iterate true (fun _ => false) x

theorem first_test (x : Count) : isFirst x = true ↔ x = zero := by
  rcases split x with rfl|⟨i,rfl⟩
  · exact ⟨fun _ => rfl,fun _ => rfl⟩
  exact ⟨fun h => (Bool.false_ne_true h).elim,fun h => (no_zero i h).elim⟩

def below (x y : Count) := isFirst (cut x y)
def agrees (x y : Count) := below x y && below y x
def less (x y : Count) := below (next x) y

theorem below_iff (x y : Count) : below x y = true ↔ x ≤ₙ y :=
  (first_test _).trans (cut_zero _ _)

theorem less_iff (x y : Count) : less x y = true ↔ x <ₙ y := below_iff _ _

theorem both_iff (a b : Bool) : (a && b) = true ↔ a = true ∧ b = true := by
  cases a
  · exact ⟨fun h => (Bool.false_ne_true h).elim,fun h => h.1⟩
  exact ⟨fun h => ⟨rfl,h⟩,fun h => h.2⟩

theorem one_iff (a b : Bool) : (a || b) = true ↔ a = true ∨ b = true := by
  cases a
  · exact ⟨.inr,fun h => h.resolve_left Bool.false_ne_true⟩
  exact ⟨fun _ => .inl rfl,fun _ => rfl⟩

theorem negate_iff (a : Bool) : (!a) = true ↔ ¬ a = true := by
  cases a
  · exact ⟨fun _ => Bool.false_ne_true,fun _ => rfl⟩
  exact ⟨fun h => (Bool.false_ne_true h).elim,fun h => (h rfl).elim⟩

theorem same_answer {a b : Bool} (h : a = true ↔ b = true) : a = b := by
  cases a <;> cases b
  · rfl
  · exact h.mpr rfl
  · exact (h.mp rfl).symm
  · rfl

theorem agrees_iff (x y : Count) : agrees x y = true ↔ x = y :=
  (both_iff _ _).trans ⟨fun h => ((below_iff _ _).mp h.1).same ((below_iff _ _).mp h.2),
    by rintro rfl; exact ⟨(below_iff _ _).mpr (le_self _),(below_iff _ _).mpr (le_self _)⟩⟩

end ReasonProblem.Quantity

namespace ReasonProblem.Instructions
open Current Quantity Selection CollectionOrderSyntax Script Written
variable {s : Kind} {p q : Value s → Bool} {m n : Value s → Count}

def and (a : Asks s p) (b : Asks s q) : Asks s (fun x => p x && q x) :=
  (conditional a b (givenAnswer s false)).also (fun x => by dsimp only; cases p x <;> rfl)

def or (a : Asks s p) (b : Asks s q) : Asks s (fun x => p x || q x) :=
  (conditional a (givenAnswer s true) b).also (fun x => by dsimp only; cases p x <;> rfl)

def negate (a : Asks s p) : Asks s (fun x => !(p x)) :=
  (conditional a (givenAnswer s false) (givenAnswer s true)).also
    (fun x => by dsimp only; cases p x <;> rfl)

def previousNumber (a : Makes s n) : Makes s (fun x => prior (n x)) :=
  repeatFor (t := .num) (step := fun _ i _ => i) a (value s zero) (index _ _)

def reduce (a : Makes s m) (b : Makes s n) : Makes s (fun x => cut (m x) (n x)) :=
  iterateFor (t := .num) (step := fun _ => prior) b a (previousNumber (result _ _))

def atStart (a : Makes s n) : Asks s (fun x => isFirst (n x)) :=
  (iterateFor (step := fun _ _ => reply false) a (givenAnswer s true)
    (givenAnswer _ false)).also (fun x => by
      dsimp only
      rcases Arithmetic.split (n x) with e|⟨r,e⟩ <;> rw [e] <;> rfl)

def le (a : Makes s m) (b : Makes s n) : Asks s (fun x => below (m x) (n x)) :=
  atStart (reduce a b)

def eq (a : Makes s m) (b : Makes s n) : Asks s (fun x => agrees (m x) (n x)) :=
  and (le a b) (le b a)

def lt (a : Makes s m) (b : Makes s n) : Asks s (fun x => less (m x) (n x)) :=
  le (more a) b

/-- Evaluate the argument once. It can itself be a call to a stored rule. -/
def double (a : Makes s n) : Makes s (fun x => twice (n x)) :=
  (add (use .num) (use .num)).after a

def push (b : Asks s p) (a : Makes s n) : Makes s (fun x => front (p x) (n x)) :=
  conditional b (more (double a)) (double a)

def firstAnswer : Asks .num head := by
  refine ⟨.branch (.thenDo (instanceCode Examples.halfProof) .right)
    (.second .skip) (.first .skip),?_⟩
  intro x
  let q := (eval (instanceCode Examples.halfProof) x).2
  change Sum.elim (fun _ => reply false) (fun _ => reply true) q =
    reply (Sum.elim (fun _ => false) (fun _ => true) q)
  cases q <;> rfl

def inspect (i : Makes s m) (a : Makes s n) : Asks s (fun x => member (m x) (n x)) :=
  firstAnswer.after (iterateFor (t := .num) (step := fun _ => rest) i a
    ((written Examples.halve).after (result _ _)))

end ReasonProblem.Instructions
