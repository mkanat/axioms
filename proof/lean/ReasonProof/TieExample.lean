import ReasonProof.Depth

/-!
Each member of the family is one ordinary space record containing one decision.
The left and right entries at depth k+1 have indices `.inl k` and `.inr k`.
The challenged reply is added separately at `none`. This keeps an exact count
of how many decisions from the family a branch has to cite.
-/
namespace ReasonProof.LimitBook
open ReasonSpace.Paper ReasonProblem ReasonProblem.Structural
open StabilitySearch Completions Possibility StabilityRule
noncomputable section

abbrev Index := ℕ ⊕ ℕ

def family : Index → List (Entry I)
  | .inl i => [record ⟨_, _, _, (permitted (Nat.zero_lt_succ i)).rev⟩ forward]
  | .inr i => [record ⟨_, _, _, (ask_other (Nat.zero_lt_succ i)).rev⟩ forward]

theorem strict (q : Question I) (s : World) :
    (record q forward).holds s.r ↔ s.favors q.p q.x q.y := by
  simp [record, forward, Entry.holds, Laws.favors]

theorem at_left (i : ℕ) (s : World) : Matches (family (.inl i)) s ↔ left (i+1) s := by
  simp only [Matches, ReasonSpace.Paper.Fits, family, List.mem_singleton, forall_eq, strict]
  rfl

theorem at_right (i : ℕ) (s : World) : Matches (family (.inr i)) s ↔ right (i+1) s := by
  simp only [Matches, ReasonSpace.Paper.Fits, family, List.mem_singleton, forall_eq, strict]
  rfl

theorem full (s : World) : completes family s ↔ Below book (atWorld s) := by
  constructor
  · rintro h c ⟨k, hk, e⟩
    cases k with
    | zero => exact (Nat.lt_irrefl 0 hk).elim
    | succ k =>
      rcases e with rfl|rfl
      · exact (at_left k s).mp (h (.inl k))
      exact (at_right k s).mp (h (.inr k))
  rintro h (i|i)
  · exact (at_left i s).mpr (h _ ⟨_, Nat.zero_lt_succ i, .inl rfl⟩)
  exact (at_right i s).mpr (h _ ⟨_, Nat.zero_lt_succ i, .inr rfl⟩)

theorem tie_forced : forces family target tied := by
  obtain ⟨s, g, _⟩ := consistent
  refine ⟨⟨s, (full s).mpr g⟩, fun t k => ?_⟩
  have h := forced t ((full t).mp k)
  exact ⟨iff_of_true rfl h.1, iff_of_true rfl h.2⟩

theorem forward_read (s : World) :
    (record target forward).holds s.r ↔ s.favors A X B := strict _ _

theorem backward_read (s : World) :
    (record target backward).holds s.r ↔ s.favors A B X := by
  simp [record, backward, target, Entry.holds, Laws.favors, and_comm]

def testBook (a : Reply) := requirements (withAnswer family target a)

def selected (side : ℕ → Index) (ids : List Index) : ℕ → Prop
  | 0 => False
  | i+1 => side i ∈ ids

def citations (ids : List Index) := (none : Option Index) :: ids.map some

theorem reads (a : Reply) (ids : List Index) (s : World) :
    (∀ d ∈ citations ids, testBook a d s) ↔
      (record target a).holds s.r ∧ picked (selected Sum.inl ids) (selected Sum.inr ids) s := by
  constructor
  · intro h
    have get (i : Index) (m : i ∈ ids) : Matches (family i) s :=
      h (some i) (.tail _ (List.mem_map.mpr ⟨i, m, rfl⟩))
    refine ⟨h none (.head _) _ (.head _), ?_, ?_⟩
    · rintro (_|i) p m
      · exact (Nat.lt_irrefl 0 p).elim
      exact (at_left i s).mp (get _ m)
    rintro (_|i) p m
    · exact (Nat.lt_irrefl 0 p).elim
    exact (at_right i s).mp (get _ m)
  rintro ⟨add, l, r⟩ d m
  rcases List.mem_cons.mp m with rfl|t
  · intro e j
    have eq : e = record target a := List.mem_singleton.mp j
    exact eq.symm ▸ add
  obtain ⟨i, p, rfl⟩ := List.mem_map.mp t
  cases i with
  | inl i => exact (at_left i s).mpr (l _ (Nat.zero_lt_succ i) p)
  | inr i => exact (at_right i s).mpr (r _ (Nat.zero_lt_succ i) p)

def ClosesWith (a : Reply) (q : Question I) (n : ℕ) (ids : List Index) :=
  ∀ s, Meets [(q, n)] s → (∀ d ∈ citations ids, testBook a d s) → False

