import ReasonProof.Answers
import ReasonSpace.Consequences.Decisions.Certificates
import ReasonSpace.Foundations.Regrouping

/-! The leaves for ordinary records reduce to a finite list of ordinary
records. Each listed case uses the space paper's matrix criterion. -/
namespace ReasonProof.StabilityRule
open ReasonSpace ReasonSpace.Paper ReasonProblem Completions Possibility
variable {J T : Type} [Fintype J]

/-- The same two present descriptions suffice to form any requested trial.
The separate test for asking about the result is in `trial` below. -/
def buildTrial (p y : Term J) : ℕ → Term J
  | 0 => p
  | k+1 => .joint (buildTrial p y k) y

theorem trial_legal (q : Question J) (p y : Term J)
    (hp : Legal p) (hy : Legal y) (pe : weights p = q.p) (ye : weights y = q.y) (k : ℕ) :
    Legal (buildTrial p y k) ∧ weights (buildTrial p y k) = mix q.p q.y k := by
  induction k with
  | zero => exact ⟨hp, pe.trans (mix_zero _ _).symm⟩
  | succ k ih =>
    refine ⟨.group ih.1 hy ?_, ?_⟩
    · intro same
      have eq := (Regroup.iff_weights _ _).mp same
      rw [ih.2, ye, mix] at eq
      have bad : share k • (q.p - q.y) = 0 := add_left_cancel (eq.trans (add_zero _).symm)
      exact smul_ne_zero (by unfold share; positivity : share k ≠ 0) (sub_ne_zero.mpr q.ok.py) bad
    change pair (weights (buildTrial p y k)) (weights y) = _
    rw [ih.2, ye, mix_succ]

theorem trials (q : Question J) : ∃ p y : Term J, Legal p ∧ Legal y ∧
    weights p = q.p ∧ weights y = q.y ∧
    ∀ k, Legal (buildTrial p y k) ∧ weights (buildTrial p y k) = mix q.p q.y k := by
  obtain ⟨p, hp, pe⟩ := (valid_iff_legal _).mp q.ok.subject
  obtain ⟨y, hy, ye⟩ := (valid_iff_legal _).mp q.ok.second
  exact ⟨p, y, hp, hy, pe, ye, trial_legal q p y hp hy pe ye⟩

noncomputable section
open Classical

def forward : Reply := ⟨(true, false), .inl rfl⟩
def backward : Reply := ⟨(false, true), .inr rfl⟩
def tied : Reply := ⟨(true, true), .inl rfl⟩

theorem right_side (q : Question J) (s : Laws J) :
    (∃ e ∈ [record q tied, record q backward], e.holds s.r) ↔ s.r q.p q.y q.x := by
  simp only [List.mem_cons, List.not_mem_nil, or_false]
  constructor
  · rintro ⟨e, rfl|rfl, h⟩ <;> exact h.2.mp rfl
  intro h
  by_cases t : s.r q.p q.x q.y
  · exact ⟨_, .inl rfl, iff_of_true rfl t, iff_of_true rfl h⟩
  exact ⟨_, .inr rfl, iff_of_false Bool.false_ne_true t, iff_of_true rfl h⟩

def trial (q : Question J) (k : ℕ) : List (Entry J) :=
  if ok : Ask q.p q.x (mix q.p q.y k)
  then [record ⟨_, _, _, ok⟩ forward] else []

theorem trial_iff (q : Question J) (k : ℕ) (s : Laws J) :
    (∃ e ∈ trial q k, e.holds s.r) ↔
    Ask q.p q.x (mix q.p q.y k) ∧ ¬s.r q.p (mix q.p q.y k) q.x := by
  unfold trial
  split
  · rename_i ok
    simp only [List.mem_singleton, exists_eq_left]
    exact ⟨fun h => ⟨ok, mt h.2.mpr Bool.false_ne_true⟩,
      fun h => ⟨iff_of_true rfl ((s.total ok).resolve_right h.2), iff_of_false Bool.false_ne_true h.2⟩⟩
  rename_i no
  simp [no]

def alternatives (q : Question J) (n : ℕ) :=
  [record q tied, record q backward] ++
    (List.range n).flatMap fun i => trial q (i+1)

