import ReasonProblem.Possibility.Intervals
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

/-! The choice of a rational test in each round gives an explicit
finite bound for settling either sign, including the identically zero case.
A strict comparison also retains a positive margin on the entire band. -/
namespace ReasonProblem.Possibility

abbrev Linear := ℚ × ℚ
def value (f : Linear) (r : ℚ) := f.1 + f.2*r

def stop (f : Linear) := Encodable.encode (-f.1 / f.2) + 1

/-- The bound is independent of the requested replies. -/
def Fixed (u : Band) (f : Linear) :=
  (∀ r, has u r → value f r = 0) ∨
    (∃ d : ℚ, 0 < d ∧ ∀ r, has u r → d ≤ value f r) ∨
    (∃ d : ℚ, 0 < d ∧ ∀ r, has u r → value f r ≤ -d)

variable {f g : Linear} {p q : Replies} {u : Band} {i : ℕ} {r s : ℚ}

theorem fixed (p : Replies) (h : stop f ≤ i) : Fixed (band p i) f := by
  let t := band p i
  by_cases m : f.2 = 0
  · rcases lt_trichotomy f.1 0 with l|l|l
    · exact .inr (.inr ⟨-f.1,by linarith,by simp [value,m]⟩)
    · exact .inl (by simp [value,m,l])
    exact .inr (.inl ⟨f.1,l,by simp [value,m]⟩)
  let x := -f.1 / f.2
  have e (z : ℚ) : value f z = f.2 * (z-x) := by
    unfold value x
    field_simp
    ring
  rcases excluded p x h with l|l
  · have a : 0 < t.left - x := sub_pos.mpr l
    rcases lt_or_gt_of_ne m with b|b
    · refine .inr (.inr ⟨-(f.2*(t.left-x)),neg_pos.mpr (mul_neg_of_neg_of_pos b a),?_⟩)
      intro z ok
      rw [neg_neg,e]
      exact mul_le_mul_of_nonpos_left (sub_le_sub ok.1 le_rfl) b.le
    refine .inr (.inl ⟨_,mul_pos b a,?_⟩)
    intro z ok
    rw [e]
    exact mul_le_mul_of_nonneg_left (sub_le_sub ok.1 le_rfl) b.le
  have a : t.right - x < 0 := sub_neg.mpr l
  rcases lt_or_gt_of_ne m with b|b
  · refine .inr (.inl ⟨_,mul_pos_of_neg_of_neg b a,?_⟩)
    intro z ok
    rw [e]
    exact mul_le_mul_of_nonpos_left (sub_le_sub ok.2 le_rfl) b.le
  refine .inr (.inr ⟨-(f.2*(t.right-x)),neg_pos.mpr (mul_neg_of_pos_of_neg b a),?_⟩)
  intro z ok
  rw [e,neg_neg]
  exact mul_le_mul_of_nonneg_left (sub_le_sub ok.2 le_rfl) b.le

theorem Fixed.weak (h : Fixed u f) (a : has u r) (b : has u s) :
    value f r ≤ 0 ↔ value f s ≤ 0 := by
  rcases h with h|⟨d,pos,h⟩|⟨d,pos,h⟩
  · simp [h r a,h s b]
  · exact iff_of_false (not_le.mpr (pos.trans_le (h r a))) (not_le.mpr (pos.trans_le (h s b)))
  exact iff_of_true ((h r a).trans (neg_nonpos.mpr pos.le)) ((h s b).trans (neg_nonpos.mpr pos.le))

theorem Fixed.pos (h : Fixed u f) (a : has u r) (e : 0 < value f r) :
    ∃ d : ℚ, 0 < d ∧ ∀ z, has u z → d ≤ value f z := by
  rcases h with h|h|⟨d,pos,h⟩
  · exact False.elim (e.ne' (h _ a))
  · exact h
  linarith [h _ a]

theorem Fixed.neg (h : Fixed u f) (a : has u r) (e : value f r < 0) :
    ∃ d : ℚ, 0 < d ∧ ∀ z, has u z → value f z ≤ -d := by
  rcases h with h|⟨d,pos,h⟩|h
  · exact False.elim (e.ne (h _ a))
  · linarith [h _ a]
  exact h

def diff (f g : Linear) : Linear := (f.1-g.1,f.2-g.2)
def sum (f g : Linear) : Linear := (f.1+g.1,f.2+g.2)

@[simp] theorem diff_at (f g : Linear) (r : ℚ) :
    value (diff f g) r = value f r - value g r := by simp [diff,value]; ring
@[simp] theorem sum_at (f g : Linear) (r : ℚ) :
    value (sum f g) r = value f r + value g r := by simp [sum,value]; ring

def depth (f g : Linear) := max (stop (diff g f)) (stop (sum g f))

theorem margin (p : Replies) (h : depth f g ≤ i) (a : has (band p i) r)
    (e : |value f r| < |value g r|) :
    ∃ d : ℚ, 0 < d ∧ ∀ z, has (band p i) z → |value f z| + d ≤ |value g z| := by
  obtain ⟨l,m⟩ := max_le_iff.mp h
  have x := fixed p (f := diff g f) l
  have y := fixed p (f := sum g f) m
  rcases le_total 0 (value g r) with k|k
  · rw [abs_of_nonneg k] at e
    obtain ⟨al,ar⟩ := abs_lt.mp e
    obtain ⟨b,v,w⟩ := x.pos a (by rw [diff_at]; linarith)
    obtain ⟨c,t,u⟩ := y.pos a (by rw [sum_at]; linarith)
    refine ⟨_,lt_min v t,fun z ok => ?_⟩
    have p₁ := (min_le_left b c).trans (w _ ok)
    have p₂ := (min_le_right b c).trans (u _ ok)
    rw [diff_at] at p₁
    rw [sum_at] at p₂
    rw [← le_sub_iff_add_le,abs_le]
    constructor <;> linarith [le_abs_self (value g z)]
  rw [abs_of_nonpos k] at e
  obtain ⟨al,ar⟩ := abs_lt.mp e
  obtain ⟨b,v,w⟩ := x.neg a (by rw [diff_at]; linarith)
  obtain ⟨c,t,u⟩ := y.neg a (by rw [sum_at]; linarith)
  refine ⟨_,lt_min v t,fun z ok => ?_⟩
  have p₁ := (w _ ok).trans (neg_le_neg (min_le_left b c))
  have p₂ := (u _ ok).trans (neg_le_neg (min_le_right b c))
  rw [diff_at] at p₁
  rw [sum_at] at p₂
  rw [← le_sub_iff_add_le,abs_le]
  constructor <;> linarith [neg_le_abs (value g z)]

theorem settles (p : Replies) (h : depth f g ≤ i) (a : has (band p i) r)
    (b : has (band p i) s) : |value g r| ≤ |value f r| ↔ |value g s| ≤ |value f s| := by
  rw [← not_lt,← not_lt]
  apply not_congr
  constructor
  · intro k
    obtain ⟨d,t,gap⟩ := margin p h a k
    exact lt_of_lt_of_le (lt_add_of_pos_right _ t) (gap _ b)
  intro k
  obtain ⟨d,t,gap⟩ := margin p h b k
  exact lt_of_lt_of_le (lt_add_of_pos_right _ t) (gap _ a)

end ReasonProblem.Possibility
