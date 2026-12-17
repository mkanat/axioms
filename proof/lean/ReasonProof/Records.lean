import ReasonProof.Reuse

/-!
What can an invariant prove if it may depend only on a specified record?
Agreement is a rule of inference about the proposed proof. It is never an
operation for changing the Observer's decisions.
-/
namespace ReasonProof.Records
open ReasonProblem.Structural Reuse
universe u v
variable {X : Type u} {C : Type v}
variable (read : C → X → Prop) (step : X → X → Prop)

/-- All recorded answers agree. This requires no decision procedure. -/
def Same (x y : X) := ∀ c, read c x ↔ read c y

theorem refl (x : X) : Same read x x := fun _ => Iff.rfl

theorem trans {x y z : X} (p : Same read x y) (q : Same read y z) :
    Same read x z := fun c => (p c).trans (q c)

def Uses (P : X → Prop) := ∀ x y, Same read x y → P x → P y

/-- The record may be used in any way that respects agreement, including
by a disjunction. The goal itself need not be part of the record. -/
def ProofOf (start goal : X → Prop) :=
  ∃ P, Uses read P ∧ Below start P ∧ (∀ x y, P x → step x y → P y) ∧ Below P goal

def Allow (x y : X) := step x y ∨ Same read x y

/-- One exact criterion for a specified starting condition and goal. -/
theorem proof_iff (start goal : X → Prop) :
    ProofOf read step start goal ↔ Below (Reached start (Allow read step)) goal := by
  refine Iff.trans ?_ (safe_iff start (Allow read step) goal).symm
  constructor
  · rintro ⟨P, r, b, k, g⟩
    exact ⟨P, b, fun x y h e => e.elim (k x y h) (fun s => r x y s h), g⟩
  rintro ⟨P, b, k, g⟩
  exact ⟨P, fun x y a h => k x y h (.inr a), b, fun x y h s => k x y h (.inl s), g⟩

theorem sound {start goal : X → Prop} (p : ProofOf read step start goal) :
    Below (Reached start step) goal := by
  obtain ⟨_, _, b, k, g⟩ := p
  exact fun x h => g x (reuse start step b k x h)

/-- This predicate is about the observable results of genuine steps. -/
def Seen (start : X → Prop) (x : X) := ∃ y, Reached start step y ∧ Same read y x

theorem visible (start : X → Prop) : Uses read (Seen read step start) :=
  fun _ _ e ⟨z, r, h⟩ => ⟨z, r, trans read h e⟩

theorem seen (start : X → Prop) : Below (Reached start step) (Seen read step start) :=
  fun x h => ⟨x, h, refl read _⟩

/-- No loss for *any* choice of starting cases and goal read from the record. -/
def Enough :=
  ∀ start goal, Uses read goal → Below (Reached start step) goal → ProofOf read step start goal

/-- A purported next observation from another situation with the same record
must be attainable from this one. Zero or several genuine steps are allowed. -/
def Match :=
  ∀ x y z, Same read x y → step y z → Seen read step (fun w => w = x) z

theorem extend {start : X → Prop} {x : X} (h : Reached start step x) :
    Below (Reached (fun w => w = x) step) (Reached start step) :=
  reuse _ _ (fun _ e => e.symm ▸ h) (fun _ _ => continueAt _ _)

theorem enough_iff : Enough read step ↔ Match read step := by
  constructor
  · intro all x y z eq s
    let start := fun w => w = x
    obtain ⟨P, r, b, k, g⟩ :=
      all start (Seen read step start) (visible read step start) (seen read step start)
    exact g z (k y z (r x y eq (b x rfl)) s)
  intro follow start goal obs holds
  refine ⟨Seen read step start, visible read step start,
    fun x i => seen read step start x (beginAt _ _ i), ?_, ?_⟩
  · rintro y z ⟨x, h, e⟩ s
    obtain ⟨w, a, b⟩ := follow x y z e s
    exact ⟨w, extend step h w a, b⟩
  rintro x ⟨w, h, e⟩
  exact obs w x e (holds w h)

/-- A second formulation. Agreement now must imply agreement on exactly
which records can occur later, including the current one. -/
def Future (x : X) := Seen read step (fun w => w = x)

theorem future_iff : Enough read step ↔
    ∀ x y, Same read x y → ∀ z, Future read step x z ↔ Future read step y z := by
  constructor
  · intro all
    have includeFuture : ∀ x y, Same read x y → Below (Future read step x) (Future read step y) := by
      intro x y e
      let start := fun w => w = y
      obtain ⟨P, r, b, k, g⟩ :=
        all start (Seen read step start) (visible read step start) (seen read step start)
      have fromX : P x := r y x (fun c => (e c).symm) (b y rfl)
      have p : Below (Reached (fun w => w = x) step) P :=
        reuse _ _ (fun _ eq => eq.symm ▸ fromX) k
      rintro z ⟨w, h, d⟩
      exact g z (r w z d (p w h))
    exact fun x y e z =>
      ⟨includeFuture x y e z, includeFuture y x (fun c => (e c).symm) z⟩
  intro eq
  apply (enough_iff read step).mpr
  intro x y z e s
  exact (eq x y e z).mpr ⟨z, continueAt _ _ (beginAt _ _ rfl) s, refl _ _⟩

end ReasonProof.Records
