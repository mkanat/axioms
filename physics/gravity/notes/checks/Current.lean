import Mathlib.Analysis.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.LinearCombination

/-! Arithmetic check for reading an old choice from a present relationship.
The list puts the most recent choice first. Its length in the construction
can be bounded by counting the marks that exist. -/
set_option autoImplicit false
namespace Current
open List

def loc : List Bool → ℚ
  | [] => 1/2
  | false :: xs => loc xs/2
  | true :: xs => (1+loc xs)/2

lemma inside (xs : List Bool) : 0 < loc xs ∧ loc xs < 1 := by
  induction xs with
  | nil => norm_num [loc]
  | cons b xs ih =>
    cases b <;> simp only [loc] <;> constructor <;> linarith [ih.1,ih.2]

def readHand : ℕ → ℚ → List Bool
  | 0, _ => []
  | m+1,x =>
    if 2*x=1 then []
    else if 2*x<1 then false :: readHand m (2*x)
    else true :: readHand m (2*x-1)

theorem works (xs : List Bool) (m : ℕ) (h : xs.length ≤ m) :
    readHand m (loc xs)=xs := by
  induction xs generalizing m with
  | nil =>
    cases m <;> norm_num [loc,readHand]
  | cons b xs ih =>
    cases m with
    | zero => simp at h
    | succ m =>
      have ht : xs.length ≤ m := by simpa using h
      obtain ⟨lo,hi⟩ := inside xs
      cases b with
      | false =>
        rw [loc,readHand,ite_eq_right (by linarith),ite_eq_left (by linarith),
          show 2*(loc xs/2)=loc xs by ring,ih m ht]
      | true =>
        rw [loc,readHand,ite_eq_right (by linarith),ite_eq_right (by linarith),
          show 2*((1+loc xs)/2)-1=loc xs by ring,ih m ht]

theorem unique : Function.Injective loc := by
  intro xs ys h
  have p := works xs (xs.length+ys.length) (by omega)
  have q := works ys (xs.length+ys.length) (by omega)
  rwa [h,q,eq_comm] at p

