import ReasonProblem.Translation.Limit

/-! Search for one verified estimate and a stage sufficiently close
to it. The certificate is just the two indices together. -/
namespace ReasonProblem.Interpret.Recursive
open Current Quantity Script Simulate Instructions Measure Thirds CollectionRatioSyntax
variable {s : Search}

def near (e : s.Estimates) (i k j : Count) :=
  e.accept (Ratio.half i) k &&
    Ratio.test (e.reply (Ratio.half i) k) (s.current j +ᵣ Ratio.eps i)

def witness (e : s.Estimates) : Certificate :=
  let k := fstCode.after (last .num .num)
  let j := sndCode.after (last .num .num)
  let i := previous .num .num
  let a := (Measure.half i).withOther k
  ⟨fun x y => if near e x (firstPart y) (lastPart y) then next (lastPart y) else zero,
    conditional (and (e.check.after a)
      (Measure.test (e.read.after a) (Measure.plus (s.program.after j) (Measure.eps i))))
      (more j) (Instructions.value Two zero)⟩

theorem unpack_pair (k j : Count) :
    firstPart (pack k j) = k ∧ lastPart (pack k j) = j := by
  have e := unpack (pack k j)
  rw [pack_eq,Nat.unpair_pair] at e
  exact ⟨standard.injective e.1,standard.injective e.2⟩

theorem success (e : s.Estimates) (i : Count) : ∃ j, (witness e).Reports i j := by
  obtain ⟨k,b⟩ := e.total (Ratio.half i)
  have small := almost (e.near _ _ b)
  have pos : 0 < number (Ratio.eps (Ratio.half i)) := by rw [Interpret.eps]; positivity
  have u : ∃ j, e.reply (Ratio.half i) k ≤ᵣ s.current j +ᵣ Ratio.eps i := by
    by_contra! h
    have t : supremum s ≤ number (e.reply (Ratio.half i) k) - number (Ratio.eps i) := by
      apply (has_sup s).2
      rintro _ ⟨j,rfl⟩
      rw [real_term]
      have a := lt_of_not_ge (mt (le_ratio _ _).mpr (h j))
      rw [sum] at a
      linarith
    linarith [two_parts i]
  obtain ⟨j,h⟩ := u
  refine ⟨j,pack k j,?_⟩
  change (if near e i (firstPart (pack k j)) (lastPart (pack k j)) then
    next (lastPart (pack k j)) else zero) = _
  rw [(unpack_pair _ _).1,(unpack_pair _ _).2]
  exact ite_eq_left ((both_iff _ _).mpr ⟨b,(Ratio.test_iff _ _).mpr h⟩)

theorem true_upper (e : s.Estimates) (i j : Count) (h : (witness e).Reports i j) :
    supremum s ≤ number (s.current j) + number (Ratio.eps i) := by
  obtain ⟨m,g⟩ := h
  change (if near e i (firstPart m) (lastPart m) then next (lastPart m) else zero) = _ at g
  split at g
  · rename_i a
    obtain ⟨b,c⟩ := (both_iff _ _).mp a
    have t := (le_ratio _ _).mp ((Ratio.test_iff _ _).mp c)
    rw [sum,Arithmetic.cancel g] at t
    exact ((upper_iff _ _).mp (e.bound _ _ b)).trans t
  exact (Arithmetic.no_zero _ g.symm).elim

theorem rate_iff (s : Search) :
    (∃ f, Computable f ∧ Rate s f) ↔ Effective (supremum s) := by
  refine ⟨fun ⟨_,c,h⟩ => gives_limit c h,?_⟩
  intro h
  obtain ⟨e⟩ := (estimates_iff _).mp h
  obtain ⟨f,c,k⟩ := select_report _ (success e)
  refine ⟨f,c,?_⟩
  intro i j l b d
  have t := true_upper e _ _ (k (standard.symm i))
  rw [standard.apply_symm_apply,Interpret.eps,standard.apply_symm_apply,← real_term,
    ← show term s (f i) = values s (standard.symm (f i)) by rw [term_eq]] at t
  have high (z : ℕ) : term s z ≤ supremum s := by
    rw [term_eq]
    exact (has_sup s).1 ⟨_,rfl⟩
  exact abs_le.mpr (by constructor <;> linarith [increasing s b,increasing s d,high j,high l])

end ReasonProblem.Interpret.Recursive
