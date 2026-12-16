import ReasonProblem.Translation.Rational
import ReasonProblem.Series.Equivalent

/-! For the increasing sequences built from searches, the ordinary
limit is computable exactly when each request has a finitely checked
upper estimate. -/
namespace ReasonProblem.Interpret.Recursive
open Current Script Instructions Simulate Measure CollectionRatioSyntax Thirds
variable {s : Search}

theorem upper_iff (s : Search) (a : Ratio) :
    Bounds s.items a ↔ supremum s ≤ number a := by
  constructor
  · intro h
    apply (has_sup s).2
    rintro _ ⟨i,rfl⟩
    rw [real_term]
    exact (le_ratio _ _).mp ((Name.exact_le _ _).mp (h i))
  intro h i
  apply (Name.exact_le _ _).mpr
  apply (le_ratio _ _).mpr
  rw [← real_term]
  exact ((has_sup s).1 ⟨i,rfl⟩).trans h

theorem almost {a : Ratio} {i : Count}
    (h : ∀ q, Bounds s.items q → a ≤ᵣ q +ᵣ Ratio.eps i) :
    number a ≤ supremum s + number (Ratio.eps i) := by
  by_contra! e
  obtain ⟨q,l,u⟩ := exists_rat_btwn (show supremum s < number a - number (Ratio.eps i) by linarith)
  have pos : 0 ≤ q := by exact_mod_cast (in_unit s).1.trans l.le
  obtain ⟨b,t⟩ := all_ratios q pos
  have w := (le_ratio _ _).mp (h b ((upper_iff _ _).mpr (l.le.trans_eq t.symm)))
  rw [sum,t] at w
  linarith

def estimated (e : s.Estimates) : Certificate :=
  ⟨fun i k => if e.accept i k then next (storePoint (e.reply i k) Ratio.none) else zero,
    conditional e.check (more (encodes e.read (Measure.literal _ Ratio.none))) (Instructions.value _ zero)⟩

theorem estimates_effective (e : s.Estimates) : Effective (supremum s) := by
  have t (i : Count) : ∃ y, (estimated e).Reports i y := by
    obtain ⟨k,h⟩ := e.total i
    exact ⟨_,k,ite_eq_left h⟩
  obtain ⟨f,c,m⟩ := select_report _ t
  refine ⟨f,c,?_⟩
  intro n
  obtain ⟨i,rfl⟩ := standard.surjective n
  obtain ⟨k,g⟩ := m i
  change (if e.accept i k then next (storePoint (e.reply i k) Ratio.none) else zero) = _ at g
  split at g
  · rename_i h
    have eq := congrArg standard (Arithmetic.cancel g)
    rw [standard.apply_symm_apply] at eq
    rw [← eq,rational_eq,Interpret.none,sub_zero,← Interpret.eps]
    have b := (upper_iff _ _).mp (e.bound i k h)
    have a := almost (e.near i k h)
    exact (abs_of_nonneg (sub_nonneg.mpr b)).trans_le (sub_le_iff_le_add'.mpr a)
  exact (Arithmetic.no_zero _ g.symm).elim

def candidate (d : Certificate) (i k : Count) :=
  positive (d.read (Ratio.half i) k) +ᵣ Ratio.eps (Ratio.half i)

def prepare (d : Certificate) : Writes Two (fun u => candidate d u.1 u.2) :=
  let h := Measure.half (previous .num .num)
  Measure.plus (projects.after (d.result.after (h.withOther (last _ _)))) (Measure.eps h)

theorem effective_estimates (h : Effective (supremum s)) : Nonempty s.Estimates := by
  obtain ⟨f,c,g⟩ := h
  obtain ⟨d,e⟩ := (total_graph f).mp c
  have total (i : Count) : ∃ k, d.accepts (Ratio.half i) k = true := by
    obtain ⟨k,w⟩ := (e (Ratio.half i) _).mpr (standard.apply_symm_apply _)
    exact ⟨k,(d.gets w).1⟩
  have good (i k : Count) (w : d.accepts (Ratio.half i) k = true) :
      supremum s ≤ number (candidate d i k) ∧
        number (candidate d i k) ≤ supremum s + number (Ratio.eps i) := by
    have eq := (e _ _).mp ⟨k,d.retrieves w⟩
    have bound := abs_le.mp (g (standard (Ratio.half i)))
    rw [← Interpret.eps] at bound
    rw [candidate,sum,positive_eq,eq,← two_parts i]
    have pos := (in_unit s).1
    have err := nonneg (Ratio.eps (Ratio.half i))
    rcases le_total 0 (rational (f (standard (Ratio.half i))) : ℝ) with r|r
    · rw [max_eq_left r]
      constructor <;> linarith
    rw [max_eq_right r]
    constructor <;> linarith
  refine ⟨fun i => d.accepts (Ratio.half i),candidate d,
    d.check.after ((Measure.half (previous _ _)).withOther (last _ _)),prepare d,total,
    fun i k w => (upper_iff _ _).mpr (good i k w).1,?_⟩
  intro i k w q b
  apply (le_ratio _ _).mpr
  rw [sum]
  exact (good i k w).2.trans (add_le_add_left ((upper_iff _ _).mp b) _)

theorem estimates_iff (s : Search) :
    Effective (supremum s) ↔ Nonempty s.Estimates :=
  ⟨effective_estimates,fun ⟨e⟩ => estimates_effective e⟩

theorem answers_iff (s : Search) :
    Effective (supremum s) ↔ Nonempty s.Replies :=
  (estimates_iff _).trans s.certificates

theorem impossible : ¬Effective (supremum full) :=
  fun h => no_replies ((answers_iff _).mp h)

end ReasonProblem.Interpret.Recursive