/-- Every question can use its original ruler. No old hand position
is required. Here x is the hand and l,h are the endpoints in use. -/
lemma choose (x l h : ℚ) (hx : l < x) (hy : x < h) :
    ((x-l)^2 < (x-h)^2 ↔ 2*((x-l)/(h-l))<1) ∧
    ((x-l)^2 = (x-h)^2 ↔ 2*((x-l)/(h-l))=1) := by
  have p : 0 < h-l := by linarith
  have s : (x-h)^2-(x-l)^2=(h-l)*(h-l-2*(x-l)) := by ring
  rw [← mul_div_assoc,div_lt_iff₀ p,div_eq_iff p.ne',one_mul]
  constructor
  · rw [← sub_pos, s]
    rw [mul_pos_iff_of_pos_left p,sub_pos]
  · constructor
    · intro he
      rw [he,sub_self,eq_comm] at s
      linarith [(mul_eq_zero.mp s).resolve_left p.ne']
    · intro he
      rw [he,sub_self,mul_zero] at s
      linarith

noncomputable def slot (i : ℕ) : ℝ := (1/2)^i.succ

lemma slotRange (i : ℕ) : 0 < slot i ∧ slot i < 1 := by
  unfold slot
  exact ⟨pow_pos (by norm_num) _, pow_lt_one₀ (by norm_num) (by norm_num) (by omega)⟩

noncomputable def refHeight (t i : ℕ) : ℝ := ((t:ℝ)+2+slot i)/2

lemma slotInj : Function.Injective slot := by
  intro i j equal
  have m := pow_right_strictAnti₀ (show (0:ℝ) < 1/2 by norm_num)
    (show (1:ℝ)/2 < 1 by norm_num)
  exact Nat.succ.inj (m.injective equal)

/-- Distinct dates and body numbers cannot use the same level. -/
theorem separate (t u i j : ℕ) (h : refHeight t i=refHeight u j) :
    t=u ∧ i=j := by
  obtain ⟨lo,hi⟩ := slotRange i
  obtain ⟨lo',hi'⟩ := slotRange j
  unfold refHeight at h
  have e : t=u := by
    rcases lt_trichotomy t u with ht|he|hu
    · have p : (t:ℝ)+1 ≤ u := by exact_mod_cast (show t+1 ≤ u by omega)
      linarith
    · exact he
    · have p : (u:ℝ)+1 ≤ t := by exact_mod_cast (show u+1 ≤ t by omega)
      linarith
  exact ⟨e,slotInj (by rw [e] at h; linarith)⟩

/-- A point tied to D and E in the drawing has zero height. Any
horizontal squared distance from the axis cancels. -/
theorem level (r h : ℝ) :
    r+(h+1)^2 = r+(h-1)^2 ↔ h=0 := by
  constructor
  · intro p
    linear_combination p/4
  · intro p
    rw [p]
    ring

theorem identify (t i u j : ℕ) (r : ℝ) :
    let h := (refHeight u j - refHeight t i)/2
    r+(h+1)^2 = r+(h-1)^2 ↔ u=t ∧ j=i := by
  dsimp
  rw [level]
  constructor
  · intro hz
    exact separate u t j i (by linarith)
  · rintro ⟨rfl,rfl⟩
    ring

/-- X and R are a body and its reflection. S can still be read later. -/
lemma recover (x u r : ℝ) (h : (u+r)/2=x) :
    r=2*x-u ∧ (r+u)/2=x := by constructor <;> linarith

/-- A source switch j has arrived if it passes the test from the
current date. The latest switch satisfying the test is n-d. -/
theorem latest (n d : ℕ) (hd : d ≤ n) (hd' : 0 < d)
    (r : ℝ) (hlo : (d:ℝ)-1 < r) (hhi : r ≤ d) (j : ℕ) :
    r/2 ≤ ((n:ℝ)-j)/2 ↔ j ≤ n-d := by
  have hdq : (0:ℝ) < d := by exact_mod_cast hd'
  constructor
  · intro h
    by_contra hh
    have he : (n:ℝ)+1 ≤ (j:ℝ)+d := by exact_mod_cast (show n+1≤j+d by omega)
    linarith
  · intro h
    have he : (j:ℝ)+d ≤ (n:ℝ) := by exact_mod_cast (show j+d≤n by omega)
    linarith


/-- Each component of the kick can depend on all current components. -/
def step {α : Type} (f : (α → ℝ) → α → ℝ)
    (y x : α → ℝ) : α → ℝ := fun i => 2*x i-y i+f x i

lemma undo {α : Type} (f : (α → ℝ) → α → ℝ)
    (y x : α → ℝ) : step f (step f y x) x=y := by
  funext i
  simp only [step]
  ring

def run {α : Type} (f : (α → ℝ) → α → ℝ)
    (s : (α → ℝ) × (α → ℝ)) : (α → ℝ) × (α → ℝ) :=
  (s.2,step f s.1 s.2)

def back {α : Type} (f : (α → ℝ) → α → ℝ)
    (s : (α → ℝ) × (α → ℝ)) : (α → ℝ) × (α → ℝ) :=
  (step f s.2 s.1,s.1)

lemma backwards {α : Type} (f : (α → ℝ) → α → ℝ) (n : ℕ)
    (s : (α → ℝ) × (α → ℝ)) :
    (back f)^[n] ((run f)^[n] s)=s := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [Function.iterate_succ_apply,Function.iterate_succ_apply']
    simp only [back,run,undo,Prod.mk.eta] at *
    exact ih

theorem threeSlots (n : ℕ) :
    n%3 ≠ (n+1)%3 ∧ n%3 ≠ (n+2)%3 ∧ (n+1)%3 ≠ (n+2)%3 := by omega

/-- Comparison at a common mean after padding and clearing denominators. -/
lemma common (k u v m : ℝ) (hm : 0 < m) :
    (k/m-(k+u)/m)^2 ≤ (k/m-(k+v)/m)^2 ↔ u^2 ≤ v^2 := by
  rw [← sub_div,← sub_div,sub_add_cancel_left,sub_add_cancel_left,
    div_pow,div_pow,neg_sq,neg_sq,div_le_div_iff_of_pos_right (by positivity)]

end Current
