import ReasonSpace.Independence.Three

/-! Two ordinary rankings by cost. Taxicab distance loses Agreement.
Unequal rates in the two directions of a line lose the midpoint tie. -/
noncomputable section
namespace ReasonSpace.Paper.Independence
open Rule

def prefer (c : Point → Point → ℝ) := restrictToQuestions fun p x y => c p x ≤ c p y

private theorem continuous_cost (c : Point → Point → ℝ) (hc : ∀ p, Continuous (c p)) :
    Holds (prefer c) stable := by
  apply closed_stable
  exact fun p _ => isClosed_le (hc p) continuous_const

def taxi (p x : Point) := |x 0 - p 0| + |x 1 - p 1|

private theorem half_taxi (x y : Point) : taxi x (pair x y) = taxi x y / 2 := by
  simp only [taxi,pair_apply,show ∀ a b : ℝ, (a+b)/2-a = (b-a)/2 by intros; ring,
    abs_div,abs_of_pos (by norm_num : (0:ℝ) < 2)]
  ring

theorem agreement_independent : OmitsOnly (prefer taxi) agreement := by
  intro j
  cases j <;> simp only [ne_eq,reduceCtorEq,not_false_eq_true,iff_true,not_true_eq_false,iff_false]
  · exact restricted_domain _
  · exact (byCost taxi).1
  · exact (byCost taxi).2
  · intro h
    have u : Ask A O (pair A B) := by legal3 0 2 1
    have v : Ask (pair B O) O (pair A B) := by legal3 1 2 0
    have w : Ask (pair A (pair B O)) O (pair A B) := by legal3 0 2 1
    have e : A ≠ pair B O := by intro e; have := congrFun e 0; norm_num [A,B,O] at this
    have k := (h e ⟨u,by norm_num [taxi,A,B,O]⟩ ⟨v,by norm_num [taxi,A,B,O]⟩ w).1.2
    norm_num [taxi,A,B,O] at k
  · apply separates
    all_goals norm_num [Different,near,mix,share,taxi]
  · intro x y h
    have sym (p q : Point) : taxi p q = taxi q p := by simp [taxi,abs_sub_comm]
    refine ⟨h,le_of_eq ?_⟩
    rw [sym,half_taxi,sym (pair x y),pair_comm,half_taxi,sym x y]
  · intro x y h _ k
    have g : 0 < taxi x y := by
      unfold taxi
      rcases coords_ne h.subject h.second h.py with a|a
      · exact add_pos_of_pos_of_nonneg (abs_pos.mpr (sub_ne_zero.mpr a.symm)) (abs_nonneg _)
      exact add_pos_of_nonneg_of_pos (abs_nonneg _) (abs_pos.mpr (sub_ne_zero.mpr a.symm))
    exact (half_lt_self g).not_ge (k.2.trans_eq (half_taxi x y))
  · exact continuous_cost taxi (by intro p; unfold taxi; fun_prop)

def loc (p : Point) := 2 * p 0 + p 1
def rate (p x : ℝ) := 3 * |x-p| + (x-p)
def directed (p x : Point) := rate (loc p) (loc x)

private theorem loc_pair (p q : Point) : loc (pair p q) = (loc p + loc q)/2 := by
  simp only [loc,pair_apply]
  ring

private theorem cut_at (p : ℝ) {x y : ℝ} (h : x < y) :
    (rate p x ≤ rate p y ↔ 3*p ≤ x+2*y) ∧ (rate p y ≤ rate p x ↔ x+2*y ≤ 3*p) := by
  unfold rate
  rcases le_total p x with a|a
  · rw [abs_of_nonneg (sub_nonneg.mpr a),abs_of_nonneg (sub_nonneg.mpr (a.trans h.le))]
    constructor <;> constructor <;> intro <;> linarith
  rw [abs_of_nonpos (sub_nonpos.mpr a)]
  rcases le_total p y with b|b
  · rw [abs_of_nonneg (sub_nonneg.mpr b)]
    constructor <;> constructor <;> intro <;> linarith
  rw [abs_of_nonpos (sub_nonpos.mpr b)]
  constructor <;> constructor <;> intro <;> linarith

private theorem rate_agree (p q x y : ℝ) (u : rate p x ≤ rate p y) (v : rate q x ≤ rate q y) :
    rate ((p+q)/2) x ≤ rate ((p+q)/2) y ∧
    (rate ((p+q)/2) y ≤ rate ((p+q)/2) x → rate p y ≤ rate p x) := by
  rcases lt_trichotomy x y with e|e|e
  · rw [(cut_at _ e).1] at u v
    rw [(cut_at _ e).1,(cut_at _ e).2,(cut_at _ e).2]
    constructor <;> intros <;> linarith
  · simp [e]
  rw [(cut_at _ e).2] at u v
  rw [(cut_at _ e).2,(cut_at _ e).1,(cut_at _ e).1]
  constructor <;> intros <;> linarith

theorem midpoint_balance_independent : OmitsOnly (prefer directed) balance := by
  intro j
  cases j <;> simp only [ne_eq,reduceCtorEq,not_false_eq_true,iff_true,not_true_eq_false,iff_false]
  · exact restricted_domain _
  · exact (byCost directed).1
  · exact (byCost directed).2
  · intro p q x y _ a b k
    have g := rate_agree _ _ _ _ a.2 b.2
    rw [← loc_pair] at g
    exact ⟨⟨k,g.1⟩,fun h t => h ⟨a.1.rev,g.2 t.2⟩⟩
  · apply separates
    all_goals norm_num [Different,near,mix,share,directed,rate,loc]
  · intro h
    have t := (h midAsk).2
    norm_num [directed,rate,loc,A,B,O] at t
  · intro x y h d k
    have ne : loc y ≠ loc x := by
      intro e
      apply d
      refine ⟨?_,?_,?_⟩ <;> intro a b l r <;>
        simp only [prefer,restrictToQuestions,l,r,directed,e]
    have t := k.2
    simp only [directed,loc_pair,rate,show ∀ a b : ℝ, (a+b)/2-a = (b-a)/2 by intros; ring,
      abs_div,abs_of_pos (by norm_num : (0:ℝ) < 2)] at t
    linarith [abs_pos.mpr (sub_ne_zero.mpr ne),neg_le_abs (loc y - loc x)]
  · exact continuous_cost directed (by intro p; unfold directed rate loc; fun_prop)

end ReasonSpace.Paper.Independence
