import ReasonProof.Reuse

namespace ReasonProof.Reuse
open ReasonProblem.Structural
universe u v
variable {X : Type u} {C : Type v}
variable (start : X → Prop) (step : X → X → Prop) (holds : C → X → Prop)

theorem proves_member (c : C) :
    Best start step holds c ↔
    ∃ K, Stable start step holds K ∧ Below (Satisfies holds K) (holds c) := by
  refine ⟨fun h => ⟨_, best_stable start step holds, fun _ a => a c h⟩, ?_⟩
  intro h
  have p := (proves_iff start step holds _).mp h
  have b := best_stable start step holds
  apply (solution (pass_positive start step holds)
    (P := fun _ => True) (fun _ _ => True.intro) c).mpr
  exact ⟨fun x i => p x (fun d k => (b d k).1 x i),
    fun x y s a => p y (fun d k => (b d k).2 x y s a)⟩
end ReasonProof.Reuse

namespace ReasonProof.Table
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
open ReasonProblem.Structural ReasonProof.Reuse
universe u v
variable {X : Type u} {C : Type v}
abbrev Row (C : Type v) := C → Bool

structure Input (C : Type v) where
  bases : List (Row C)
  edges : List (Row C × Row C)

def reads (holds : C → X → Prop) (r : Row C) (x : X) :=
  ∀ c, r c = true ↔ holds c x

/-- Tables must describe exactly the possible initial observations and
the possible pairs of observations across a step. No history column. -/
structure Exact (start : X → Prop) (step : X → X → Prop)
    (holds : C → X → Prop) (m : Input C) : Prop where
  baseSound : ∀ r ∈ m.bases, ∃ x, start x ∧ reads holds r x
  baseFull : ∀ x, start x → ∃ r ∈ m.bases, reads holds r x
  stepSound : ∀ p ∈ m.edges, ∃ x y, step x y ∧ reads holds p.1 x ∧ reads holds p.2 y
  stepFull : ∀ x y, step x y → ∃ p ∈ m.edges, reads holds p.1 x ∧ reads holds p.2 y

def eligible (m : Input C) (ks : List C) (c : C) :=
  m.bases.all (fun r => r c) && m.edges.all (fun p => !(ks.all p.1) || p.2 c)

def run (m : Input C) : Nat → List C → List C
  | 0, ks => ks
  | n+1, ks =>
    let zs := ks.filter (eligible m ks)
    if zs.length = ks.length then ks else run m n zs

def solve (m : Input C) (ks : List C) := run m ks.length ks

abbrev claims (ks : List C) : C → Prop := fun c => c ∈ ks

variable {m : Input C} {start : X → Prop} {step : X → X → Prop} {holds : C → X → Prop}

/-- Direct Boolean/list checks isolate the ordinary implementation from
stronger dependencies of library lemmas with similar statements. -/
private theorem both (a b : Bool) : (a && b) = true ↔ a = true ∧ b = true := by
  cases a <;> cases b <;> decide

private theorem every (xs : List C) (p : C → Bool) :
    xs.all p = true ↔ ∀ x ∈ xs, p x = true := by
  induction xs with
  | nil => exact ⟨fun _ _ h => (List.not_mem_nil h).elim, fun _ => rfl⟩
  | cons x xs ih =>
    refine (both _ _).trans ⟨?_, fun h => ⟨h x (.head _), ih.mpr (fun i k => h i (.tail _ k))⟩⟩
    rintro ⟨a, b⟩ y k
    cases k with
    | head => exact a
    | tail _ mem => exact ih.mp b y mem

