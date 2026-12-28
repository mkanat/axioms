import Inference.Descriptions
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Data.Nat.Log

/-! Adaptive decisions. A state is a set of remaining worlds. A leaf
certifies a property of that entire set, so the next query can depend on
all the earlier answers but never on which remaining world is actual. -/

namespace Inference.Strategy

variable {W Q : Type} {ask : Q → W → Ordering} {K : Set W}
  {P R : Set W → Prop} {m n : ℕ}

def branch (ask : Q → W → Ordering) (K : Set W) (q : Q) (a : Ordering) :=
  {w ∈ K | ask q w = a}

inductive Can (ask : Q → W → Ordering) (P : Set W → Prop) : Set W → ℕ → Prop
  | done {K : Set W} {n : ℕ} : P K → Can ask P K n
  | query {K : Set W} {n : ℕ} (q : Q) :
      (∀ a, Can ask P (branch ask K q a) n) → Can ask P K (n+1)

theorem Can.weaken (h : Can ask P K m) (le : m ≤ n) : Can ask P K n := by
  induction h generalizing n with
  | done p => exact .done p
  | query q _ ih =>
    cases n with
    | zero => omega
    | succ n => exact .query q fun a => ih a (by omega)

theorem Can.bind (h : Can ask P K m)
    (next : ∀ S ⊆ K, P S → Can ask R S n) : Can ask R K (m+n) := by
  induction h with
  | done p => exact (next _ Set.Subset.rfl p).weaken (by omega)
  | query q _ ih =>
    rw [Nat.succ_add]
    exact .query q fun a => ih a fun S sub => next S (fun w hw => (sub hw).1)

theorem Can.finish (h : Can ask P K m) (last : ∀ S ⊆ K, P S → R S) :
    Can ask R K m := by
  exact h.bind (n := 0) fun S sub p => .done (last S sub p)

theorem zero : Can ask P K 0 ↔ P K := by
  exact ⟨fun h => by cases h; assumption, Can.done⟩

/-- The threshold form of Q(K) = 1 + min_q max_a Q(K,q=a).
An empty branch is solved at zero cost whenever P holds on the empty set. -/
theorem minimax (unsolved : ¬P K) :
    Can ask P K (n+1) ↔ ∃ q, ∀ a, Can ask P (branch ask K q a) n := by
  constructor
  · intro h
    cases h with
    | done p => contradiction
    | query q h => exact ⟨q,h⟩
  · rintro ⟨q,h⟩
    exact .query q h

/-- A ternary decision tree must separate every distinguishable input. -/
theorem capacity {X : Type} [Fintype X] (world : X → W)
    (separate : ∀ S, P S → ∀ i j, world i ∈ S → world j ∈ S → i = j)
    (h : Can ask P K n) (start : ∀ i, world i ∈ K) : Fintype.card X ≤ 3^n := by
  classical
  suffices aux : ∀ T : Finset X, (∀ i ∈ T, world i ∈ K) → T.card ≤ 3^n by
    simpa using aux Finset.univ (fun i _ => start i)
  clear start
  induction h with
  | done p =>
    intro T sub
    exact (Finset.card_le_one.mpr fun i hi j hj =>
      separate _ p i j (sub i hi) (sub j hj)).trans (Nat.one_le_pow _ _ (by decide))
  | @query K n q _ ih =>
    intro T sub
    let B (a : Ordering) := T.filter fun i => ask q (world i) = a
    have bound (a) : (B a).card ≤ 3^n := by
      apply ih a
      intro i hi
      exact ⟨sub _ (Finset.mem_filter.mp hi).1,(Finset.mem_filter.mp hi).2⟩
    have cover : T ⊆ Finset.univ.biUnion B :=
      fun i hi => Finset.mem_biUnion.mpr ⟨_,Finset.mem_univ _,Finset.mem_filter.mpr ⟨hi,rfl⟩⟩
    calc
      _ ≤ _ := Finset.card_le_card cover
      _ ≤ ∑ a, (B a).card := Finset.card_biUnion_le
      _ ≤ ∑ _a : Ordering, 3^n := Finset.sum_le_sum fun a _ => bound a
      _ = _ := by simp [show Fintype.card Ordering = 3 by decide, pow_succ, Nat.mul_comm]

noncomputable def cmp (a b : ℝ) : Ordering :=
  if a < b then .lt else if b < a then .gt else .eq

/-- m judges, m reference alternatives and m independently placed alternatives.
Only cross-group distances are used. All other distances may have rank zero. -/
abbrev Labels (m : ℕ) := Fin m ⊕ (Fin m ⊕ Fin m)
abbrev Table (m : ℕ) := (Fin m × Fin m) → Fin m

noncomputable def family (t : Table m) : Labels m → Labels m → ℝ
  | .inl i, .inr (.inl j) | .inr (.inl j), .inl i => (t (i,j)).val
  | .inl _, .inr (.inr k) | .inr (.inr k), .inl _ => k.val
  | _, _ => 0

def Complete {E : Type} (S : Set (E → E → ℝ)) :=
  ∀ r ∈ S, ∀ s ∈ S, ∀ a b c, a ≠ b → a ≠ c → b ≠ c →
    cmp (r a b) (r a c) = cmp (s a b) (s a c)

theorem symmetric (t : Table m) (i j : Labels m) : family t i j = family t j i := by
  rcases i with i | (i | i) <;> rcases j with j | (j | j) <;> rfl

/-- An explicit Ω(n² log n) bound even with arbitrary ternary queries.
Use three disjoint groups of m = floor(n/3) labels. Extra labels may
copy a row of ranks since the diagonal is never queried. -/
theorem lower {E : Type} [Fintype E] {test : Q → (E → E → ℝ) → Ordering}
    {S : Set (E → E → ℝ)} (start : ∀ r, (∀ i j, r i j = r j i) → r ∈ S)
    (h : Can test Complete S n) :
    let m := Fintype.card E / 3
    m * m * Nat.log 3 m ≤ n := by
  let m := Fintype.card E / 3
  change m * m * Nat.log 3 m ≤ n
  by_cases pos : m = 0
  · simp [pos]
  have : NeZero m := ⟨pos⟩
  obtain ⟨f⟩ := Function.Embedding.nonempty_of_card_le
    (show Fintype.card (Labels m) ≤ Fintype.card E by simp [Labels,m]; omega)
  let world := fun (t : Table m) (x y : E) =>
    family t (Function.invFun f x) (Function.invFun f y)
  have initial (t) : world t ∈ S := start _ fun _ _ => symmetric t _ _
  have back := Function.leftInverse_invFun f.injective
  have sep : ∀ T : Set (E → E → ℝ), Complete T → ∀ i j : Table m, world i ∈ T → world j ∈ T → i = j := by
    intro T ok i j hi hj
    funext ⟨a,b⟩
    have eq := ok _ hi _ hj (f (.inl a)) (f (.inr (.inl b))) (f (.inr (.inr (i (a,b)))))
      (by simp) (by simp) (by simp)
    simp [world,back _,family,cmp] at eq
    apply Fin.ext
    split at eq <;> grind
  have cap := capacity world sep h initial
  rw [Fintype.card_fun,Fintype.card_prod,Fintype.card_fin] at cap
  apply (Nat.pow_le_pow_iff_right (by decide : 1 < 3)).mp
  rw [Nat.mul_comm, pow_mul]
  exact (Nat.pow_le_pow_left (Nat.pow_log_le_self 3 pos) _).trans cap

end Inference.Strategy
