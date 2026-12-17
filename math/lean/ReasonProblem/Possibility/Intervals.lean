import ReasonProblem.Possibility.Reader
import Mathlib.Data.Rat.Encodable
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Tactic.Linarith

/-! A finite prescription of replies, with one unused choice per reply.
The extra choice keeps the next interval clear of one more rational.
All endpoints and all comparisons in this file are rational. -/
namespace ReasonProblem.Possibility

abbrev Band := Window ℚ
def half (a b : ℚ) := (a+b)/2
def good (u : Band) := u.left < u.right
def incl (u v : Band) := v.left ≤ u.left ∧ u.right ≤ v.right
def inside (u v : Band) := v.left < u.left ∧ u.right < v.right
def has (u : Band) (r : ℚ) := u.left ≤ r ∧ r ≤ u.right

variable {u v w : Band} {r : ℚ}

theorem incl.trans (p : incl u v) (q : incl v w) : incl u w :=
  ⟨q.1.trans p.1,p.2.trans q.2⟩

theorem incl.contains (h : incl u v) (p : has u r) : has v r :=
  ⟨h.1.trans p.1,p.2.trans h.2⟩

theorem inside.sub (h : inside u v) : incl u v := ⟨h.1.le,h.2.le⟩
theorem inside.strict (h : inside u v) (p : has u r) : v.left < r ∧ r < v.right :=
  ⟨h.1.trans_le p.1,p.2.trans_lt h.2⟩

theorem center (h : good u) : has u (u.middle half) := by
  unfold good at h
  unfold has Window.middle half
  constructor <;> linarith

theorem bisect (h : good u) (b : Bool) :
    good (u.side half b) ∧ incl (u.side half b) u := by
  unfold good at h
  cases b <;> simp only [good,Window.side,Window.middle,half,incl,Bool.false_eq_true,
    ite_false,ite_true] <;> constructor <;> first | linarith | constructor <;> linarith

theorem narrow (h : good u) : good (u.inner half) ∧ inside (u.inner half) u := by
  unfold good at h
  simp only [good,Window.inner,Window.middle,half,inside]
  exact ⟨by linarith,by linarith,by linarith⟩

theorem step_ok (h : good u) (b c : Bool) : good (u.step half b c) ∧
    inside (u.step half b c) ((u.side half b).side half c) ∧
    inside (u.step half b c) (u.side half b) ∧ incl (u.step half b c) u := by
  obtain ⟨p,g⟩ := bisect h b
  obtain ⟨q,k⟩ := bisect p c
  obtain ⟨e,t⟩ := narrow q
  exact ⟨e,t,⟨k.1.trans_lt t.1,t.2.trans_le k.2⟩,t.sub.trans (k.trans g)⟩

def guardBit (u : Band) (b : Bool) (q : ℚ) :=
  decide (q ≤ (u.side half b).middle half)

theorem avoid (h : good u) (b : Bool) (q : ℚ) :
    let t := u.step half b (guardBit u b q)
    q < t.left ∨ t.right < q := by
  have k := (step_ok h b (guardBit u b q)).2.1
  by_cases e : q ≤ (u.side half b).middle half
  · simp only [guardBit,e,decide_true] at k ⊢
    exact Or.inl (e.trans_lt k.1)
  simp only [guardBit,e,decide_false] at k ⊢
  exact Or.inr (k.2.trans (lt_of_not_ge e))

def test (i : ℕ) : ℚ := (Encodable.decode i).getD 0

@[simp] theorem tested (q : ℚ) : test (Encodable.encode q) = q := by
  simp [test,Encodable.encodek]

abbrev Replies := ℕ → Bool

def band (p : Replies) : ℕ → Band
  | 0 => Window.start half 0 1
  | n+1 => let u := band p n
           u.step half (p n) (guardBit u (p n) (test n))

variable (p : Replies)

theorem ordered (i : ℕ) : good (band p i) := by
  induction i with
  | zero => norm_num [good,band,Window.start,Window.inner,Window.middle,half]
  | succ i ih => exact (step_ok ih _ _).1

theorem nested {i j : ℕ} (le : i ≤ j) : incl (band p j) (band p i) := by
  induction j, le using Nat.le_induction with
  | base => exact ⟨le_rfl,le_rfl⟩
  | succ j _ ih => exact (step_ok (ordered p j) _ _).2.2.2.trans ih

theorem bounds {i : ℕ} (h : has (band p i) r) : 1/4 ≤ r ∧ r ≤ 3/4 := by
  have e := (nested p (Nat.zero_le i)).contains h
  norm_num [has,band,Window.start,Window.inner,Window.middle,half] at e
  exact e

def trial (p : Replies) (i : ℕ) := (band p i).middle half

theorem within {i j : ℕ} (le : i ≤ j) : has (band p i) (trial p j) :=
  (nested p le).contains (center (ordered p j))

def Prefix (p q : Replies) (n : ℕ) := ∀ i < n, p i = q i

theorem same_band {p q : Replies} {n : ℕ} (e : Prefix p q n) : band p n = band q n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [band,band,ih (fun i h => e i (by omega)),e n (by omega)]

theorem excluded (r : ℚ) {i : ℕ} (le : Encodable.encode r < i) :
    r < (band p i).left ∨ (band p i).right < r := by
  let j := Encodable.encode r
  have h : r < (band p (j+1)).left ∨ (band p (j+1)).right < r := by
    rw [band,show test j = r from tested r]
    exact avoid (ordered p j) (p j) r
  have f := nested p (show j+1 ≤ i from le)
  exact h.imp (·.trans_le f.1) (f.2.trans_lt ·)

end ReasonProblem.Possibility