theorem alternatives_iff (q : Question J) (n : ℕ) (s : Laws J) :
    (∃ e ∈ alternatives q n, e.holds s.r) ↔ By s.r q n := by
  constructor
  · rintro ⟨e, m, h⟩ no
    rcases List.mem_append.mp m with b|w
    · exact (no ((right_side q s).mp ⟨e, b, h⟩)).elim
    obtain ⟨i, j, k⟩ := List.mem_flatMap.mp w
    exact ⟨_, Nat.zero_lt_succ i, List.mem_range.mp j, (trial_iff _ _ _).mp ⟨e, k, h⟩⟩
  intro k
  by_cases h : s.r q.p q.y q.x
  · obtain ⟨e, m, g⟩ := (right_side q s).mpr h
    exact ⟨e, List.mem_append_left _ m, g⟩
  obtain ⟨i, p, le, ok⟩ := k h
  cases i with
  | zero => exact (Nat.lt_irrefl 0 p).elim
  | succ i =>
    obtain ⟨e, m, g⟩ := (trial_iff q _ s).mpr ok
    exact ⟨e, List.mem_append_right _ (List.mem_flatMap.mpr ⟨i, List.mem_range.mpr le, m⟩), g⟩

def choices : Bounds J → List (List (Entry J))
  | [] => [[]]
  | (q, n)::t => (alternatives q n).flatMap fun e => (choices t).map (e :: ·)

theorem choices_iff (l : Bounds J) (s : Laws J) :
    (∃ a ∈ choices l, Fits s.r a) ↔ Meets l s := by
  induction l with
  | nil => simp [choices, Fits, Meets]
  | cons p t ih =>
    obtain ⟨q, n⟩ := p
    constructor
    · rintro ⟨a, m, k⟩
      obtain ⟨e, u, h⟩ := List.mem_flatMap.mp m
      obtain ⟨b, v, rfl⟩ := List.mem_map.mp h
      intro z g
      rcases List.mem_cons.mp g with rfl|i
      · exact (alternatives_iff _ _ _).mp ⟨e, u, k _ (.head _)⟩
      exact ih.mp ⟨b, v, fun d j => k _ (.tail _ j)⟩ z i
    intro m
    obtain ⟨e, u, h⟩ := (alternatives_iff q n s).mpr (m _ (.head _))
    obtain ⟨b, v, k⟩ := ih.mpr (fun a i => m a (.tail _ i))
    refine ⟨e::b, List.mem_flatMap.mpr ⟨e, u, List.mem_map.mpr ⟨b, v, rfl⟩⟩, ?_⟩
    intro d j
    rcases List.mem_cons.mp j with rfl|g
    · exact h
    exact k d g

variable (r : T → List (Entry J))

theorem collapse (ds : List T) (s : Laws J) (a : List (Entry J)) :
    Fits s.r (a ++ ds.flatMap r) ↔ Fits s.r a ∧ ∀ d ∈ ds, Matches (r d) s := by
  constructor
  · intro h
    exact ⟨fun _ m => h _ (List.mem_append_left _ m),
      fun d k e m => h e (List.mem_append_right _ (List.mem_flatMap.mpr ⟨d, k, m⟩))⟩
  rintro ⟨b, c⟩ e h
  rcases List.mem_append.mp h with u|v
  · exact b e u
  obtain ⟨d, k, m⟩ := List.mem_flatMap.mp v
  exact c d k e m

/-- No infinite meaning of "conflict" is hidden in a leaf for records. -/
theorem leaf_iff (l : Bounds J) :
    Conflict (requirements r) l ↔
    ∃ ds : List T, ∀ a ∈ choices l, ¬∃ G, Certifies G (a ++ ds.flatMap r) := by
  constructor
  · rintro ⟨ds, h⟩
    refine ⟨ds, fun a m g => ?_⟩
    obtain ⟨s, k⟩ := (certificate _).mpr g
    obtain ⟨b, u⟩ := (collapse r ds s a).mp k
    exact h s ((choices_iff l s).mp ⟨a, m, b⟩) u
  rintro ⟨ds, h⟩
  refine ⟨ds, fun s b u => ?_⟩
  obtain ⟨a, m, v⟩ := (choices_iff l s).mpr b
  exact h a m ((certificate _).mp ⟨s, (collapse r ds s a).mpr ⟨v, u⟩⟩)

end
end ReasonProof.StabilityRule