private theorem filter_facts (xs : List C) (p : C → Bool) :
    (xs.filter p).length ≤ xs.length ∧
    ((xs.filter p).length = xs.length → ∀ x ∈ xs, p x = true) ∧
    (∀ x ∈ xs, p x = true → x ∈ xs.filter p) := by
  induction xs with
  | nil => exact ⟨Nat.le_refl _, fun _ _ h => (List.not_mem_nil h).elim,
      fun _ h => (List.not_mem_nil h).elim⟩
  | cons a xs ih =>
    cases e : p a with
    | false =>
      have f : (a :: xs).filter p = xs.filter p := by
        rw [List.filter, e]
      rw [f]
      have lt := Nat.lt_succ_of_le ih.1
      refine ⟨Nat.le_of_lt lt, fun k => (Nat.ne_of_lt lt k).elim, ?_⟩
      intro x mem pos
      cases mem with
      | head => exact (Bool.false_ne_true (e.symm.trans pos)).elim
      | tail _ k => exact ih.2.2 x k pos
    | true =>
      have f : (a :: xs).filter p = a :: xs.filter p := by
        rw [List.filter, e]
      rw [f]
      refine ⟨Nat.succ_le_succ ih.1, ?_, ?_⟩
      · intro h x k
        cases k with
        | head => exact e
        | tail _ mem => exact ih.2.1 (Nat.succ.inj h) _ mem
      intro x k pos
      cases k with
      | head => exact .head _
      | tail _ mem => exact .tail _ (ih.2.2 x mem pos)

theorem full {r : Row C} {x : X} (h : reads holds r x) (ks : List C) :
    ks.all r = true ↔ Satisfies holds (claims ks) x :=
  (every ks r).trans ⟨fun e c k => (h c).mp (e c k), fun e c k => (h c).mpr (e c k)⟩

theorem implies (b c : Bool) : (!b || c) = true ↔ (b = true → c = true) := by
  cases b <;> cases c <;> decide

theorem passes (f : Exact start step holds m) (ks : List C) (c : C) :
    eligible m ks c = true ↔ Pass start step holds (claims ks) c := by
  unfold eligible
  refine (both _ _).trans ?_
  constructor
  · rintro ⟨base, advance⟩
    have base := (every _ _).mp base
    have advance := (every _ _).mp advance
    constructor
    · intro x i
      obtain ⟨r, mem, h⟩ := f.baseFull x i
      exact (h c).mp (base r mem)
    intro x y s old
    obtain ⟨p, mem, a, b⟩ := f.stepFull x y s
    exact (b c).mp ((implies ..).mp (advance p mem) ((full a ks).mpr old))
  rintro ⟨base, advance⟩
  constructor
  · apply (every _ _).mpr
    intro r mem
    obtain ⟨x, i, h⟩ := f.baseSound r mem
    exact (h c).mpr (base x i)
  apply (every _ _).mpr
  intro p mem
  obtain ⟨x, y, s, a, b⟩ := f.stepSound p mem
  exact (implies ..).mpr fun e => (b c).mpr (advance x y s ((full a ks).mp e))

theorem correct (f : Exact start step holds m) (n : Nat) (ks : List C)
    (bound : ks.length ≤ n) (keep : Below (Best start step holds) (claims ks)) :
    Stable start step holds (claims (run m n ks)) ∧
      Below (Best start step holds) (claims (run m n ks)) := by
  induction n generalizing ks with
  | zero =>
    refine ⟨?_, keep⟩
    have e := List.eq_nil_of_length_eq_zero (Nat.eq_zero_of_le_zero bound)
    subst ks
    exact fun c h => (List.not_mem_nil h).elim
  | succ n ih =>
    have fs := filter_facts ks (eligible m ks)
    rw [run]
    split
    · rename_i e
      exact ⟨fun c k => (passes f ks c).mp (fs.2.1 e c k), keep⟩
    · rename_i e
      have lt := Nat.lt_of_le_of_ne (fs.1) e
      apply ih _ (Nat.le_of_lt_succ (Nat.lt_of_lt_of_le lt bound))
      exact fun c h => fs.2.2 c (keep c h) ((passes f ks c).mpr
        (pass_positive start step holds keep c (best_stable start step holds c h)))

/-- Exactly the goals provable by retaining some conjunction of supplied
claims. Every possible selection is covered, including the empty one. -/
theorem decides (f : Exact start step holds m) (ks : List C) (cover : ∀ c, c ∈ ks) (c : C) :
    c ∈ solve m ks ↔
    ∃ K, Stable start step holds K ∧ Below (Satisfies holds K) (holds c) := by
  have h := correct f ks.length ks (Nat.le_refl _) (fun d _ => cover d)
  exact Iff.trans ⟨greatest start step holds h.1 c, h.2 c⟩ (proves_member start step holds c)

end ReasonProof.Table
