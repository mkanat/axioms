import ReasonProblem.Logic.Structural

/-! Validity of a repeated argument. Predicates here belong to a proof.
The description of a situation can be its present observable facts. -/
namespace ReasonProof.Reuse
open ReasonProblem.Structural
universe u v
variable {X : Type u} {C : Type v}
variable (start : X → Prop) (step : X → X → Prop)

def advance (A : X → Prop) (x : X) :=
  start x ∨ ∃ y, A y ∧ step y x

theorem advance_positive : Positive (advance start step) :=
  fun {_ _} sub _ h => h.elim Or.inl fun ⟨y, k, s⟩ => .inr ⟨y, sub y k, s⟩

abbrev Reached := Forced (advance start step)

theorem beginAt {x : X} (h : start x) : Reached start step x :=
  closed (advance_positive start step) _ (.inl h)

theorem continueAt {x y : X} (prior : Reached start step x) (edge : step x y) :
    Reached start step y :=
  closed (advance_positive start step) _ (.inr ⟨x, prior, edge⟩)

theorem reuse {P : X → Prop} (base : Below start P)
    (preserve : ∀ x y, P x → step x y → P y) :
    Below (Reached start step) P :=
  invariant (advance_positive start step)
    (fun y h => h.elim (base y) (fun ⟨x, b, e⟩ => preserve x y b e))

theorem safe_iff (goal : X → Prop) :
    Below (Reached start step) goal ↔
      ∃ P : X → Prop, Below start P ∧ (∀ x y, P x → step x y → P y) ∧ Below P goal :=
  ⟨fun h => ⟨_, fun _ => beginAt start step, fun _ _ => continueAt start step, h⟩,
   fun ⟨_, a, p, g⟩ x h => g x (reuse start step a p x h)⟩

variable (holds : C → X → Prop)

/-- Each c is one proposed assertion in the given vocabulary. -/
def Satisfies (K : C → Prop) (x : X) :=
  ∀ c, K c → holds c x

/-- All the initial and step checks required for a single new assertion. -/
def Pass (K : C → Prop) (c : C) :=
  (∀ x, start x → holds c x) ∧ (∀ x y, step x y → Satisfies holds K x → holds c y)

theorem pass_positive : Positive (Pass start step holds) :=
  fun {_ _} h _ w => ⟨w.1, fun x y s a => w.2 x y s (fun c k => a c (h c k))⟩

abbrev Stable (K : C → Prop) := Below K (Pass start step holds K)

/-- The greatest jointly preserved selection. No inspection of a run. -/
abbrev Best := Supported (Pass start step holds) (fun _ => True)

theorem best_stable : Stable start step holds (Best start step holds) :=
  justified (pass_positive start step holds)

theorem greatest {K : C → Prop} (h : Stable start step holds K) :
    Below K (Best start step holds) :=
  fun _ k => ⟨K, fun _ _ => True.intro, h, k⟩

theorem maintained {K : C → Prop} (h : Stable start step holds K) :
    Below (Reached start step) (Satisfies holds K) :=
  reuse start step
    (fun x i c k => (h c k).1 x i)
    (fun x y a s c k => (h c k).2 x y s a)

theorem proves_iff (goal : X → Prop) :
    (∃ K, Stable start step holds K ∧ Below (Satisfies holds K) goal) ↔
    Below (Satisfies holds (Best start step holds)) goal :=
  ⟨fun ⟨_, h, g⟩ x a => g x (fun c k => a c (greatest start step holds h c k)),
   fun g => ⟨_, best_stable start step holds, g⟩⟩

/-- A failure can rely on prior removals. A step witness must meet every
candidate assertion unless that assertion was already ruled out. -/
def Reject (out : C → Prop) (c : C) :=
  (∃ x, start x ∧ ¬holds c x) ∨
    ∃ x y, step x y ∧ (∀ d, holds d x ∨ out d) ∧ ¬holds c y

theorem reject_positive : Positive (Reject start step holds) :=
  fun {_ _} h _ k => k.elim Or.inl fun ⟨x, y, s, f, b⟩ =>
    .inr ⟨x, y, s, fun d => (f d).elim Or.inl (fun a => .inr (h d a)), b⟩

abbrev Out := Forced (Reject start step holds)

theorem out_sound (c : C) (h : Out start step holds c) :
    ¬Best start step holds c := by
  apply invariant (reject_positive start step holds)
    (P := fun d => ¬ Best start step holds d) _ c h
  intro d fail kept
  have good := best_stable start step holds d kept
  exact fail.elim
    (fun ⟨x, i, f⟩ => f (good.1 x i))
    (fun ⟨x, y, s, t, f⟩ => f (good.2 x y s (fun e k => (t e).elim id (fun n => (n k).elim))))

/-- If every candidate is either kept and checked or excluded by a
justified removal, the result is exact. -/
def Accounts (K : C → Prop) := ∀ c, K c ∨ Out start step holds c

theorem best_within {K : C → Prop} (h : Accounts start step holds K) :
    Below (Best start step holds) K :=
  fun c k => (h c).elim id (fun e => (out_sound start step holds c e k).elim)

theorem certified {K : C → Prop} (h : Accounts start step holds K)
    (a : Stable start step holds K) (c : C) :
    K c ↔ Best start step holds c :=
  ⟨greatest start step holds a c, best_within start step holds h c⟩

theorem no_proof {K : C → Prop} (h : Accounts start step holds K)
    {goal : X → Prop} (x : X) (hx : Satisfies holds K x) (bad : ¬ goal x) :
    ¬∃ S, Stable start step holds S ∧ Below (Satisfies holds S) goal :=
  fun g => bad ((proves_iff start step holds goal).mp g x
    (fun c k => hx c (best_within start step holds h c k)))

end ReasonProof.Reuse
