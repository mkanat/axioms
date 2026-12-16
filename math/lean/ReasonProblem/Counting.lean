import Mathlib.Data.Fintype.Option
import Mathlib.Logic.Equiv.Prod
import Mathlib.Logic.Equiv.Option
import Mathlib.Data.Fintype.Pigeonhole

/-!
# What can one learn by registering each Creation?

A history here records only Creation, beginning with no individual Entities.
Each step retains all old individuals and adjoins one fresh individual, with
arbitrary new names. Similarity decisions are forgotten. CountingSpace
checks realizability against the space paper, including the old decisions.

A register records one event by applying a fixed map to its current state.
It receives no names or other information. These maps are mathematical tests
of a history, not new instructions or free memory for the Observer.
-/

namespace ReasonProblem.Counting
universe u

/-- The equivalence records the old labels and the one new label. -/
inductive History : Type → Type 1 where
  | start : History Empty
  | add {A B : Type} (past : History A) (names : B ≃ Option A) : History B

variable {A B : Type}

def History.run {X : Type u} (z : X) (f : X → X) : {A : Type} → History A → X
  | _, .start => z
  | _, .add h _ => f (h.run z f)

/-- Cancellation works even when the newest two individuals are not paired
with each other. In that case one reroutes the two affected pairs. -/
theorem agree {X : Type u} (z : X) (f : X → X) (h : History A) (k : History B)
    (e : A ≃ B) : h.run z f = k.run z f := by
  induction h generalizing B with
  | start =>
    cases k with
    | start => rfl
    | add _ b => exact (e.symm (b.symm none)).elim
  | add h a ih =>
    cases k with
    | start => exact (e (a.symm none)).elim
    | add k b =>
      exact congrArg f (ih k (a.symm.trans (e.trans b)).removeNone)

/-- Delay the old register by one event. -/
def delay {X : Type} (z : X) (f : X → X) : Option X → Option X
  | none => some z
  | some x => some (f x)

theorem delayed {X : Type} (z : X) (f : X → X) (h : History A) :
    delay z f (h.run none (delay z f)) = some (h.run z f) := by
  induction h with
  | start => rfl
  | add h a ih =>
    change delay z f (delay z f (h.run none (delay z f))) = some (f (h.run z f))
    rw [ih]
    rfl

/-- A single finite register tailored to h recognizes its count among
*all* histories, with no upper bound on the length of the other history. -/
theorem recognizes (h : History A) :
    ∃ (X : Type) (_ : Fintype X) (z : X) (f : X → X),
      ∀ {B : Type} (k : History B), h.run z f = k.run z f ↔ Nonempty (A ≃ B) := by
  induction h with
  | start =>
    refine ⟨Bool, inferInstance, false, fun _ => true, ?_⟩
    intro B k
    cases k with
    | start => exact iff_of_true rfl ⟨Equiv.refl _⟩
    | add _ b =>
      exact iff_of_false Bool.false_ne_true (fun ⟨e⟩ => (e.symm (b.symm none)).elim)
  | add h a ih =>
    obtain ⟨X, inst, z, f, ok⟩ := ih
    refine ⟨Option X, inferInstance, none, delay z f, ?_⟩
    intro B k
    refine ⟨?_, fun ⟨e⟩ => agree _ _ _ _ e⟩
    cases k with
    | start =>
      change delay z f (h.run none (delay z f)) = none → _
      rw [delayed]
      simp
    | add k b =>
      intro eq
      change delay z f (h.run none (delay z f)) = delay z f (k.run none (delay z f)) at eq
      rw [delayed, delayed] at eq
      obtain ⟨e⟩ := (ok k).mp (Option.some.inj eq)
      exact ⟨a.trans ((Equiv.optionCongr e).trans b.symm)⟩

theorem matching_iff (h : History A) (k : History B) :
    Nonempty (A ≃ B) ↔
      ∀ (X : Type) [Fintype X] (z : X) (f : X → X), h.run z f = k.run z f := by
  refine ⟨fun ⟨e⟩ _ _ _ _ => agree _ _ _ _ e, fun all => ?_⟩
  obtain ⟨X, inst, z, f, ok⟩ := recognizes h
  exact (ok k).mp (@all X inst z f)

/-- Forget names and the order of creation. -/
def matching : Setoid (Σ A : Type, History A) where
  r h k := Nonempty (h.1 ≃ k.1)
  iseqv := ⟨fun _ => ⟨Equiv.refl _⟩, fun ⟨e⟩ => ⟨e.symm⟩,
    fun ⟨e⟩ ⟨g⟩ => ⟨e.trans g⟩⟩

def Count := Quotient matching

def count (h : History A) : Count := Quotient.mk matching ⟨A, h⟩

theorem count_eq (h : History A) (k : History B) :
    count h = count k ↔ Nonempty (A ≃ B) := ⟨Quotient.exact, fun e => Quotient.sound e⟩

def zero := count .start

