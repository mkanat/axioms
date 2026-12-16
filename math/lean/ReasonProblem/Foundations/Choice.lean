import ReasonProblem.Foundations.Problems

/-! Exactly what would be required to replace all the compatible groups
of results by a single function. No selection principle is postulated. -/
namespace ReasonProblem.Answers
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Selects :=
  ∀ {I Y : Type} (p : I → Y → Prop), (∀ i, ∃ y, p i y) → ∃ f : I → Y, ∀ i, p i (f i)

def Uniform :=
  ∀ {X M Q Y : Type} (p : X → Q → Y → Prop) (k : X → M),
    (∀ m, Common p (fun z => k z = m)) → ∃ f : M → Q → Y, ∀ x q, p x q (f (k x) q)

def OneState :=
  ∀ {Q Y : Type} (p : Unit → Q → Y → Prop), Common p (fun _ => True) →
    ∃ f : Unit → Q → Y, ∀ x q, p x q (f () q)

theorem from_selection : Selects → Uniform := by
  intro select X M Q Y p k h
  obtain ⟨f,e⟩ := select (fun i : M × Q => fun y => ∀ x, k x = i.1 → p x i.2 y)
    (fun i => h i.1 i.2)
  exact ⟨fun m q => f (m,q),fun x q => e (k x,q) x rfl⟩

theorem restrict : Uniform → OneState := by
  intro uniform Q Y p h
  apply uniform p (fun _ => ())
  intro _ q
  obtain ⟨y,e⟩ := h q
  exact ⟨y,fun x _ => e x trivial⟩

theorem requires_selection : OneState → Selects := by
  intro one I Y p h
  have g : Common (fun _ : Unit => p) (fun _ => True) := by
    intro i
    obtain ⟨y,e⟩ := h i
    exact ⟨y,fun _ _ => e⟩
  obtain ⟨f,v⟩ := one _ g
  exact ⟨f (),v ()⟩

theorem choice_iff : Uniform ↔ Selects :=
  ⟨requires_selection ∘ restrict,from_selection⟩

theorem one_iff : OneState ↔ Selects :=
  ⟨requires_selection,restrict ∘ from_selection⟩

/-- Any fixed finite list of roles, newest at none. -/
inductive Roles : Type → Prop where
  | empty : Roles Empty
  | more : Roles V → Roles (Option V)

theorem finite {I Y : Type} (a : Roles I) (p : I → Y → Prop)
    (h : ∀ i, ∃ y, p i y) : ∃ f : I → Y, ∀ i, p i (f i) := by
  induction a with
  | empty => exact ⟨Empty.elim,fun i => Empty.elim i⟩
  | @more V _ ih =>
    obtain ⟨f,k⟩ := ih (fun i => p (some i)) fun i => h (some i)
    obtain ⟨y,e⟩ := h none
    refine ⟨fun i => i.elim y f,?_⟩
    intro i
    cases i with
    | none => exact e
    | some i => exact k i

theorem finite_uniform {X M Q Y : Type} (states : Roles M) (requests : Roles Q)
    (p : X → Q → Y → Prop) (k : X → M)
    (g : ∀ m, Common p (fun z => k z = m)) :
    ∃ f : M → Q → Y, ∀ x q, p x q (f (k x) q) := by
  have row (m : M) : ∃ u : Q → Y, ∀ q x, k x = m → p x q (u q) :=
    finite requests (fun q y => ∀ x, k x = m → p x q y) (g m)
  obtain ⟨f,e⟩ := finite states (fun m (u : Q → Y) => ∀ q x, k x = m → p x q (u q)) row
  exact ⟨f,fun x q => e _ _ x rfl⟩

end ReasonProblem.Answers
