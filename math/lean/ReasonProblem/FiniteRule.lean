import ReasonProblem.LineTests
import ReasonSpace.Foundations.Regrouping
import Mathlib.NumberTheory.Real.Irrational

/-! A finite rational rule for predicting an answer from written
participants. No completion or real number occurs in the rule. -/
namespace ReasonProblem.FiniteRule
open ReasonSpace ReasonSpace.Paper StabilitySearch LineTests Evidence Filter Topology
open Completions (answer)
abbrev Q := Completions.Question I

def coeff : Term I → Form
  | .point i => (if i = 1 then 1 else 0, if i = 2 then -1 else 0)
  | .joint a b => (((coeff a).1 + (coeff b).1)/2, ((coeff a).2 + (coeff b).2)/2)

theorem coeff_ok (a : Term I) : codes (coeff a) (weights a) := by
  induction a with
  | point i =>
    change codes (coeff (.point i)) (Paper.atom i)
    fin_cases i <;> norm_num [coeff,codes]
  | joint a b ha hb =>
    change codes (coeff (.joint a b)) (pair (weights a) (weights b))
    simp only [codes,coeff,pair_apply]
    push_cast
    rw [ha.1,hb.1,ha.2,hb.2]
    constructor <;> ring

def nonpos (p : Form) : Bool :=
  if 0 ≤ p.2 then decide (p.1 ≤ 0 ∧ p.2^2 ≤ 2*p.1^2)
  else decide (p.1 ≤ 0 ∨ 2*p.1^2 ≤ p.2^2)

def predict (a b c : Term I) : Bool :=
  let p := coeff a
  let x := coeff b
  let y := coeff c
  (nonpos (-(plus p x y)) && nonpos (minus p x y)) ||
    (nonpos (plus p x y) && nonpos (-(minus p x y)))

noncomputable section
def target : Parameter :=
  ⟨Real.sqrt 2 / 2, by
    have pos : 0 < Real.sqrt 2 := by positivity
    have e := Real.sq_sqrt (by norm_num : (0:ℝ) ≤ 2)
    constructor <;> nlinarith⟩

theorem irr (q : ℚ) : target.val ≠ q := by
  intro h
  apply irrational_sqrt_two.ne_rat (2*q)
  push_cast
  change Real.sqrt 2 / 2 = q at h
  linarith

theorem nonpos_iff (p : Form) : nonpos p = true ↔ signAt target.val p := by
  have sq : ((p.2:ℝ)*target.val)^2 = (p.2:ℝ)^2 / 2 := by
    rw [mul_pow]
    change _ * (Real.sqrt 2 / 2)^2 = _
    rw [div_pow,Real.sq_sqrt (by norm_num)]
    ring
  have pos := target.property.1
  unfold nonpos signAt eval
  split
  · rename_i h
    rw [decide_eq_true_eq,← Rat.cast_nonpos (K := ℝ),← Rat.cast_le (K := ℝ)]
    push_cast
    have hb := mul_nonneg (Rat.cast_nonneg (K := ℝ) |>.mpr h) pos.le
    constructor
    · rintro ⟨l,r⟩
      nlinarith
    · intro e
      constructor <;> nlinarith
  · rename_i h
    rw [decide_eq_true_eq,← Rat.cast_nonpos (K := ℝ),← Rat.cast_le (K := ℝ)]
    push_cast
    have hb := mul_neg_of_neg_of_pos ((Rat.cast_lt_zero (K := ℝ)).mpr (not_le.mp h)) pos
    constructor
    · rintro (l|r) <;> nlinarith
    · intro e
      by_cases a : (p.1:ℝ) ≤ 0
      · exact .inl a
      · right; nlinarith

theorem predict_ok (a b c : Term I) (ok : Permitted a b c) :
    predict a b c = true ↔ (world target).answers a b c := by
  rw [Laws.answers,weak_ok ((permitted_iff ..).mp ok) (coeff_ok a) (coeff_ok b) (coeff_ok c)]
  simp only [predict,Bool.or_eq_true,Bool.and_eq_true,nonpos_iff,weak]

/-- A single permissible comparison contradicts the rational prediction.
Only the first weak direction is needed, since the reverse is also legal. -/
def disagrees (r : Answers I) :=
  ∃ a b c : Term I, Legal a ∧ Legal b ∧ Legal c ∧ Permitted a b c ∧
    ¬(predict a b c = true ↔ r a b c)

def discrepancy (s : World) := disagrees s.answers

