import ReasonProof.Selection

/-! The local question for one candidate has a positive and a negative
certificate. At a failed step the old situation need only meet the retained
assertions. The search as a whole is an argument about all such certificates. -/
namespace ReasonProof.Reuse
open ReasonProblem.Structural
universe u v
variable {X : Type u} {C : Type v}
variable (start : X → Prop) (step : X → X → Prop) (holds : C → X → Prop)

def Miss (K : C → Prop) (c : C) :=
  (∃ x, start x ∧ ¬holds c x) ∨
  ∃ x y, step x y ∧ Satisfies holds K x ∧ ¬holds c y

def Remove (K : C → Prop) (c : C) (d : C) := K d ∧ d ≠ c

theorem smaller {K : C → Prop} {c : C} (kc : K c) : Smaller (Remove K c) K :=
  ⟨fun _ v => v.1, c, kc, fun h => h.2 rfl⟩

theorem excluded {K : C → Prop} (a : Accounts start step holds K) {c : C}
    (m : Miss start step holds K c) : Out start step holds c :=
  closed (reject_positive start step holds) c (m.elim Or.inl fun ⟨x, y, s, t, h⟩ =>
    .inr ⟨x, y, s, fun d => (a d).elim (fun k => .inl (t d k)) Or.inr, h⟩)

theorem shrink (same : ∀ c d : C, c = d ∨ c ≠ d)
    {K : C → Prop} (a : Accounts start step holds K) {c : C}
    (m : Miss start step holds K c) : Accounts start step holds (Remove K c) :=
  fun d => (a d).elim
    (fun k => (same d c).elim (fun e => .inr (e.symm ▸ excluded start step holds a m))
      (fun n => .inl ⟨k, n⟩)) Or.inr

/-- A group of indices is tested only if it can occur in this search. -/
def Prompt (K : C → Prop) := Reached (fun T => T = all C)
  (fun S T => ∃ c, S c ∧ Miss start step holds S c ∧ T = Remove S c) K

theorem initial : Prompt start step holds (all C) := beginAt _ _ rfl

theorem keep_accounts (same : ∀ c d : C, c = d ∨ c ≠ d) :
    Below (Prompt start step holds) (Accounts start step holds) :=
  reuse _ _
    (fun _ e => e.symm ▸ (show Accounts start step holds (all C) from
      fun _ => .inl True.intro))
    (fun _ _ a ⟨_, _, m, e⟩ => e.symm ▸ shrink start step holds same a m)

/-- What has to be settled by a complete local test. -/
def Tests :=
  ∀ K, Prompt start step holds K → ∀ c, K c →
    Pass start step holds K c ∨ Miss start step holds K c

theorem membership (same : ∀ c d : C, c = d ∨ c ≠ d) {K : C → Prop}
    (h : Prompt start step holds K) : ∀ c, K c ∨ ¬K c := by
  refine reuse (P := fun S => ∀ c, S c ∨ ¬S c) _ _ ?_ ?_ K h
  · exact fun _ e => e.symm ▸ (show ∀ d : C, all C d ∨ ¬all C d from fun _ => .inl True.intro)
  · rintro _ _ prev ⟨c, _, _, rfl⟩ d
    exact (prev d).elim
      (fun k => (same d c).elim (fun e => .inr fun w => w.2 e) (fun n => .inl ⟨k, n⟩))
      (fun n => .inr fun w => n w.1)

theorem all_or_miss (finite : Listed (all C)) (same : ∀ c d : C, c = d ∨ c ≠ d)
    (tests : Tests start step holds) {K : C → Prop} (h : Prompt start step holds K) :
    Stable start step holds K ∨ ∃ c, K c ∧ Miss start step holds K c := by
  have dec := membership start step holds same h
  have point : ∀ c, (K c → Pass start step holds K c) ∨ K c ∧ Miss start step holds K c :=
    fun c => (dec c).elim
      (fun k => (tests K h c k).elim (fun p => .inl (fun _ => p)) (fun m => .inr ⟨k, m⟩))
      (fun n => .inl (fun k => (n k).elim))
  exact (check point finite).elim (fun a => .inl fun c => a c True.intro)
    (fun ⟨c, _, k, m⟩ => .inr ⟨c, k, m⟩)

/-- Every result obtained by stopping after a complete successful round. -/
theorem order_independent (same : ∀ c d : C, c = d ∨ c ≠ d)
    {K : C → Prop} (p : Prompt start step holds K) (s : Stable start step holds K) :
    ∀ c, K c ↔ Best start step holds c :=
  certified start step holds (keep_accounts start step holds same _ p) s

/-- The argument covers every possible choice of the next failed check. -/
theorem solve (finite : Listed (all C)) (same : ∀ c d : C, c = d ∨ c ≠ d)
    (tests : Tests start step holds) (P : (C → Prop) → Prop)
    (done : ∀ K, Prompt start step holds K → Stable start step holds K → P K)
    (more : ∀ K, Prompt start step holds K → (∃ c, K c ∧ Miss start step holds K c) →
      (∀ c, K c → Miss start step holds K c → P (Remove K c)) → P K) :
    ∀ K, Prompt start step holds K → P K := by
  intro K
  refine descend _ finite (fun T => Prompt start step holds T → P T) ?_ K (fun _ _ => True.intro)
  intro S _ ih a
  exact (all_or_miss start step holds finite same tests a).elim (done S a)
    fun bad => more S a bad fun c k h =>
      ih _ (smaller k) (continueAt _ _ a ⟨c, k, h, rfl⟩)

theorem finds_best (finite : Listed (all C)) (same : ∀ c d : C, c = d ∨ c ≠ d)
    (tests : Tests start step holds) :
    ∃ K, Prompt start step holds K ∧ Stable start step holds K ∧
      ∀ c, K c ↔ Best start step holds c :=
  solve start step holds finite same tests (fun _ => ∃ K,
      Prompt start step holds K ∧ Stable start step holds K ∧
      ∀ c, K c ↔ Best start step holds c)
    (fun K p s => ⟨K, p, s, order_independent start step holds same p s⟩)
    (fun _ _ ⟨c, k, h⟩ next => next c k h) _ (initial start step holds)

end ReasonProof.Reuse
