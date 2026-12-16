import ReasonProblem.Series.Omission
import ReasonProblem.Interpret.Coverage

/-! A specific ordinary cut outside the image. The direct theorem
no_signed is complete before real numbers enter the comparison. -/
namespace ReasonProblem.Interpret
noncomputable section
open Current CollectionOrderSyntax CollectionRatioSyntax Measure MeasureNotation
  Measure.Balance BalanceNotation Script Thirds

def values (s : Search) (i : Count) := value (s.signed i)
def supremum (s : Search) := sSup (Set.range (values s))

theorem real_term (s : Search) (i : Count) : values s i = number (s.current i) :=
  (embed_real _).trans (constant _)

theorem has_sup (s : Search) : IsLUB (Set.range (values s)) (supremum s) := by
  refine isLUB_csSup (s := Set.range (values s)) ⟨_,zero,rfl⟩ ?_
  refine ⟨value Balance.unit,?_⟩
  rintro _ ⟨i,rfl⟩
  exact (le_balance _ _).mp (s.signed_bound i)

theorem in_unit (s : Search) : 0 ≤ supremum s ∧ supremum s ≤ 1 := by
  have e : 0 ≤ values s zero := (nonneg _).trans_eq (real_term _ _).symm
  refine ⟨e.trans ((has_sup s).1 ⟨_,rfl⟩),(has_sup s).2 ?_⟩
  rintro _ ⟨i,rfl⟩
  rw [real_term,← one]
  exact (le_ratio _ _).mp (bounded _ _)

theorem monotone (s : Search) : Monotone (fun n : ℕ => values s (standard.symm n)) := by
  intro i j k
  dsimp only
  rw [real_term,real_term]
  exact (le_ratio _ _).mp (s.grows ((le_numbers _ _).mpr (by simpa using k)))

theorem real_limit (s : Search) : Filter.Tendsto (fun n : ℕ => values s (standard.symm n))
    Filter.atTop (nhds (supremum s)) := by
  apply tendsto_atTop_isLUB (monotone s)
  have e : Set.range (fun n : ℕ => values s (standard.symm n)) = Set.range (values s) := by
    apply Set.Subset.antisymm
    · rintro _ ⟨n,rfl⟩
      exact ⟨_,rfl⟩
    rintro _ ⟨i,rfl⟩
    exact ⟨standard i,congrArg (values s) (standard.symm_apply_apply i)⟩
  rw [e]
  exact has_sup s

theorem represents (s : Search) (x : Balance) :
    value x = supremum s ↔ LeastOf s.signed x := by
  apply Iff.trans _ (least _ _).symm
  exact ⟨fun h => h.symm ▸ has_sup s,fun h => h.unique (has_sup s)⟩

theorem search_iff (s : Search) :
    (∃ p, approximates p (supremum s)) ↔ Nonempty s.Decision :=
  (coverage _).symm.trans ((exists_congr (represents s)).trans
    (s.sign_iff.trans s.name_iff))

theorem omitted (p : Raw) : ¬approximates p (supremum diagonal) :=
  fun h => absent ((search_iff _).mp ⟨p,h⟩)

theorem omitted_cut (x : Balance) : cut x ≠ Numbers.lowerCut (supremum diagonal) :=
  fun h => no_signed ⟨x,(represents _ x).mp (Numbers.real_line.injective h)⟩

end
end ReasonProblem.Interpret