theorem meaning (s : World) : discrepancy s ↔ s ≠ world target := by
  constructor
  · rintro ⟨a,b,c,_,_,_,h,k⟩ rfl
    exact k (predict_ok a b c h)
  intro h
  by_contra no
  apply h
  have eq {p x y : W I} (ok : Ask p x y) : s.r p x y = (world target).r p x y := by
    obtain ⟨a,ha,rfl⟩ := (valid_iff_legal _).mp ok.subject
    obtain ⟨b,hb,rfl⟩ := (valid_iff_legal _).mp ok.first
    obtain ⟨c,hc,rfl⟩ := (valid_iff_legal _).mp ok.second
    have g := (permitted_iff ..).mpr ok
    have e := not_not.mp (fun n => no ⟨a,b,c,ha,hb,hc,g,n⟩)
    exact propext (e.symm.trans (predict_ok a b c g))
  exact Completions.separate (fun q => Prod.ext (eq q.ok) (eq q.ok.rev))


/-- Approach from below without changing any prescribed finite record
in the limit. The parameter belongs exclusively to the proof. -/
def nearby (n : ℕ) : Parameter :=
  ⟨target.val*(FirstSuccess.param n).val, by
    have h := (FirstSuccess.param n).property
    exact ⟨mul_pos target.property.1 h.1,
      (mul_lt_of_lt_one_right target.property.1 h.2).trans target.property.2⟩⟩

theorem keep_sign (p : Form) :
    ∀ᶠ n in atTop, signAt (nearby n).val p ↔ signAt target.val p := by
  have converge : Tendsto (fun n => (nearby n).val) atTop (𝓝 target.val) := by
    simpa only [nearby,mul_one] using (tendsto_const_nhds (x := target.val)).mul tends
  have t : Tendsto (fun n => eval p (nearby n).val) atTop (𝓝 (eval p target.val)) :=
    tendsto_const_nhds.add (tendsto_const_nhds.mul converge)
  rcases lt_trichotomy (eval p target.val) 0 with h|h|h
  · filter_upwards [t.eventually_lt_const h] with n e
    exact iff_of_true e.le h.le
  · have z : (p.2:ℝ) = 0 := by
      by_contra ne
      apply irr (-p.1/p.2)
      push_cast
      rw [eq_div_iff ne]
      unfold eval at h
      linarith
    filter_upwards with n
    simp [signAt,eval,z]
  · filter_upwards [t.eventually_const_lt h] with n e
    exact iff_of_false (not_le.mpr e) (not_le.mpr h)

theorem keep (q : Q) :
    ∀ᶠ n in atTop, answer (world (nearby n)) q = answer (world target) q := by
  obtain ⟨p,hp⟩ := LineTests.encode q.ok.subject
  obtain ⟨x,hx⟩ := LineTests.encode q.ok.first
  obtain ⟨y,hy⟩ := LineTests.encode q.ok.second
  rw [answers hp hx hy target]
  exact eventually_answer (f := nearby) keep_sign hp hx hy

theorem keep_all (qs : List Q) :
    ∀ᶠ n in atTop, Agree answer qs (world target) (world (nearby n)) := by
  induction qs with
  | nil => exact Eventually.of_forall (by simp [Agree])
  | cons q qs ih =>
    filter_upwards [keep q,ih] with n h g
    intro v m
    rcases List.mem_cons.mp m with rfl|k
    · exact h.symm
    · exact g v k

theorem finite_rule :
    Observable answer discrepancy ∧ (∀ s, refute answer (refute answer discrepancy) s) ∧
    (∃ s, ¬discrepancy s ∧ ¬refute answer discrepancy s) := by
  have obs : Observable answer discrepancy := by
    simp_rw [show discrepancy = (fun s => s ≠ world target) from
      funext (fun s => propext (meaning s))]
    exact Completions.different_open _
  have d : ∀ s, refute answer (refute answer discrepancy) s := by
    apply (dense _ _).mpr
    intro s qs
    by_cases ne : s = world target
    · subst s
      obtain ⟨n,ok⟩ := (keep_all qs).exists
      refine ⟨_,ok,(meaning _).mpr ?_⟩
      intro e
      have lt : (nearby n).val < target.val :=
        mul_lt_of_lt_one_right target.property.1 (FirstSuccess.param n).property.2
      exact lt.ne (congrArg Subtype.val (different e))
    exact ⟨s,fun _ _ => rfl,(meaning s).mpr ne⟩
  exact ⟨obs,d,world target,fun h => (meaning _).mp h rfl,fun r => (here (d (world target))) r⟩

end
end ReasonProblem.FiniteRule