def next : Count → Count :=
  Quotient.lift (s := matching) (fun h => count (.add h.2 (Equiv.refl _))) (by
    rintro h k ⟨e⟩
    exact (count_eq _ _).mpr ⟨Equiv.optionCongr e⟩)

theorem step (h : History A) (a : B ≃ Option A) :
    count (.add h a) = next (count h) := (count_eq _ _).mpr ⟨a⟩

theorem next_ne_zero (x : Count) : next x ≠ zero := by
  refine Quotient.inductionOn x ?_
  rintro ⟨A, h⟩ eq
  obtain ⟨e⟩ := (count_eq (.add h (Equiv.refl _)) .start).mp eq
  exact (e none).elim

theorem cancel : Function.Injective next := by
  intro x y
  refine Quotient.inductionOn₂ x y ?_
  rintro ⟨A, h⟩ ⟨B, k⟩ eq
  obtain ⟨e⟩ := (count_eq (.add h (Equiv.refl _)) (.add k (Equiv.refl _))).mp eq
  exact (count_eq h k).mpr ⟨e.removeNone⟩

/-- Induction comes from the finite generation of histories. -/
theorem induction (P : Count → Prop) (base : P zero)
    (more : ∀ x, P x → P (next x)) (x : Count) : P x := by
  refine Quotient.inductionOn x ?_
  rintro ⟨A, h⟩
  change P (count h)
  induction h with
  | start => exact base
  | add h a ih => rw [step]; exact more _ ih

def iterate {X : Type u} (z : X) (f : X → X) : Count → X :=
  Quotient.lift (s := matching) (fun h => h.2.run z f) (by
    rintro h k ⟨e⟩
    exact agree z f _ _ e)

theorem iterate_next {X : Type u} (z : X) (f : X → X) (x : Count) :
    iterate z f (next x) = f (iterate z f x) :=
  Quotient.inductionOn x (fun _ => rfl)

/-- Each initial value and update rule defines exactly one map on counts. -/
theorem recursion {X : Type u} (z : X) (f : X → X) :
    ∃! g : Count → X, g zero = z ∧ ∀ x, g (next x) = f (g x) := by
  refine ⟨iterate z f, ⟨rfl, iterate_next z f⟩, ?_⟩
  rintro g ⟨base, more⟩
  funext x
  induction x using induction with
  | base => exact base
  | more x ih => rw [more, ih, iterate_next]

/-- A register retains the entire count exactly when no update of a
reachable state returns to the initial state and no two different reachable
states have the same update. Unreachable states are immaterial. -/
theorem exact_register {X : Type u} (z : X) (f : X → X) :
    Function.Injective (iterate z f) ↔
      (∀ x, f (iterate z f x) ≠ z) ∧
      Set.InjOn f (Set.range (iterate z f)) := by
  constructor
  · intro inj
    constructor
    · intro x h
      exact next_ne_zero x (inj ((iterate_next z f x).trans h))
    · rintro _ ⟨x, rfl⟩ _ ⟨y, rfl⟩ eq
      rw [← iterate_next z f x, ← iterate_next z f y] at eq
      exact congrArg _ (cancel (inj eq))
  rintro ⟨fresh, keep⟩ x
  induction x using induction with
  | base =>
    intro y
    induction y using induction with
    | base => exact fun _ => rfl
    | more y _ =>
      rw [iterate_next]
      exact fun h => (fresh y h.symm).elim
  | more x ih =>
    intro y
    rw [iterate_next]
    induction y using induction with
    | base => exact fun h => (fresh x h).elim
    | more y _ =>
      rw [iterate_next]
      exact fun h => congrArg _ (ih (keep ⟨_, rfl⟩ ⟨_, rfl⟩ h))

/-- A proposed answer on histories gives a well-defined function on
counts precisely when matching histories always give equal answers. -/
theorem descends {X : Type u} (answer : {A : Type} → History A → X) :
    (∃! g : Count → X, ∀ {A : Type} (h : History A), g (count h) = answer h) ↔
      ∀ {A B : Type} (h : History A) (k : History B), (A ≃ B) → answer h = answer k := by
  constructor
  · rintro ⟨g, ok, _⟩ A B h k e
    rw [← ok h, ← ok k, (count_eq h k).mpr ⟨e⟩]
  intro ok
  refine ⟨Quotient.lift (s := matching) (fun h => answer h.2)
    (by rintro h k ⟨e⟩; exact ok h.2 k.2 e), fun _ => rfl, ?_⟩
  intro g hg
  funext x
  exact Quotient.inductionOn x fun h => hg h.2

def plus (x y : Count) := iterate y next x
def times (x y : Count) := iterate zero (plus y) x

theorem plus_next (x y : Count) : plus (next x) y = next (plus x y) :=
  iterate_next _ _ _

theorem times_next (x y : Count) : times (next x) y = plus y (times x y) :=
  iterate_next _ _ _

