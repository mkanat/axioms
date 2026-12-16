import ReasonProblem.Logic.Attach

/-! The logical content of compatibility. There is no total function on
unreachable states and no initial choice of representatives. All the
relations in these comparisons are variables of the proof. -/
namespace ReasonProblem.Answers
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {X M Q Y R Z : Type}

def Common (p : X → Q → Y → Prop) (g : X → Prop) :=
  ∀ q, ∃ y, ∀ x, g x → p x q y

def Reaches (k : X → M → Prop) := ∀ x, ∃ m, k x m

def Works (p : X → Q → Y → Prop) (k : X → M → Prop) :=
  ∀ x m, k x m → Common p (fun z => k z m)

def Correct (p : X → Q → Y → Prop) (k : X → M → Prop) (a : M → Q → Y → Prop) :=
  (∀ x m, k x m → ∀ q, ∃ y, a m q y) ∧
  (∀ x m, k x m → ∀ q y, a m q y → p x q y)

theorem groups (p : X → Q → Y → Prop) (k : X → M → Prop) :
    (∃ a, Correct p k a) ↔ Works p k := by
  constructor
  · rintro ⟨a,finish,ok⟩ x m h q
    obtain ⟨y,e⟩ := finish x m h q
    exact ⟨y,fun v g => ok v m g q y e⟩
  intro h
  exact ⟨fun m q y => ∀ x, k x m → p x q y,h,fun x _ g _ _ ok => ok x g⟩

/-- A state for a chosen group and one possible state per description.
Overlapping states avoid deciding membership in an arbitrary group. -/
def keep (g : X → Prop) (x : X) : Option X → Prop
  | none => g x
  | some y => x = y

theorem retains (g : X → Prop) : Reaches (keep g) := fun x => ⟨some x,rfl⟩

theorem compare {p : X → Q → Y → Prop} {h : X → R → Z → Prop}
    (possible : ∀ x r, ∃ z, h x r z) :
    (∀ (U : Type) (k : X → U → Prop), Reaches k → Works h k → Works p k) ↔
      ∀ g, (∃ x, g x) → Common h g → Common p g := by
  constructor
  · rintro all g ⟨x,hx⟩ compatible
    apply all _ (keep g) (retains _) _ x none hx
    rintro u (_|v) _
    · exact compatible
    intro r
    obtain ⟨z,e⟩ := possible v r
    exact ⟨z,fun w t => (show w = v from t).symm ▸ e⟩
  intro each _ k _ enough x m v
  exact each (fun w => k w m) ⟨x,v⟩ (enough x m v)

theorem row (f : X → Q → Y) (k : X → M → Prop) :
    Works (fun x q y => y = f x q) k ↔
      ∀ x z m, k x m → k z m → ∀ q, f x q = f z q := by
  constructor
  · intro enough x z m a b q
    obtain ⟨_,h⟩ := enough x m a q
    exact (h x a).symm.trans (h z b)
  exact fun h x m a q => ⟨f x q,fun z b => h x z m a b q⟩

theorem fixed (f : X → Q → Y) (k : X → M) :
    Works (fun x q y => y = f x q) (fun x r => k x = r) ↔
      ∀ x z, k x = k z → ∀ q, f x q = f z q :=
  (row _ _).trans ⟨fun h x z e => h x z _ e rfl,
    fun h x z _ i j => h x z (i.trans j.symm)⟩

/-- Multiple answers can prevent a least classification by equality. -/
def offered (x : Option Bool) : Unit → Bool → Prop :=
  fun _ y => (x = some false → y = false) ∧ (x = some true → y = true)

def together (x y : Option Bool) := Common offered (fun z => z = x ∨ z = y)

theorem overlap :
    together (some false) none ∧ together none (some true) ∧
    ¬together (some false) (some true) := by
  refine ⟨fun _ => ⟨false,?_⟩,fun _ => ⟨true,?_⟩,?_⟩
  · rintro _ (rfl|rfl) <;> exact ⟨fun _ => rfl,fun e =>
      congrArg (fun i : Option Bool => i.elim false id) e⟩
  · rintro _ (rfl|rfl) <;> exact ⟨fun e =>
      congrArg (fun i : Option Bool => i.elim true id) e,fun _ => rfl⟩
  intro t
  obtain ⟨_,h⟩ := t ()
  exact Bool.false_ne_true (((h _ (.inl rfl)).1 rfl).symm.trans ((h _ (.inr rfl)).2 rfl))

end ReasonProblem.Answers
