import ReasonProblem.Storage.Read

/-! Exactly which current participants are inscriptions? The common row
of shares comes from the space paper. No row length is supplied to Read. -/
namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper Filter
variable {I : Type} {a b c : I}

theorem grid (ab : a ≠ b) (n : ℕ) (x : ℝ) (hx : 0 < x) (lt : x < 1)
    (m : ℤ) (count : (m : ℝ) = 2^n * x) :
    ∃ w, share a b w = x ∧ w.length < n := by
  induction n generalizing x m with
  | zero =>
    rw [pow_zero,one_mul] at count
    subst x
    have p : 0 < m := by exact_mod_cast hx
    have q : m < 1 := by exact_mod_cast lt
    omega
  | succ n ih =>
    rcases lt_trichotomy x (1/2) with h|h|h
    · obtain ⟨w,e,k⟩ := ih (2*x) (by linarith) (by linarith) m
        (by rw [count,pow_succ]; ring)
      refine ⟨false :: w,?_,Nat.succ_lt_succ k⟩
      rw [low ab,e]; ring
    · exact ⟨[],(middle ab).trans h.symm,Nat.zero_lt_succ _⟩
    · obtain ⟨w,e,k⟩ := ih (2*x - 1) (by linarith) (by linarith) (m - 2^n)
        (by push_cast; rw [count,pow_succ]; ring)
      refine ⟨true :: w,?_,Nat.succ_lt_succ k⟩
      rw [high,e]; ring

theorem denominator (ab : a ≠ b) (w : List Bool) :
    ∃ m : ℤ, (m : ℝ) = 2^(w.length+1) * share a b w := by
  induction w with
  | nil => exact ⟨1,by rw [middle ab]; norm_num⟩
  | cons i w h =>
    obtain ⟨m,e⟩ := h
    cases i
    · refine ⟨m,?_⟩
      rw [low ab,List.length_cons,pow_succ _ (w.length+1),e]; ring
    · refine ⟨2^(w.length+1)+m,?_⟩
      push_cast
      rw [high,List.length_cons,pow_succ _ (w.length+1),e]; ring

theorem minimum (ab : a ≠ b) (w : List Bool) (n : ℕ) (m : ℤ)
    (count : (m : ℝ) = 2^n * share a b w) : w.length < n := by
  obtain ⟨v,g,k⟩ := grid ab n _ (inside ab w).1 (inside ab w).2 m count
  exact unique ab v w g ▸ k

variable [Fintype I] {u : W I}

def OnBoth (a b : I) (u : W I) :=
  Valid u ∧ 0 < u a ∧ 0 < u b ∧ ∀ j, a ≠ j → b ≠ j → u j = 0

theorem mass_two (ab : a ≠ b) (h : Valid u)
    (only : ∀ j, a ≠ j → b ≠ j → u j = 0) : u a + u b = 1 := by
  classical
  have sub : ({a,b} : Finset I) ⊆ Finset.univ := Finset.subset_univ _
  have e := Finset.sum_subset (f := u) sub fun i _ m =>
    only i (fun h => m (h ▸ Finset.mem_insert_self _ _))
      (fun h => m (h ▸ Finset.mem_insert_of_mem (Finset.mem_singleton_self _)))
  simpa [ab] using e.trans h.mass

theorem precisely (ab : a ≠ b) :
    OnBoth a b u ↔ ∃ w, weights (spell a b w) = u := by
  constructor
  · rintro ⟨h,l,r,only⟩
    have sum := mass_two ab h only
    obtain ⟨n,p⟩ := (show ∀ᶠ n : ℕ in atTop, ∀ i, ∃ m : ℤ, (m:ℝ) = 2^n * u i
        from h.count).exists
    obtain ⟨m,e⟩ := p b
    obtain ⟨w,g,_⟩ := grid ab n (u b) r (by linarith) m e
    refine ⟨w,?_⟩
    have pair := mass_two ab (valid_weights (spell a b w)) (fun _ ha hb => outside ha hb w)
    change weights (spell a b w) b = _ at g
    funext i
    by_cases ai : a = i
    · subst i; linarith
    by_cases bi : b = i
    · exact bi ▸ g
    exact (outside ai bi w).trans (only i ai bi).symm
  rintro ⟨w,rfl⟩
  have h := valid_weights (spell a b w)
  have only := fun i (ha : a ≠ i) (hb : b ≠ i) => outside ha hb w
  have r : weights (spell a b w) b < 1 := (inside ab w).2
  exact ⟨h,by linarith [mass_two ab h only],(inside ab w).1,only⟩

theorem read_every (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c)
    (h : OnBoth a b u) : ∃! w, Read s a b c u [] w := by
  obtain ⟨w,rfl⟩ := (precisely ab).mp h
  exact ⟨w,(read_iff s ab ac bc w w).mpr rfl,fun z g => (read_iff s ab ac bc w z).mp g⟩

end ReasonProblem.Inscription
