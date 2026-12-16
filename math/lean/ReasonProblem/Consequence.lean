import Mathlib.Data.List.Basic

/-! Consequence, definitions, and finite proofs by cases. -/
namespace ReasonProblem.Consequence
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
universe u v
variable {W : Type u} {V : Type v}

def Forces (r p : W → Prop) := ∀ w, r w → p w

theorem implication (r p q : W → Prop) :
    Forces (fun w => r w ∧ p w) q ↔ Forces r (fun w => p w → q w) :=
  ⟨fun h w a b => h w ⟨a,b⟩, fun h w a => h w a.1 a.2⟩

theorem universal (r : W → Prop) (p : W → V → Prop) :
    Forces r (fun w => ∀ x, p w x) ↔ ∀ x, Forces r (fun w => p w x) :=
  ⟨fun h x w a => h w a x, fun h w a x => h x w a⟩

/-- Adding a field to each admissible record preserves exactly the old
consequences iff no old possibility is lost. Uniqueness is stronger. -/
theorem conservative (r : W → Prop) (d : W → V → Prop) :
    (∀ p, Forces (fun z : W × V => r z.1 ∧ d z.1 z.2) (fun z => p z.1) ↔ Forces r p) ↔
      ∀ w, r w → ∃ v, d w v := by
  constructor
  · intro h
    exact (h (fun w => ∃ v, d w v)).mp fun z ok => ⟨z.2, ok.2⟩
  exact fun h _ => ⟨fun ok w rw => (h w rw).elim fun v dv => ok (w,v) ⟨rw,dv⟩,
    fun ok _ a => ok _ a.1⟩

