import ReasonProblem.Interpret.Balance

/-! Which conventional cuts are covered? The approximator writes one
signed ratio per request and need not supply a name or an order test. -/
namespace ReasonProblem.Interpret
noncomputable section
open Current CollectionOrderSyntax CollectionRatioSyntax MeasureNotation BalanceNotation
  Measure Measure.Balance Measure.Balance.SignedSequence Script

def approximates (p : Raw) (r : ℝ) :=
  ∀ i, |value (Balance.answer p i) - r| ≤ number (Ratio.eps i)

theorem approx {p : Raw} {x : Balance} : Fits p x ↔ approximates p (value x) :=
  forall_congr' fun _ => close _ _ _

theorem two_parts (n : Count) :
    number (Ratio.eps (Ratio.half n)) + number (Ratio.eps (Ratio.half n)) =
      number (Ratio.eps n) :=
  (sum _ _).symm.trans ((eq_ratio _ _).mp (Ratio.two_parts _))

theorem regular {p : Raw} {r : ℝ} (h : approximates p r) :
    (sequence p).CauchyAt two_requests := by
  intro n i j a b
  rw [two_at n] at a b
  have u := abs_le.mp ((h i).trans ((le_ratio _ _).mp (Ratio.smaller a)))
  have v := abs_le.mp ((h j).trans ((le_ratio _ _).mp (Ratio.smaller b)))
  change (Balance.answer p i).Within (Balance.answer p j) _
  rw [within]
  linarith [two_parts n]

theorem agreements {p : Raw} {r : ℝ} (h : approximates p r) :
    value (limit (regular h)) = r := by
  let x := limit (regular h)
  have err (n : Count) : |value x - r| ≤ number (Ratio.eps n) := by
    let k := Ratio.half n
    let j := eval two_requests k
    have a : (Balance.answer p j).Close x k := no_loss (regular h) k j (Quantity.le_self _)
    have b := abs_le.mp ((close _ _ _).mp a)
    have c : number (Ratio.eps j) ≤ number (Ratio.eps k) := by
      rw [show j = Ratio.half k from two_at k]
      exact (le_ratio _ _).mp (Ratio.halve_le _)
    have d := abs_le.mp ((h j).trans c)
    have e : number (Ratio.eps k) + number (Ratio.eps k) = number (Ratio.eps n) := two_parts n
    apply abs_le.mpr
    constructor <;> linarith
  exact le_antisymm (closed fun n => by linarith [(abs_le.mp (err n)).2])
    (closed fun n => by linarith [(abs_le.mp (err n)).1])

theorem coverage (r : ℝ) : (∃ x, value x = r) ↔ ∃ p, approximates p r :=
  ⟨fun ⟨x,e⟩ => ⟨_,e ▸ approx.mp (fits x)⟩,fun ⟨_,h⟩ => ⟨_,agreements h⟩⟩

theorem covers_cut (c : Numbers.Cut) :
    (∃ x, cut x = c) ↔ ∃ r p, Numbers.lowerCut r = c ∧ approximates p r :=
  ⟨fun ⟨x,e⟩ => ⟨_,_,e,approx.mp (fits x)⟩,
    fun ⟨_,_,e,h⟩ => ⟨_,(congrArg Numbers.lowerCut (agreements h)).trans e⟩⟩

theorem tendsto {s : SignedSequence} {r : Code .num .num} {x : Balance}
    (h : s.ConvergesAt x r) :
    Filter.Tendsto (fun i : ℕ => value (s.term (standard.symm i))) Filter.atTop (nhds (value x)) := by
  apply Metric.tendsto_atTop.mpr
  intro ε pos
  obtain ⟨n,e⟩ := epsilon pos
  refine ⟨standard (eval r n),?_⟩
  intro i hi
  have ge : eval r n ≤ₙ standard.symm i :=
    (le_numbers _ _).mpr (by rw [standard.apply_symm_apply]; exact hi)
  rw [Real.dist_eq]
  exact ((close _ _ _).mp (h _ _ ge)).trans_lt e

end
end ReasonProblem.Interpret
