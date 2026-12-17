import ReasonProof.Finitary
import ReasonProof.Spelling
import ReasonProblem.StabilitySearch

/-! A consistent family on three individuals forces a tie. Every finite
selection of its entries permits both strict preferences as well as a tie. -/
namespace ReasonProof.LimitBook
open ReasonSpace ReasonSpace.Paper ReasonProblem ReasonProblem.Structural
open StabilitySearch Numerals Reuse Finitary
noncomputable section

def other (k : ℕ) := mix A X k

theorem formed_other (k : ℕ) : Formed (other k) := by
  have e : other k = weights (Numerals.trial (2 : I) 0 k) :=
    (Spelling.Writing.value 0 2 k).symm
  rw [e]
  exact Numerals.legal (by decide) (Numerals.trial_ok _ _ _).1

theorem ask_other {k : ℕ} (hk : 0 < k) : Ask A B (other k) := by
  have lt : share k < 1 := pow_lt_one₀ (by norm_num) (by norm_num) hk.ne'
  have g : 0 < other k 2 := by
    simp [other, mix, A, X]
    linarith
  exact ⟨initial.subject, initial.second, (formed_other k).valid, initial.py,
    Numerals.apart 2 (by simpa [A] using g.ne),
    Numerals.apart 2 (by simpa [B] using g.ne), 0, 1, 2, by simp [A], by simp [B], g,
    by decide, by decide, by decide⟩

abbrev Claim := World → Prop
def left (n : ℕ) (s : World) := s.favors A (candidate n) X
def right (n : ℕ) (s : World) := s.favors A (other n) B
def tie (s : World) := s.tie A X B

def book (p : Claim) := ∃ n, 0 < n ∧ (p = left n ∨ p = right n)
def atWorld (s : World) (p : Claim) := p s

theorem permits (n : ℕ) (hn : 0 < n) :
    Formed (candidate n) ∧ Formed (other n) ∧
    Ask A (candidate n) X ∧ Ask A (other n) B :=
  ⟨formed n, formed_other n, (permitted hn).rev, (ask_other hn).rev⟩

/-- Only Stability and the two families of answers are used to force the tie. -/
theorem forced (s : World) (h : Below book (atWorld s)) : tie s := by
  constructor
  · by_contra no
    obtain ⟨k, hk, _, miss⟩ := s.stable initial.rev no
    exact miss (h _ ⟨k, hk, .inr rfl⟩).1
  by_contra no
  obtain ⟨k, hk, _, miss⟩ := s.stable initial no
  exact miss (h _ ⟨k, hk, .inl rfl⟩).1

def diagram (b x : ℝ) : I → ℝ := ![0, b, -x]

theorem distinct {b x : ℝ} (hb : 0 < b) (hx : 0 < x) : Function.Injective (diagram b x) := by
  intro i j e
  fin_cases i <;> fin_cases j <;> norm_num [diagram] at * <;> linarith

theorem where_mix (p : I → ℝ) (origin : p 0 = 0) (i : I) (n : ℕ) :
    mark p (mix A (atom i) n) = (1 - share n) * p i := by
  induction n with
  | zero => simp [A, mark_atom, origin, share]
  | succ n ih =>
    rw [mix_succ, mark_pair, ih]
    simp only [mark_atom, midpoint_eq_smul_add, invOf_eq_inv, smul_eq_mul, share, pow_succ]
    ring

theorem distances {b x : ℝ} (hb : 0 < b) (hx : 0 < x) (n : ℕ) :
    let d := fun u => dist (mark (diagram b x) A) (mark (diagram b x) u)
    d B = b ∧ d X = x ∧ d (candidate n) = (1-share n)*b ∧ d (other n) = (1-share n)*x := by
  have h : 0 ≤ 1-share n := sub_nonneg.mpr (pow_le_one₀ (by norm_num) (by norm_num))
  have wb : mark (diagram b x) (candidate n) = (1-share n)*b :=
    where_mix _ rfl 1 n
  have wx : mark (diagram b x) (other n) = (1-share n)*(-x) :=
    where_mix _ rfl 2 n
  dsimp only
  rw [wb, wx]
  simp [A, B, X, mark_atom, diagram, Real.dist_eq, abs_of_pos hb, abs_of_pos hx, abs_of_nonneg h]

def model {b x : ℝ} (hb : 0 < b) (hx : 0 < x) := ofDrawing _ (distinct hb hx)

theorem read_model {b x : ℝ} (hb : 0 < b) (hx : 0 < x) {n : ℕ} (hn : 0 < n) :
    let s := model hb hx
    (left n s ↔ (1-share n)*b < x) ∧ (right n s ↔ (1-share n)*x < b) ∧
    (s.favors A X B ↔ x < b) ∧ (s.favors A B X ↔ b < x) := by
  have g := converse _ (distinct hb hx)
  obtain ⟨b1, x1, u, v⟩ := distances hb hx n
  dsimp only at b1 x1 u v
  dsimp only [model, left, right]
  rw [g.favors (permitted hn).rev, g.favors (ask_other hn).rev,
    g.favors initial, g.favors initial.rev, b1, x1, u, v]
  exact ⟨Iff.rfl, Iff.rfl, Iff.rfl, Iff.rfl⟩

