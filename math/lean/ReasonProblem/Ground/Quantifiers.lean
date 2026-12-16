import ReasonProblem.Ground.Expressions

/-! Transfer a quantifier by taking the witness currently under
consideration, in either direction. Never choose representatives
for an unbounded family. The arithmetic case is independent of
the clause for testing a predicate. -/
namespace ReasonProblem.Ground
open ReasonSpace ReasonSpace.Paper Current Written Questions Inscription
open Numerals (Numeral wrap)
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I J V W : Type} {a b : I}

variable {X Y : Type}

/-- Both directions needed for changing the range of a quantifier. -/
structure Range (p : X → Prop) (r : X → Y → Prop) : Prop where
  valid : ∀ {x y}, r x y → p x
  read : ∀ {x}, p x → ∃ y, r x y
  write : ∀ y, ∃ x, r x y

variable {p : X → Prop} {rel : X → Y → Prop} {f : X → Prop} {g : Y → Prop}

theorem Range.all (d : Range p rel) (h : ∀ x y, rel x y → (f x ↔ g y)) :
    (∀ x, p x → f x) ↔ ∀ y, g y := by
  constructor
  · intro u y
    obtain ⟨x,r⟩ := d.write y
    exact (h x y r).mp (u x (d.valid r))
  intro u x t
  obtain ⟨y,r⟩ := d.read t
  exact (h x y r).mpr (u y)

theorem Range.some (d : Range p rel) (h : ∀ x y, rel x y → (f x ↔ g y)) :
    (∃ x, p x ∧ f x) ↔ ∃ y, g y := by
  constructor
  · rintro ⟨x,t,k⟩
    obtain ⟨y,r⟩ := d.read t
    exact ⟨_,(h x y r).mp k⟩
  rintro ⟨y,k⟩
  obtain ⟨x,r⟩ := d.write y
  exact ⟨_,d.valid r,(h x y r).mpr k⟩

theorem numbers (ab : a ≠ b) : Range (Number a b) (Gives a b) :=
  ⟨Gives.number,Number.read,fun n => ⟨_,literal ab n⟩⟩
theorem questions (ab : a ≠ b) : Range (Question a b) (Contains a b) :=
  ⟨Contains.question,Question.read,fun w => ⟨_,written ab w⟩⟩

theorem extend {r : V → X} {u : V → Y} (h : ∀ i, rel (r i) (u i))
    {x : X} {y : Y} (e : rel x y) : ∀ i, rel (bind r x i) (bind u y i) := by
  intro i
  cases i with
  | none => exact e
  | some j => exact h j

def Available (a b : I) (m : Mode) (domain : Term I → Prop)
    (apply : Term I → Term I → Prop) :=
  ∃ rel : Term I → Writing → Prop, Range domain rel ∧
    ∀ z w, rel z w → ∀ n, apply z (useAt a b n) ↔ m.asks w n

variable {r : V → Term I} {u : V → Count} {d : W → Term I} {v : W → Writing}

theorem evaluate (ab : a ≠ b) (m : Mode) (domain : Term I → Prop)
    (apply : Term I → Term I → Prop)
    (φ : Form V W) (scope : φ.numerical ∨ Available a b m domain apply)
    (inputs : ∀ i, Gives a b (r i) (u i))
    (tests : ∀ j n, apply (d j) (useAt a b n) ↔ m.asks (v j) n) :
    Evaluate a b m domain apply φ r d ↔ m.holds φ u v := by
  induction φ with
  | empty => exact Iff.rfl
  | eq x y => exact m.congr (equation ab inputs x y)
  | test i x =>
    constructor
    · rintro ⟨t,h,k⟩
      rw [(computes ab inputs _ _).mp h] at k
      exact (tests i _).mp k
    exact fun h => ⟨_,(computes ab inputs _ _).mpr rfl,(tests i _).mpr h⟩
  | both _ _ l k =>
    exact m.congr (and_congr (l (scope.imp_left And.left) inputs tests)
      (k (scope.imp_left And.right) inputs tests))
  | either _ _ l k =>
    exact m.congr (or_congr (l (scope.imp_left And.left) inputs tests)
      (k (scope.imp_left And.right) inputs tests))
  | give _ _ l k =>
    exact imp_congr (l (scope.imp_left And.left) inputs tests)
      (k (scope.imp_left And.right) inputs tests)
  | all p h =>
    exact (numbers ab).all (f := fun x => Evaluate a b m domain apply p (bind r x) d)
      (g := fun y => m.holds p (bind u y) v) (fun x y e => h scope (extend inputs e) tests)
  | witness p h =>
    exact m.congr ((numbers ab).some (f := fun x => Evaluate a b m domain apply p (bind r x) d)
      (g := fun y => m.holds p (bind u y) v) (fun x y e => h scope (extend inputs e) tests))
  | every p h =>
    obtain ⟨rel,q,k⟩ := scope.resolve_left (fun h => h)
    refine q.all (f := fun x => Evaluate a b m domain apply p r (bind d x))
      (g := fun y => m.holds p u (bind v y)) (fun x y e => h (.inr ⟨rel,q,k⟩) inputs ?_)
    intro j n
    cases j with
    | none => exact k _ _ e n
    | some i => exact tests i n
  | someQ p h =>
    obtain ⟨rel,q,k⟩ := scope.resolve_left (fun h => h)
    refine m.congr (q.some (f := fun x => Evaluate a b m domain apply p r (bind d x))
      (g := fun y => m.holds p u (bind v y)) (fun x y e => h (.inr ⟨rel,q,k⟩) inputs ?_))
    intro j n
    cases j with
    | none => exact k _ _ e n
    | some i => exact tests i n

end ReasonProblem.Ground
