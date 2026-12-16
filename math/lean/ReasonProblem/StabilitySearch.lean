import ReasonProblem.NumeralQuestion

/-! Three present individuals. The search in Stability terminates in
each completion. No finite list of candidate indices covers the premise. -/
namespace ReasonProblem.StabilitySearch
open ReasonSpace ReasonSpace.Paper Numerals
noncomputable section

abbrev I := Fin 3
abbrev World := Laws I
def A : W I := atom 0
def B : W I := atom 1
def X : W I := atom 2

def candidate (k : ℕ) := mix A B k
def premise (s : World) := s.favors A X B
def wins (k : ℕ) (s : World) := s.favors A X (candidate k)

theorem initial : Ask A X B := ask_atoms (by decide) (by decide) (by decide)

theorem candidate_eq (k : ℕ) : candidate k = weights (trial (1:I) 0 k) := by
  induction k with
  | zero => exact mix_zero _ _
  | succ k h =>
    unfold candidate at *
    rw [mix_succ, h, pair_comm]
    rfl

theorem formed (k : ℕ) : Formed (candidate k) := by
  rw [candidate_eq]
  exact legal (by decide) (trial_ok _ _ _).1

theorem positive {k : ℕ} (hk : 0 < k) : 0 < candidate k 1 := by
  have lt : share k < 1 := pow_lt_one₀ (by norm_num) (by norm_num) hk.ne'
  simp [candidate,mix,A,B]
  linarith

theorem permitted {k : ℕ} (hk : 0 < k) : Ask A X (candidate k) := by
  have g := positive hk
  exact ⟨initial.subject, initial.first, (formed k).valid, initial.px,
    Numerals.apart 1 (by simpa [A] using g.ne),
    Numerals.apart 1 (by simpa [X] using g.ne),0,2,1,by simp [A],by simp [X],g,
    by decide, by decide, by decide⟩

theorem terminates (s : World) (h : premise s) : ∃ k, 0 < k ∧ wins k s := by
  obtain ⟨k,pos,ok,no⟩ := s.stable initial h.2
  exact ⟨k,pos,(s.total ok).resolve_right no,no⟩

abbrev Parameter := {r : ℝ // r ∈ Set.Ioo (0:ℝ) 1}
def draw (r : Parameter) : I → ℝ := ![0,1,-r.val]
theorem inj (r : Parameter) : Function.Injective (draw r) := by
  have pos := r.property.1
  intro i j h
  fin_cases i <;> fin_cases j <;> norm_num [draw] at * <;> linarith

def world (r : Parameter) := ofDrawing _ (inj r)
theorem represents (r : Parameter) : RepresentsAll (draw r) (world r) :=
  converse _ (inj r)

theorem different : Function.Injective world := by
  intro r t h
  have other : RepresentsAll (draw t) (world r) := h.symm ▸ represents t
  have eq := (represents r).ratio other (show (0:I) ≠ 1 by decide) 0 2
  apply Subtype.ext
  simpa [draw,Real.dist_eq,abs_of_pos r.property.1,abs_of_pos t.property.1] using eq

theorem starts (r : Parameter) : premise (world r) := by
  apply ((represents r).favors initial).mpr
  simpa [X,A,B,mark_atom,draw,Real.dist_eq,abs_of_pos r.property.1] using r.property.2

theorem location (r : Parameter) (k : ℕ) :
    mark (draw r) (candidate k) = 1 - share k := by
  induction k with
  | zero => simp [candidate,A,mark_atom,share,draw]
  | succ k ih =>
    unfold candidate at *
    rw [mix_succ,mark_pair,ih]
    simp [B,mark_atom,draw,midpoint_eq_smul_add,invOf_eq_inv,share,pow_succ]
    ring

theorem late (N : ℕ) : ∃ s : World, premise s ∧
    ∀ k, 0 < k → k ≤ N → s.favors A (candidate k) X := by
  have pos : 0 < share N := by unfold share; positivity
  have le : share N ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
  let r : Parameter := ⟨1 - share N / 2,by constructor <;> linarith⟩
  refine ⟨world r,starts r,?_⟩
  intro k hk kn
  have g : share N ≤ share k := pow_le_pow_of_le_one (by norm_num) (by norm_num) kn
  have q : share k ≤ 1 := pow_le_one₀ (by norm_num) (by norm_num)
  apply ((represents r).favors (permitted hk).rev).mpr
  rw [location]
  simp only [A,X,mark_atom,Real.dist_eq]
  change |(0:ℝ) - (1 - share k)| < |0 - -r.val|
  rw [zero_sub,abs_neg,abs_of_nonneg (by linarith : 0 ≤ 1 - share k),
      sub_neg_eq_add,zero_add,abs_of_pos r.property.1]
  change 1 - share k < 1 - share N / 2
  linarith

theorem no_finite_list (ks : List ℕ) :
    ∃ s : World, premise s ∧ ∀ k ∈ ks, 0 < k → ¬wins k s := by
  obtain ⟨s,h,all⟩ := late (ks.toFinset.sup id)
  refine ⟨s,h,fun k m hk w => ?_⟩
  exact (all k hk (Finset.le_sup (f := id) (List.mem_toFinset.mpr m))).2 w.1

end
end ReasonProblem.StabilitySearch