theorem definition_rule (r : W → Prop) (d : W → V → Prop) :
    (∀ w, r w → ∃! v, d w v) ↔
      ∃! f : {w // r w} → V, ∀ w, d w.val (f w) := by
  classical
  constructor
  · intro h
    choose f hf using fun w : {w // r w} => h w.val w.property
    exact ⟨f, fun w => (hf w).1, fun g hg => funext fun w => (hf w).2 _ (hg w)⟩
  rintro ⟨f, ok, unique⟩ w rw
  let x : {w // r w} := ⟨w,rw⟩
  refine ⟨f x, ok x, ?_⟩
  intro v dv
  let g := fun y => if y = x then v else f y
  have hg : ∀ y, d y.val (g y) := by
    intro y
    unfold g
    split
    · subst y; exact dv
    · exact ok y
  simpa [g] using congrFun (unique g hg) x

/-- Complete classical answers and what follows from an incomplete record
have the same disjunction rule exactly for records with at most one completion. -/
theorem branch (r : W → Prop) :
    (∀ p q : W → Prop, Forces r (fun w => p w ∨ q w) → Forces r p ∨ Forces r q) ↔
      ∀ a b, r a → r b → a = b := by
  classical
  constructor
  · intro h a b ha hb
    rcases h (· = b) (· ≠ b) (fun w _ => Classical.em _) with all | none
    · exact all a ha
    · exact (none b hb rfl).elim
  intro unique p q disj
  by_cases ok : Forces r p
  · exact Or.inl ok
  right
  intro a ha
  exact (disj a ha).resolve_left fun pa => ok fun b hb => unique a b ha hb ▸ pa

/-- Two alternatives distinguish evidence of
a disjunction from a disjunction valid in every completion. -/
theorem undecided :
    Forces (fun _ : Bool => True) (fun b => b = true ∨ ¬ b = true) ∧
    ¬ Forces (fun _ : Bool => True) (· = true) ∧
    ¬ Forces (fun _ : Bool => True) (fun b => ¬ b = true) := by
  exact ⟨fun b _ => by cases b; exact .inr Bool.false_ne_true; exact .inl rfl, fun h => Bool.false_ne_true (h false trivial),
    fun h => h true trivial rfl⟩

variable {A : Type u}

inductive Formula (A : Type u) where
  | atom (a : A)
  | neg (p : Formula A)
  | both (p q : Formula A)

open Formula

def eval (v : A → Bool) : Formula A → Bool
  | atom a => v a
  | neg p => !(eval v p)
  | both p q => eval v p && eval v q

def support : Formula A → List A
  | atom a => [a]
  | neg p => support p
  | both p q => support p ++ support q

/-- The leaves read an answer already on the branch. Splits discharge
the two possible answers without committing to either one. -/
inductive Proof : List (A × Bool) → Formula A → Bool → Prop where
  | read {s a b} : (a,b) ∈ s → Proof s (atom a) b
  | flip {s p b} : Proof s p b → Proof s (neg p) (!b)
  | meet {s p q b c} : Proof s p b → Proof s q c → Proof s (both p q) (b && c)
  | casesOnAtom {s p b a} :
      Proof ((a,false)::s) p b → Proof ((a,true)::s) p b → Proof s p b

def Agrees (s : List (A × Bool)) (v : A → Bool) := ∀ a b, (a,b) ∈ s → v a = b

/-- Decompose a recorded occurrence without computing an index. -/
def caseOf (a : A) : List A → Prop
  | [] => False
  | x::r => a = x ∨ a ∈ r

theorem occurrence {s : List A} {a : A} (h : a ∈ s) : caseOf a s :=
  List.Mem.rec (motive := fun s _ => caseOf a s) (fun _ => .inl rfl)
    (fun _ _ h _ => .inr h) h

theorem sound {s : List (A × Bool)} {p : Formula A} {b : Bool} (h : Proof s p b)
    (v : A → Bool) (ok : Agrees s v) : eval v p = b := by
  induction h with
  | read mem => exact ok _ _ mem
  | flip _ ih => exact congrArg Bool.not (ih ok)
  | meet _ _ i j => exact congrArg₂ Bool.and (i ok) (j ok)
  | @casesOnAtom s p b a _ _ i j =>
    have extend : Agrees ((a,v a)::s) v := by
      intro c d mem
      rcases occurrence mem with eq | old
      · cases eq; rfl
      · exact ok _ _ old
    cases e : v a <;> rw [e] at extend
    · exact i extend
    · exact j extend

theorem leaf (p : Formula A) (s : List (A × Bool)) (v : A → Bool)
    (known : ∀ a ∈ support p, (a,v a) ∈ s) : Proof s p (eval v p) := by
  induction p with
  | atom a => exact .read (known a (.head _))
  | neg p ih => exact .flip (ih known)
  | both p q i j =>
    exact .meet (i fun a m => known a (List.mem_append_left _ m))
      (j fun a m => known a (List.mem_append_right _ m))

theorem split_readable [DecidableEq A] (p : Formula A) (b : Bool) (valid : ∀ v, eval v p = b)
    (todo : List A) (s : List (A × Bool)) (v : A → Bool)
    (known : ∀ a ∈ support p, a ∈ todo ∨ (a,v a) ∈ s) : Proof s p b := by
  induction todo generalizing s v with
  | nil =>
    rw [← valid v]
    exact leaf p s v fun a ha => (known a ha).resolve_left fun e => occurrence e
  | cons a rest ih =>
    have branch (c : Bool) : Proof ((a,c)::s) p b := by
      apply ih _ (fun x => if x = a then c else v x)
      intro x hx
      match decEq x a with
      | isTrue e =>
        rw [ite_eq_left e,e]
        exact Or.inr (.head _)
      | isFalse e =>
        rw [ite_eq_right e]
        rcases known x hx with mem | mem
        · have step : x = a ∨ x ∈ rest := occurrence mem
          exact Or.inl (step.resolve_left e)
        exact Or.inr (.tail _ mem)
    exact .casesOnAtom (branch false) (branch true)

theorem readable [DecidableEq A] (p : Formula A) (b : Bool) :
    Proof [] p b ↔ ∀ v, eval v p = b :=
  ⟨fun h v => sound h v (fun _ _ e => (show False from occurrence e).elim),
    fun h => split_readable p b h (support p) [] (fun _ => false) fun _ m => Or.inl m⟩

/- When letters are completely arbitrary objects, use classical equality
only for the comparison with the same result over all alphabets. -/
theorem branches (p : Formula A) (b : Bool) (valid : ∀ v, eval v p = b)
    (todo : List A) (s : List (A × Bool)) (v : A → Bool)
    (known : ∀ a ∈ support p, a ∈ todo ∨ (a,v a) ∈ s) : Proof s p b := by
  classical
  exact split_readable p b valid todo s v known

theorem complete (p : Formula A) (b : Bool) : Proof [] p b ↔ ∀ v, eval v p = b := by
  classical
  exact readable p b

theorem follows (p q : Formula A) :
    Proof [] (neg (both p (neg q))) true ↔
      Forces (fun v => eval v p = true) (fun v => eval v q = true) := by
  rw [complete]
  apply forall_congr'
  intro v
  simp only [eval]
  cases eval v p <;> cases eval v q <;> decide

end ReasonProblem.Consequence
