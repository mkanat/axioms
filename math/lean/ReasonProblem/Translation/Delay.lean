import ReasonProblem.Derivation.Delay
import ReasonProblem.Translation.Strict

/-! Even with the ordinary limit supplied as the constant 1, the
sequence encoding the search for completed evaluations has no direct rate. -/
namespace ReasonProblem.Interpret.Recursive
open Current Script Quantity CollectionOrderSyntax CollectionRatioSyntax Measure
  Derivation.Index Thirds

theorem rate_direct (s : Search) (p : Code .num .num) :
    Rate s (numbers p) ↔ s.sequence.CauchyAt p := by
  have t (x : Count) : term s (standard x) = number (s.current x) := by
    simp only [term_eq,standard.symm_apply_apply,real_term]
  have e (n : Count) : numbers p (standard n) = standard (eval p n) := by
    rw [numbers,standard.symm_apply_apply]
  constructor
  · intro h n i j a b
    have g := h (standard n) (standard i) (standard j)
    rw [e n,t i,t j,← Interpret.eps n] at g
    apply Name.within
    intro _ _
    apply (le_ratio (s.current i) (s.current j +ᵣ Ratio.eps n)).mpr
    rw [sum]
    exact sub_le_iff_le_add'.mp (abs_le.mp
      (g ((le_numbers _ _).mp a) ((le_numbers _ _).mp b))).2
  intro h n i j
  obtain ⟨n,rfl⟩ := standard.surjective n
  obtain ⟨i,rfl⟩ := standard.surjective i
  obtain ⟨j,rfl⟩ := standard.surjective j
  rw [e,t,t,← Interpret.eps]
  have u (x y : Count) (a : standard (eval p n) ≤ standard x) (b : standard (eval p n) ≤ standard y) :
      number (s.current x) ≤ number (s.current y) + number (Ratio.eps n) := by
    rw [← sum]
    exact (le_ratio _ _).mp ((h n x y ((le_numbers _ _).mpr a)
      ((le_numbers _ _).mpr b)).reply zero zero)
  intro a b
  exact abs_le.mpr (by constructor <;> linarith [u i j a b,u j i b a])

theorem exactly_one : supremum waiting = 1 := by
  apply le_antisymm (in_unit waiting).2
  apply closed
  intro n
  obtain ⟨q,k,e⟩ := exists_rat_btwn
    (show supremum waiting < supremum waiting + number (Ratio.eps n) from
      lt_add_of_pos_right _ (by rw [Interpret.eps]; positivity))
  have pos : 0 ≤ q := by exact_mod_cast (in_unit waiting).1.trans k.le
  obtain ⟨u,w⟩ := all_ratios q pos
  have b := (upper_iff waiting u).mpr (k.le.trans_eq w.symm)
  have l := (le_ratio Ratio.one u).mp (known.2 _ b zero zero)
  rw [one,w] at l
  exact l.trans e.le

theorem known_limit :
    Filter.Tendsto (term waiting) Filter.atTop (nhds 1) ∧
    (∃ f, Computable f ∧ Rate waiting f) ∧
    (∀ p, ¬Rate waiting (numbers p)) := by
  refine ⟨exactly_one ▸ converges waiting,(rate_iff _).mpr ?_,
    fun p h => Derivation.Index.no_rate ⟨_,(rate_direct _ _).mp h⟩⟩
  exact (answers_iff _).mpr ⟨always.allow⟩

end ReasonProblem.Interpret.Recursive
