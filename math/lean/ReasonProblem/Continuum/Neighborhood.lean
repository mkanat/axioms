import ReasonProblem.Continuum.Suprema

/-! A finite observation of any permissible comparisons at a canonical
system includes all the canonical systems in a rational interval (a,b].
Conversely two address readings force membership in such an interval. -/
namespace ReasonProblem.Continuum
open Current Continuum.Order StabilitySearch Completions Evidence Possibility
noncomputable section

def inside (a b : ℚ) (x : Number) := (a : Number) < x ∧ x ≤ (b : Number)

def inspectAll (s : Line) := answer s.val

theorem observable_interval (a b : ℚ) :
    Observable inspectAll (fun s => inside a b (number s)) := by
  intro s h
  let l := (ask a).address
  let r := (ask b).address
  refine ⟨per s.val l ++ per s.val r,fun t e => ?_⟩
  have m : look s.val l = look t.val l := evidence l
    (fun q u => e _ (List.mem_append_left _ u))
  have n : look s.val r = look t.val r := evidence r
    (fun q u => e _ (List.mem_append_right _ u))
  have p : look s.val l = true := (reads_lt _ _).mpr h.1
  have q : ¬look s.val r = true := fun g => h.2.not_gt ((reads_lt _ _).mp g)
  exact ⟨(reads_lt _ _).mp (m ▸ p : look t.val l = true),
    le_of_not_gt fun g => q (n.trans ((reads_lt _ _).mpr g))⟩

def bits (x : Number) := pattern (post x.yes)

theorem digit (x : Number) (q : Request) (i : ℕ) (e : q.address = standard.symm i) :
    bits x i = true ↔ (val q : Number) < x := by
  simp only [bits,pattern,decide_eq_true_eq,← e,at_address,← reads_lt,spellings]

theorem blank (x : Number) (i : ℕ) (e : ¬∃ q : Request, q.address = standard.symm i) :
    bits x i = false := by
  have no : ¬post x.yes (standard.symm i) := fun ⟨q,h,_⟩ => e ⟨q,h⟩
  simp [bits,pattern,no]

theorem one_window (x : Number) (n : ℕ) :
    ∃ a b, inside a b x ∧ ∀ y, inside a b y → Prefix (bits x) (bits y) n := by
  induction n with
  | zero =>
    obtain ⟨a,h⟩ := x.ok.accepts
    obtain ⟨b,k⟩ := x.ok.rejects
    exact ⟨val a,val b,⟨(reads_lt _ _).mp ((spellings _ _).mpr h),
      le_of_not_gt fun t => k ((spellings _ _).mp ((reads_lt _ _).mpr t))⟩,
      fun _ _ _ t => (Nat.not_lt_zero _ t).elim⟩
  | succ n ih =>
    obtain ⟨a,b,g,r⟩ := ih
    suffices ∃ c d, inside c d x ∧ ∀ y, inside c d y →
        inside a b y ∧ bits x n = bits y n by
      obtain ⟨c,d,t,m⟩ := this
      refine ⟨c,d,t,fun y e i j => ?_⟩
      rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ j) with u|rfl
      · exact r y (m y e).1 _ u
      exact (m y e).2
    by_cases u : ∃ q : Request, q.address = standard.symm n
    · obtain ⟨q,t⟩ := u
      by_cases v : (val q : Number) < x
      · refine ⟨max a (val q),b,⟨by simp [g.1,v],g.2⟩,fun y h => ?_⟩
        obtain ⟨z,w⟩ := max_lt_iff.mp (by simpa only [Rat.cast_max] using h.1 :
          max (a : Number) (val q : Number) < y)
        exact ⟨⟨z,h.2⟩,((digit x q n t).mpr v).trans ((digit y q n t).mpr w).symm⟩
      refine ⟨a,min b (val q),⟨g.1,by simp [g.2,le_of_not_gt v]⟩,fun y h => ?_⟩
      obtain ⟨z,w⟩ := le_min_iff.mp (by simpa only [Rat.cast_min] using h.2 :
        y ≤ min (b : Number) (val q : Number))
      exact ⟨⟨h.1,z⟩,(Bool.eq_false_iff.mpr (mt (digit x q n t).mp v)).trans
        (Bool.eq_false_iff.mpr (mt (digit y q n t).mp w.not_gt)).symm⟩
    exact ⟨a,b,g,fun y h => ⟨h,(blank _ _ u).trans (blank _ _ u).symm⟩⟩

theorem neighborhood (x : Number) (qs : List (Question I)) :
    ∃ a b, inside a b x ∧ ∀ y, inside a b y → Agree inspectAll qs (give x) (give y) := by
  obtain ⟨n,r⟩ := finite_record qs
  obtain ⟨a,b,h,k⟩ := one_window x n
  exact ⟨a,b,h,fun y t => r _ _ (k y t)⟩

end
end ReasonProblem.Continuum