theorem consistent : ∃ s, Below book (atWorld s) ∧ tie s := by
  have h : (0:ℝ) < 1 := by norm_num
  have reads : Below book (atWorld (model h h)) := by
    rintro p ⟨n, hn, e⟩
    have a := read_model h h hn
    have k : (1 - share n) * 1 < 1 := by
      have pos : 0 < share n := by unfold share; positivity
      linarith
    rcases e with rfl|rfl
    · exact a.1.mpr k
    exact a.2.1.mpr k
  exact ⟨_, reads, forced _ reads⟩

def through (N : ℕ) (p : Claim) :=
  ∃ n, 0 < n ∧ n ≤ N ∧ (p = left n ∨ p = right n)

theorem bounded {S : Claim → Prop} (small : Listed S) (sub : Below S book) :
    ∃ N, Below S (through N) := by
  refine invariant list_positive (P := fun K => Below K book → ∃ N, Below K (through N)) ?_ S small sub
  rintro K (none|⟨p, T, ih, e⟩) a
  · exact ⟨0, fun c k => (none c k).elim⟩
  obtain ⟨N, h⟩ := ih (fun c k => a c ((e c).mpr (.inl k)))
  obtain ⟨n, b, k⟩ := a p ((e p).mpr (.inr rfl))
  refine ⟨max N n, ?_⟩
  intro c hc
  rcases (e c).mp hc with t|rfl
  · obtain ⟨j, d, u, v⟩ := h c t
    exact ⟨j, d, u.trans (le_max_left _ _), v⟩
  exact ⟨n, b, le_max_right _ _, k⟩

theorem either_way (N : ℕ) :
    (∃ s, Below (through N) (atWorld s) ∧ s.favors A X B) ∧
    (∃ s, Below (through N) (atWorld s) ∧ s.favors A B X) := by
  let r := 1 - share N / 2
  have d : 0 < share N := by unfold share; positivity
  have b : share N ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
  have u : (0:ℝ) < 1 := by norm_num
  have pos : 0 < r := by unfold r; linarith
  have small : r < 1 := by unfold r; linarith
  have estimates (n : ℕ) (h : n ≤ N) :
      (1 - share n) * 1 < r ∧ (1 - share n) * r < 1 := by
    have k : share N ≤ share n := pow_le_pow_of_le_one (by norm_num) (by norm_num) h
    constructor
    · unfold r
      linarith
    have nonneg : 0 < share n * r := mul_pos (d.trans_le k) pos
    linarith
  refine ⟨⟨model u pos, ?_, (read_model u pos (Nat.zero_lt_succ 0)).2.2.1.mpr small⟩,
    ⟨model pos u, ?_, (read_model pos u (Nat.zero_lt_succ 0)).2.2.2.mpr small⟩⟩
  · rintro _ ⟨n, hn, h, rfl|rfl⟩
    · exact (read_model u pos hn).1.mpr (estimates n h).1
    exact (read_model u pos hn).2.1.mpr (estimates n h).2
  rintro _ ⟨n, hn, h, rfl|rfl⟩
  · exact (read_model pos u hn).1.mpr (estimates n h).2
  exact (read_model pos u hn).2.1.mpr (estimates n h).1

theorem all_three {S : Claim → Prop} (ls : Listed S) (sub : Below S book) :
    (∃ s, Below S (atWorld s) ∧ s.favors A X B) ∧
    (∃ s, Below S (atWorld s) ∧ s.favors A B X) ∧
    (∃ s, Below S (atWorld s) ∧ tie s) := by
  obtain ⟨N, h⟩ := bounded ls sub
  obtain ⟨⟨s, a, u⟩, ⟨t, b, v⟩⟩ := either_way N
  obtain ⟨w, k, q⟩ := consistent
  exact ⟨⟨s, fun c m => a c (h c m), u⟩, ⟨t, fun c m => b c (h c m), v⟩,
      ⟨w, fun c m => k c (sub c m), q⟩⟩

/-- The statement applies to any acceptance test confined to finitely
many entries of the supplied book, regardless of proof length. -/
theorem no_finite_support {accept : (Claim → Prop) → Claim → Prop}
    (sound : ∀ B s, Below B (atWorld s) → Below (accept B) (atWorld s))
    (use : FiniteUse accept) : ¬accept book tie := by
  intro h
  obtain ⟨T, t, a, p⟩ := use _ _ h
  obtain ⟨s, b, w⟩ := (all_three t a).1
  exact w.2 (sound T s b tie p).2

theorem no_derivation {R : (Claim → Prop) → Claim → Prop}
    (pos : Positive R) (localSound : ∀ s, Below (R (atWorld s)) (atWorld s))
    (finiteRule : FiniteUse R) : ¬ Derived R book tie :=
  no_finite_support ((sound_iff pos _).mpr localSound)
    (fun _ _ => Finitary.finite pos finiteRule _)

end
end ReasonProof.LimitBook
