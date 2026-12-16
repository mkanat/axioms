import Knowing.Scores

/-! # One more level of pairing permits alternating circuit value

The supplied completion is independent of the gate values. A second simultaneous
completion makes *every* false wire strictly negative, even at the last level.
-/

noncomputable section
namespace Knowing.MonotoneValue
open ReasonSpace ReasonSpace.Paper
open scoped Classical

inductive Op (V : Type) where
  | const (b : Bool)
  | both (a b : V)
  | either (a b : V)

variable {V : Type}

def prior (d : V → ℕ) (k : ℕ) : Op V → Prop
  | .both a b | .either a b => d a < k ∧ d b < k
  | _ => True

def eval (f : V → Prop) : Op V → Prop
  | .const b => b = true
  | .both a b => f a ∧ f b
  | .either a b => f a ∨ f b

structure Network (V : Type) where
  op : V → Op V
  level : V → ℕ
  size : ℕ
  bound : ∀ i, level i < size
  before : ∀ i, prior level (level i) (op i)

abbrev Names (V : Type) := V ⊕ V
abbrev Test (V : Type) := Bool → Term (Names V) → Prop

def wire (i : V) : Term (Names V) := .point (.inl i)
def aux (i : V) : Term (Names V) := .point (.inr i)

def print (r : Test V) (i : V) : Op V → Prop
  | .const b => b = true → r true (wire i)
  | .either a b => r true (.joint (wire i) (aux i)) ∧
      r false (.joint (wire a) (aux i)) ∧ r false (.joint (wire b) (aux i))
  | .both a b => r true (.joint (wire i) (aux i)) ∧
      r false (.joint (.joint (wire a) (wire b)) (aux i))

variable (P : Network V)

def record (r : Test V) := ∀ i, print r i (P.op i)

def test (x : Names V → ℝ) : Test V := fun b u => Scores.sign b (Scores.value x u)

theorem sound {x : Names V → ℝ} (h : record P (test x)) {f : V → Prop}
    (ok : ∀ j, f j → eval f (P.op j)) : ∀ i, f i → 0 < x (.inl i) := by
  intro i
  induction i using WellFounded.induction (measure P.level).wf with
  | h i ih =>
    intro t
    have e := ok i t
    have step := h i
    have d := P.before i
    cases eq : P.op i with
    | const b =>
      simp only [eq,eval,print] at e step
      exact step e
    | both a b =>
      simp only [eq,prior,eval] at e d
      simp [eq,print,test,wire,aux,Scores.sign,Scores.value] at step
      linarith [ih a d.1 e.1,ih b d.2 e.2]
    | either a b =>
      simp only [eq,prior,eval] at e d
      simp [eq,print,test,wire,aux,Scores.sign,Scores.value] at step
      rcases e with ha | hb
      · linarith [ih a d.1 ha]
      · linarith [ih b d.2 hb]

def deduction (i : V) := ((P.size:ℝ)+1) * 4^(P.size-P.level i)
def base (i : V) := 2*(P.level i:ℝ)+2
def score (f : V → Prop) (i : V) := base P i - if f i then 0 else deduction P i
def solution (f : V → Prop) : Names V → ℝ := Sum.elim (score P f) (fun i => 1 - score P f i)

theorem large (i : V) : base P i < deduction P i := by
  have lt := P.bound i
  have le : (P.level i:ℝ) + 1 ≤ P.size := by exact_mod_cast lt
  have pow : (4:ℝ) ≤ 4^(P.size-P.level i) := by
    simpa using pow_le_pow_right₀ (by norm_num : (1:ℝ) ≤ 4)
      (show 1 ≤ P.size-P.level i by omega)
  unfold base deduction
  linarith [mul_le_mul_of_nonneg_left pow (by positivity : (0:ℝ) ≤ P.size + 1)]

theorem shrink {i j : V} (h : P.level i < P.level j) :
    4*deduction P j ≤ deduction P i := by
  have lt := P.bound j
  unfold deduction
  rw [mul_left_comm,← pow_succ']
  exact mul_le_mul_of_nonneg_left (pow_le_pow_right₀ (by norm_num) (by omega)) (by positivity)

theorem achieve {f : V → Prop} (closed : ∀ j, eval f (P.op j) → f j) :
    record P (test (solution P f)) := by
  intro i
  have pos : 0 < deduction P i := by unfold deduction; positivity
  have lower (j : V) (lt : P.level j < P.level i) : base P j + 2 ≤ base P i := by
    have le : (P.level j:ℝ)+1 ≤ P.level i := by exact_mod_cast lt
    unfold base
    linarith
  have d := P.before i
  have t := closed i
  cases eq : P.op i with
  | const b =>
    intro h
    have y := t (by simpa [eq,eval] using h)
    simp [test,wire,Scores.sign,Scores.value,solution,score,y,base]
    positivity
  | both a b | either a b =>
    simp only [eq,eval,prior] at d t
    have ha := lower a d.1
    have hb := lower b d.2
    have sa := shrink P d.1
    have sb := shrink P d.2
    simp [print,test,wire,aux,Scores.sign,Scores.value,solution,score]
    by_cases ea : f a <;> by_cases eb : f b <;> by_cases ei : f i <;>
      simp [ea,eb,ei] at t ⊢
    all_goals repeat' apply And.intro
    all_goals linarith

/-- These scores are 2i + 2 and -2i - 1. They only use wire numbers. -/
theorem supplied :
    record P (test (Sum.elim (base P) (fun i => 1 - base P i))) := by
  have h : score P (fun _ => True) = base P := by funext i; simp [score]
  simpa [solution,h] using achieve P (f:=fun _ => True) (fun _ _ => trivial)

theorem forced [Fintype V] {f : V → Prop} (ok : ∀ j, f j ↔ eval f (P.op j)) (i : V) :
    (∀ s : Laws (Label (Names V)), record P (Scores.satisfies s) →
      Scores.satisfies s true (wire i)) ↔ f i := by
  let T := fun r : Test V => record P r ∧ ¬r true (wire i)
  have spec := Scores.profiles T
  constructor
  · intro all
    by_contra no
    have h := achieve P (fun j => (ok j).mpr)
    have neg : solution P f (.inl i) < 0 := by
      simp [solution,score,no,large P i]
    obtain ⟨s,hs,bad⟩ := spec.mpr ⟨_,h,not_lt.mpr neg.le⟩
    exact bad (all s hs)
  intro hi s hs
  by_contra bad
  obtain ⟨x,h,n⟩ := spec.mp ⟨s,hs,bad⟩
  exact n (sound P (x:=x) h (fun j => (ok j).mp) i hi)

end Knowing.MonotoneValue