theorem closes_iff (a : Reply) (q : Question I) (n : ℕ) (ids : List Index)
    (agree : ∀ s : World, (record target a).holds s.r ↔ s.favors q.p q.x q.y) :
    ClosesWith a q n ids ↔ incompatible q n (selected Sum.inl ids) (selected Sum.inr ids) := by
  constructor
  · rintro close ⟨s, h, byN, keep⟩
    refine close s ?_ ((reads a ids s).mpr ⟨(agree s).mpr h, keep⟩)
    intro z m
    have e : z = (q, n) := List.mem_singleton.mp m
    exact e.symm ▸ byN
  intro no s byN h
  obtain ⟨pref, keep⟩ := (reads a ids s).mp h
  exact no ⟨s, (agree s).mp pref, byN _ (.head _), keep⟩

theorem cites_left (ids : List Index) (n : ℕ) (p : 0 < n) :
    ClosesWith forward target n ids ↔ ∃ k, n ≤ k ∧ selected Sum.inl ids k :=
  (closes_iff _ _ _ _ forward_read).trans (exact_left _ _ _ p)

theorem cites_right (ids : List Index) (n : ℕ) (p : 0 < n) :
    ClosesWith backward reverse n ids ↔ ∃ k, n ≤ k ∧ selected Sum.inr ids k :=
  (closes_iff _ _ _ _ backward_read).trans (exact_right _ _ _ p)

theorem one_each (i : ℕ) :
    ClosesWith forward target (i+1) [.inl i] ∧
    ClosesWith backward reverse (i+1) [.inr i] :=
  ⟨(cites_left _ _ (Nat.zero_lt_succ i)).mpr ⟨i+1, le_rfl, List.mem_cons_self⟩,
   (cites_right _ _ (Nat.zero_lt_succ i)).mpr ⟨i+1, le_rfl, List.mem_cons_self⟩⟩

theorem none_at_zero :
    ClosesWith forward target 0 [] ∧ ClosesWith backward reverse 0 [] :=
  ⟨(closes_iff _ _ _ _ forward_read).mpr (zero _ _ _),
   (closes_iff _ _ _ _ backward_read).mpr (zero _ _ _)⟩

theorem no_leaf (a : Reply)
    (w : ∀ N, ∃ s, Below (through N) (atWorld s) ∧ (record target a).holds s.r) :
    ¬ Conflict (testBook a) [] := by
  classical
  rintro ⟨ds, h⟩
  let size : Option Index → ℕ := fun d => d.elim 0 (Sum.elim Nat.succ Nat.succ)
  let N := ds.toFinset.sup size
  obtain ⟨s, g, k⟩ := w N
  refine h s (fun _ m => (List.not_mem_nil m).elim) ?_
  rintro (_|i) m
  · intro e j
    have eq : e = record target a := List.mem_singleton.mp j
    exact eq.symm ▸ k
  have le : size (some i) ≤ N := Finset.le_sup (f := size) (List.mem_toFinset.mpr m)
  cases i with
  | inl i => exact (at_left i s).mpr (g _ ⟨_, Nat.zero_lt_succ i, le, .inl rfl⟩)
  | inr i => exact (at_right i s).mpr (g _ ⟨_, Nat.zero_lt_succ i, le, .inr rfl⟩)

/-- A proof without a split would already be a finite conflict. -/
def OneSplit (a : Reply) (q : Question I) :=
  ¬Conflict (testBook a) [] ∧ ∀ n, Conflict (testBook a) [(q, n)]

theorem for_forward : OneSplit forward target := by
  constructor
  · apply no_leaf
    intro n
    obtain ⟨s, g, k⟩ := (either_way n).1
    exact ⟨s, g, (forward_read _).mpr k⟩
  rintro (_|i)
  · exact ⟨_, none_at_zero.1⟩
  exact ⟨_, (one_each i).1⟩

theorem for_backward : OneSplit backward reverse := by
  constructor
  · apply no_leaf
    intro n
    obtain ⟨s, g, k⟩ := (either_way n).2
    exact ⟨s, g, (backward_read _).mpr k⟩
  rintro (_|i)
  · exact ⟨_, none_at_zero.2⟩
  exact ⟨_, (one_each i).2⟩

theorem verdict : rejects family target forward ∧ rejects family target backward ∧
    ¬ rejects family target tied := by
  refine ⟨StabilityRule.split _ target (fun n => leaf _ (for_forward.2 n)),
    StabilityRule.split _ reverse (fun n => leaf _ (for_backward.2 n)), ?_⟩
  obtain ⟨s, h⟩ := tie_forced.1
  exact fun no => (rejects_iff _ _ _).mp no ⟨s, h, tie_forced.2 s h⟩

end
end ReasonProof.LimitBook
