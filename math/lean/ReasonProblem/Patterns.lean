import ReasonProblem.FiniteSets

/-! An infinite statement about possible histories is separate from an
individual history. Test the exact strength of passing to coherent answers. -/
namespace ReasonProblem.HF
local infix:50 " ∈ₕ " => Mem
noncomputable section
open Classical

def view (P : Set ℕ) (n : ℕ) := pack ((Finset.range n).filter (· ∈ P))
@[simp] theorem read_view {i n : ℕ} {P : Set ℕ} :
    i ∈ₕ view P n ↔ i < n ∧ i ∈ P := by simp [view]

/-- No answers past the current bound, and agreement on common questions. -/
structure Pattern where
  code : ℕ → ℕ
  bounded : ∀ i n, i ∈ₕ code n → i < n
  stable : ∀ i n m, i < n → i < m → (i ∈ₕ code n ↔ i ∈ₕ code m)

def pattern (P : Set ℕ) : Pattern where
  code := view P
  bounded := fun _ _ h => (read_view.mp h).1
  stable := fun _ _ _ h g => by simp [h,g]

def answers (p : Pattern) : Set ℕ := {i | i ∈ₕ p.code (i+1)}

theorem read_pattern {p : Pattern} {i n : ℕ} : i ∈ₕ p.code n ↔ i < n ∧ i ∈ answers p := by
  constructor
  · intro h
    have lt := p.bounded i n h
    exact ⟨lt, (p.stable i n _ lt (Nat.lt_succ_self i)).mp h⟩
  exact fun ⟨lt,h⟩ => (p.stable i n _ lt (Nat.lt_succ_self i)).mpr h

theorem code_inj : Function.Injective Pattern.code := by
  rintro ⟨a,_,_⟩ ⟨b,_,_⟩ h
  change a = b at h
  cases h
  rfl

def all_patterns : Set ℕ ≃ Pattern where
  toFun := pattern
  invFun := answers
  left_inv := by
    intro P
    ext i
    change i ∈ₕ view P (i+1) ↔ _
    simp
  right_inv := by
    intro p
    have eq : view (answers p) = p.code := by
      funext n
      exact extensionality.mpr fun _ => read_view.trans read_pattern.symm
    exact code_inj eq

def internal (a : ℕ) : Set ℕ := {i | i ∈ₕ a}

/-- The exact class represented by single set codes. -/
theorem single_code (P : Set ℕ) :
    (∃ a, internal a = P) ↔ ∃ n, ∀ i ≥ n, i ∉ P := by
  constructor
  · rintro ⟨a,rfl⟩
    exact ⟨a, fun _ le m => (smaller m).not_ge le⟩
  rintro ⟨n,h⟩
  refine ⟨view P n, Set.ext fun i => read_view.trans ?_⟩
  exact ⟨And.right, fun m => ⟨lt_of_not_ge (fun ge => h i ge m),m⟩⟩

/-- Finite descriptions closed under Boolean operations still need not
give every possible pattern. Eventually constant answers are an example. -/
def simple (P : Set ℕ) := ∃ n, ∀ i ≥ n, i ∈ P ↔ n ∈ P

theorem simple_code (a : ℕ) : simple (internal a) := by
  have h := (single_code _).mp ⟨a,rfl⟩
  obtain ⟨n,h⟩ := h
  exact ⟨n,fun i hi => iff_of_false (h i hi) (h n le_rfl)⟩

theorem boolean_closed (P Q : Set ℕ) (hp : simple P) (hq : simple Q)
    (op : Prop → Prop → Prop) : simple {i | op (i ∈ P) (i ∈ Q)} := by
  obtain ⟨m,h⟩ := hp
  obtain ⟨n,g⟩ := hq
  refine ⟨max m n, ?_⟩
  intro i hi
  change op (i ∈ P) (i ∈ Q) ↔ op (max m n ∈ P) (max m n ∈ Q)
  rw [h i ((le_max_left _ _).trans hi), g i ((le_max_right _ _).trans hi),
      h _ (le_max_left _ _), g _ (le_max_right _ _)]

theorem simple_prefix (P : Set ℕ) (n : ℕ) :
    ∃ Q, simple Q ∧ ∀ i < n, i ∈ Q ↔ i ∈ P :=
  ⟨internal (view P n), simple_code _, fun _ h => read_view.trans (and_iff_right h)⟩

theorem parity_omitted : ¬simple {i | i % 2 = 0} := by
  rintro ⟨n,h⟩
  have e : (n+1) % 2 = 0 ↔ n % 2 = 0 := h _ (Nat.le_succ _)
  omega

/-- The diagonal works against any enumeration, including those allowing
much more than finite sets or Boolean closure. -/
theorem diagonal (book : ℕ → Pattern) :
    ∃ p : Pattern, ∀ n, (n ∈ answers p ↔ n ∉ answers (book n)) := by
  let P : Set ℕ := {n | n ∉ answers (book n)}
  exact ⟨all_patterns P, fun n => by
    change n ∈ all_patterns.symm (all_patterns P) ↔ _
    rw [Equiv.symm_apply_apply]
    rfl⟩

theorem no_list (book : ℕ → Pattern) : ¬Function.Surjective book := by
  intro all
  obtain ⟨p,h⟩ := diagonal book
  obtain ⟨i,rfl⟩ := all p
  exact iff_not_self (h i)

/-- Even with arbitrary classes we cannot turn every class into a member
of the same universe and preserve all membership answers. -/
theorem russell {X : Type*} (m : X → X → Prop) :
    ¬∀ P : X → Prop, ∃ a, ∀ x, m x a ↔ P x := by
  intro all
  obtain ⟨a,h⟩ := all fun x => ¬m x x
  exact iff_not_self (h a)

end
end ReasonProblem.HF