/-- A stock of roles can be put in one-to-one correspondence with the
individuals of a history. Roles do not create Entities or form Collections. -/
def HasCount (A : Type) (x : Count) :=
  ∃ (B : Type) (h : History B), Nonempty (A ≃ B) ∧ x = count h

theorem HasCount.unique {x y : Count} (hx : HasCount A x) (hy : HasCount A y) :
    x = y := by
  obtain ⟨_, h, ⟨e⟩, rfl⟩ := hx
  obtain ⟨_, k, ⟨g⟩, rfl⟩ := hy
  exact (count_eq h k).mpr ⟨e.symm.trans g⟩

theorem HasCount.rename {x : Count} (e : A ≃ B) (h : HasCount B x) : HasCount A x := by
  obtain ⟨C, k, ⟨g⟩, rfl⟩ := h
  exact ⟨C, k, ⟨e.trans g⟩, rfl⟩

theorem HasCount.more {x : Count} (hx : HasCount A x) : HasCount (Option A) (next x) := by
  obtain ⟨B, h, ⟨e⟩, rfl⟩ := hx
  exact ⟨Option B, .add h (Equiv.refl _), ⟨Equiv.optionCongr e⟩, rfl⟩

def moveFresh (A B : Type) : Option A ⊕ B ≃ Option (A ⊕ B) where
  toFun
    | .inl none => none
    | .inl (some a) => some (.inl a)
    | .inr b => some (.inr b)
  invFun
    | none => .inl none
    | some (.inl a) => .inl (some a)
    | some (.inr b) => .inr b
  left_inv := by rintro ((_ | _) | _) <;> rfl
  right_inv := by rintro (_ | (_ | _)) <;> rfl

/-- Addition counts disjoint roles, even if both inputs use the same names. -/
theorem disjoint {x y : Count} (hx : HasCount A x) (hy : HasCount B y) :
    HasCount (A ⊕ B) (plus x y) := by
  obtain ⟨C, h, ⟨e⟩, rfl⟩ := hx
  apply HasCount.rename (Equiv.sumCongr e (Equiv.refl B))
  clear e
  induction h with
  | start => exact HasCount.rename (Equiv.emptySum _ _) hy
  | add h a ih =>
    rw [step, plus_next]
    exact HasCount.rename ((Equiv.sumCongr a (Equiv.refl B)).trans (moveFresh _ _)) ih.more

/-- Multiplication counts ordered pairs of roles. -/
theorem pairs {x y : Count} (hx : HasCount A x) (hy : HasCount B y) :
    HasCount (A × B) (times x y) := by
  obtain ⟨C, h, ⟨e⟩, rfl⟩ := hx
  apply HasCount.rename (Equiv.prodCongr e (Equiv.refl B))
  clear e
  induction h with
  | start => exact ⟨Empty, .start, ⟨Equiv.emptyProd B⟩, rfl⟩
  | add h a ih =>
    rw [step, times_next]
    exact HasCount.rename ((Equiv.prodCongr a (Equiv.refl B)).trans optionProdEquiv)
      (disjoint hy ih)

/-- Compare with ordinary naturals only after constructing the system. -/
def standard : Count ≃ ℕ where
  toFun := iterate 0 Nat.succ
  invFun := Nat.rec zero (fun _ => next)
  left_inv := by
    intro x
    induction x using induction with
    | base => rfl
    | more x ih => rw [iterate_next]; exact congrArg next ih
  right_inv := by
    intro n
    induction n with
    | zero => rfl
    | succ n ih => exact (iterate_next 0 Nat.succ _).trans (congrArg Nat.succ ih)

theorem standard_next (x : Count) : standard (next x) = Nat.succ (standard x) :=
  iterate_next _ _ _

theorem standard_plus (x y : Count) : standard (plus x y) = standard x + standard y := by
  induction x using induction with
  | base => exact (Nat.zero_add _).symm
  | more x ih => rw [plus_next, standard_next, ih, standard_next, Nat.succ_add]

theorem standard_times (x y : Count) : standard (times x y) = standard x * standard y := by
  induction x using induction with
  | base => exact (Nat.zero_mul _).symm
  | more x ih =>
    rw [times_next, standard_plus, ih, standard_next, Nat.succ_mul, Nat.add_comm]

/-- No fixed finite register distinguishes every count. -/
theorem collision {X : Type} [Fintype X] (z : X) (f : X → X) :
    ¬ Function.Injective (iterate z f) := by
  intro inj
  have := Finite.of_injective _ (inj.comp standard.symm.injective)
  exact not_finite ℕ

/-- An anonymous pair has a count, although it admits no distinguished
member invariant under every renaming. -/
theorem no_selection : ¬ ∃ a : Bool, ∀ e : Bool ≃ Bool, e a = a := by
  rintro ⟨a, h⟩
  have eq := h ⟨Bool.not, Bool.not, Bool.not_not, Bool.not_not⟩
  cases a <;> cases eq

end ReasonProblem.Counting
