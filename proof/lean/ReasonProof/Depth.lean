import ReasonProof.LimitBook
import ReasonProof.FiniteLeaves

/-! How much of the original family does one branch require? The two
selections can be arbitrary, even infinite. They refer to the displayed
entries only, and do not give the reader a new Similarity question. -/
namespace ReasonProof.LimitBook
open ReasonSpace.Paper ReasonProblem StabilitySearch Completions Possibility StabilityRule
noncomputable section

def target : Question I := ⟨A, X, B, initial⟩
def reverse : Question I := ⟨A, B, X, initial.rev⟩

def picked (L R : ℕ → Prop) (s : World) :=
  (∀ k, 0 < k → L k → left k s) ∧ (∀ k, 0 < k → R k → right k s)

def incompatible (q : Question I) (n : ℕ) (L R : ℕ → Prop) :=
  ¬ ∃ s : World, s.favors q.p q.x q.y ∧ By s.r q n ∧ picked L R s

/-- If the search succeeds by trial n then any contrary trial k ≥ n
is already a contradiction, provided the recorded question is legal. -/
theorem blocks {J : Type} [Fintype J] (q : Question J) {s : Laws J} {n k : ℕ}
    (pref : s.favors q.p q.x q.y) (bound : By s.r q n)
    (later : n ≤ k) (bad : s.favors q.p (mix q.p q.y k) q.x) : False := by
  obtain ⟨i, p, early, ok, no⟩ := bound pref.2
  obtain ⟨V, g, r, _, _, w, m⟩ := s.representation
  have a := (m.favors (s.domain bad.1)).mp bad
  have le := early.trans later
  have order : share k ≤ share i := pow_le_pow_of_le_one (by norm_num) (by norm_num) le
  apply no
  apply (m.weak ok.rev).mpr
  rw [distance_mix w _ _ p]
  rw [distance_mix w _ _ (p.trans_le le)] at a
  exact (mul_le_mul_of_nonneg_right (sub_le_sub_left order 1) dist_nonneg).trans a.le

/-- The short side of the drawing is strictly between trials n-1 and n. -/
theorem bracketing (n : ℕ) (hn : 0 < n) :
    ∃ r : ℝ, 0 < r ∧ r < 1 ∧ r < (1-share n)*1 ∧
      (∀ i, i < n → (1-share i)*1 < r) ∧ (∀ i, (1-share i)*r < 1) := by
  let r := 1 - 3 * share n / 2
  have d : 0 < share n := by unfold share; positivity
  have k : share n ≤ share 1 := pow_le_pow_of_le_one (by norm_num) (by norm_num) hn
  have m : share 1 = 1/2 := by norm_num [share]
  have p : 0 < r := by unfold r; linarith
  have s : r < 1 := by unfold r; linarith
  refine ⟨r, p, s, by unfold r; linarith, ?_, ?_⟩
  · intro i small
    have h : share n ≤ share (i+1) := pow_le_pow_of_le_one (by norm_num) (by norm_num) small
    have t : share (i+1) = share i / 2 := by simp [share, pow_succ, div_eq_mul_inv]
    unfold r
    linarith
  intro i
  have z : 0 < share i * r := mul_pos (by unfold share; positivity) p
  linarith

/-- Both witnesses satisfy every selected trial strictly before n on
the relevant side, and all trials on the opposite side. -/
theorem sharp_examples (n : ℕ) (hn : 0 < n) :
    (∃ s : World, s.favors A X B ∧ By s.r target n ∧
      picked (fun k => k < n) (fun _ => True) s) ∧
    (∃ s : World, s.favors A B X ∧ By s.r reverse n ∧
      picked (fun _ => True) (fun k => k < n) s) := by
  obtain ⟨r, p, t, b, early, otherSide⟩ := bracketing n hn
  have u : (0 : ℝ) < 1 := by norm_num
  refine ⟨⟨model u p, (read_model u p hn).2.2.1.mpr t, ?_,
      fun k hk small => (read_model u p hk).1.mpr (early k small),
      fun k hk _ => (read_model u p hk).2.1.mpr (otherSide k)⟩,
    ⟨model p u, (read_model p u hn).2.2.2.mpr t, ?_,
      fun k hk _ => (read_model p u hk).1.mpr (otherSide k),
      fun k hk small => (read_model p u hk).2.1.mpr (early k small)⟩⟩
  · intro _
    refine ⟨n, hn, le_rfl, permitted hn, ?_⟩
    have good : (model u p).favors A X (candidate n) := by
      apply ((converse _ (distinct u p)).favors (permitted hn)).mpr
      obtain ⟨_, a, c, _⟩ := distances u p n
      dsimp only at a c
      rwa [a, c]
    exact good.2
  intro _
  refine ⟨n, hn, le_rfl, ask_other hn, ?_⟩
  have good : (model p u).favors A B (other n) := by
    apply ((converse _ (distinct p u)).favors (ask_other hn)).mpr
    obtain ⟨a, _, _, c⟩ := distances p u n
    dsimp only at a c
    rwa [a, c]
  exact good.2

