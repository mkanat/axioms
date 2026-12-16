import ReasonProblem.Translation.Supremum

/-! The explicit increasing sequence of ordinary rationals. Even a
computable time after which all later pairs are close would suffice
to compute its limit. -/
namespace ReasonProblem.Interpret.Recursive
open Current Script Measure Thirds Filter
noncomputable section

def encoded (s : Search) (n : ℕ) :=
  standard (storePoint (s.current (standard.symm n)) Ratio.none)

theorem terms (s : Search) : Computable (encoded s) := by
  unfold encoded
  apply output (f := fun i => storePoint (s.current i) Ratio.none)
  exact encodes (s := .num) (a := s.current) (b := fun _ => Ratio.none) s.program
    (Measure.literal _ Ratio.none)

def term (s : Search) (i : ℕ) := (rational (encoded s i) : ℝ)

theorem term_eq (s : Search) : term s = fun n => values s (standard.symm n) := by
  funext n
  rw [term,encoded,rational_eq,Interpret.none,sub_zero,real_term]

theorem increasing (s : Search) : Monotone (term s) := (term_eq s).symm ▸ monotone s

theorem range (s : Search) (i : ℕ) : term s i ∈ Set.Icc (0 : ℝ) 1 := by
  rw [term_eq]
  exact ⟨(nonneg _).trans_eq (real_term _ _).symm,
    ((has_sup s).1 ⟨_,rfl⟩).trans (in_unit _).2⟩

theorem converges (s : Search) : Tendsto (term s) atTop (nhds (supremum s)) := by
  rw [term_eq]
  exact real_limit s

def Rate (s : Search) (f : ℕ → ℕ) :=
  ∀ n i j, f n ≤ i → f n ≤ j → |term s i - term s j| ≤ 1 / ((n : ℝ) + 1)

theorem gives_limit {s : Search} {f : ℕ → ℕ} (c : Computable f) (h : Rate s f) :
    Effective (supremum s) := by
  refine ⟨_,(terms s).comp c,fun i => ?_⟩
  change |term s (f i) - supremum s| ≤ _
  apply le_of_tendsto ((tendsto_const_nhds.sub (converges s)).abs)
  exact eventually_atTop.2 ⟨f i,fun j e => h i _ j le_rfl e⟩

theorem no_rate : ¬∃ f, Computable f ∧ Rate full f :=
  fun ⟨_,c,h⟩ => impossible (gives_limit c h)

theorem specker :
    Computable (encoded full) ∧ Monotone (term full) ∧
    (∀ i, term full i ∈ Set.Icc (0 : ℝ) 1) ∧
    Tendsto (term full) atTop (nhds (supremum full)) ∧
    ¬Effective (supremum full) ∧ ¬∃ f, Computable f ∧ Rate full f :=
  ⟨terms _,increasing _,range _,converges _,impossible,no_rate⟩

end
end ReasonProblem.Interpret.Recursive