theorem exact_left (L R : ℕ → Prop) (n : ℕ) (hn : 0 < n) :
    incompatible target n L R ↔ ∃ k, n ≤ k ∧ L k := by
  constructor
  · intro clash
    by_contra no
    obtain ⟨s, g, b, z⟩ := (sharp_examples n hn).1
    exact clash ⟨s, g, b, fun k hk m => z.1 k hk (lt_of_not_ge (fun u => no ⟨k, u, m⟩)),
      fun k hk _ => z.2 k hk trivial⟩
  rintro ⟨k, le, h⟩ ⟨s, g, b, z⟩
  exact blocks target g b le (z.1 k (hn.trans_le le) h)

theorem exact_right (L R : ℕ → Prop) (n : ℕ) (hn : 0 < n) :
    incompatible reverse n L R ↔ ∃ k, n ≤ k ∧ R k := by
  constructor
  · intro clash
    by_contra no
    obtain ⟨s, g, b, z⟩ := (sharp_examples n hn).2
    exact clash ⟨s, g, b, fun k hk _ => z.1 k hk trivial,
      fun k hk m => z.2 k hk (lt_of_not_ge (fun u => no ⟨k, u, m⟩))⟩
  rintro ⟨k, le, h⟩ ⟨s, g, b, z⟩
  exact blocks reverse g b le (z.2 k (hn.trans_le le) h)

theorem zero (q : Question I) (L R : ℕ → Prop) : incompatible q 0 L R := by
  rintro ⟨_, g, b, _⟩
  obtain ⟨_, p, k, _⟩ := b g.2
  exact (not_lt_of_ge k) p

/-- The entire answer spectrum for every subfamily of the book. -/
def boundedSide (C : ℕ → Prop) := ∃ n, ∀ k, C k → k < n

theorem tie_available (L R : ℕ → Prop) : ∃ s, picked L R s ∧ tie s := by
  obtain ⟨s, h, t⟩ := consistent
  exact ⟨s, ⟨fun k p _ => h _ ⟨k, p, .inl rfl⟩, fun k p _ => h _ ⟨k, p, .inr rfl⟩⟩, t⟩

theorem first_possible (L R : ℕ → Prop) :
    (∃ s, picked L R s ∧ s.favors A X B) ↔ boundedSide L := by
  constructor
  · rintro ⟨s, h, g⟩
    obtain ⟨i, p, ok, no⟩ := s.stable initial g.2
    have b : By s.r target i := fun _ => ⟨i, p, le_rfl, ok, no⟩
    exact ⟨i, fun k m => lt_of_not_ge
      (fun le => blocks target g b le (h.1 k (p.trans_le le) m))⟩
  rintro ⟨n, b⟩
  obtain ⟨s, g, _, z⟩ := (sharp_examples _ (Nat.zero_lt_succ n)).1
  exact ⟨s, ⟨fun k p m => z.1 k p (Nat.lt_succ_of_lt (b k m)),
    fun k p _ => z.2 k p trivial⟩, g⟩

theorem second_possible (L R : ℕ → Prop) :
    (∃ s, picked L R s ∧ s.favors A B X) ↔ boundedSide R := by
  constructor
  · rintro ⟨s, h, g⟩
    obtain ⟨i, p, ok, no⟩ := s.stable initial.rev g.2
    have b : By s.r reverse i := fun _ => ⟨i, p, le_rfl, ok, no⟩
    exact ⟨i, fun k m => lt_of_not_ge
      (fun le => blocks reverse g b le (h.2 k (p.trans_le le) m))⟩
  rintro ⟨n, b⟩
  obtain ⟨s, g, _, z⟩ := (sharp_examples _ (Nat.zero_lt_succ n)).2
  exact ⟨s, ⟨fun k p _ => z.1 k p trivial,
    fun k p m => z.2 k p (Nat.lt_succ_of_lt (b k m))⟩, g⟩

def unboundedSide (C : ℕ → Prop) := ∀ n, ∃ k, n ≤ k ∧ C k

theorem unbounded_iff (C : ℕ → Prop) : unboundedSide C ↔ ¬boundedSide C := by
  constructor
  · rintro h ⟨n, m⟩
    obtain ⟨k, p, w⟩ := h n
    exact (not_lt_of_ge p) (m k w)
  intro h n
  by_contra no
  exact h ⟨n, fun k m => lt_of_not_ge (fun u => no ⟨k, u, m⟩)⟩

theorem forces_tie_iff (L R : ℕ → Prop) :
    (∀ s, picked L R s → tie s) ↔ unboundedSide L ∧ unboundedSide R := by
  rw [unbounded_iff, unbounded_iff, ← first_possible L R, ← second_possible L R]
  constructor
  · intro h
    exact ⟨fun ⟨s, p, g⟩ => g.2 (h s p).2, fun ⟨s, p, g⟩ => g.2 (h s p).1⟩
  rintro ⟨a, b⟩ s p
  constructor
  · by_contra no
    exact b ⟨s, p, (s.total initial).resolve_left no, no⟩
  by_contra no
  exact a ⟨s, p, (s.total initial).resolve_right no, no⟩

theorem minimum_labels {J : Type} [Fintype J] (q : Question J) :
    Fintype.card I ≤ Fintype.card J := by
  simpa only [I, Fintype.card_fin] using q.ok.three

end
end ReasonProof.LimitBook
