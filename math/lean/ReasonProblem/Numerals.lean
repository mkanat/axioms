import ReasonSpace.Foundations.Shares

/-! Arithmetic on the current participants of the space paper.
Neither a creation record nor a set code is an input. The grammar is a
predicate on the space paper's existing finite expressions. -/
namespace ReasonProblem.Numerals
open ReasonSpace ReasonSpace.Paper
variable {I : Type} {a b : I} {x y : Term I}
noncomputable section

/-- Every application of Collection must have distinct members. -/
inductive Formed : W I → Prop where
  | individual (i : I) : Formed (atom i)
  | collect {p q : W I} : Formed p → Formed q → p ≠ q → Formed (pair p q)

theorem Formed.valid [Fintype I] {p : W I} (h : Formed p) : Valid p := by
  induction h with
  | individual i => exact atom_valid i
  | collect _ _ _ u v => exact u.pairing v

def wrap (a : I) (x : Term I) := Term.joint (.point a) x

inductive Numeral (a b : I) : Term I → Prop where
  | base : Numeral a b (.point b)
  | more {x : Term I} : Numeral a b x → Numeral a b (wrap a x)

theorem contribution (ab : a ≠ b) (h : Numeral a b x) :
    0 < weights x b ∧ weights x b ≤ 1 := by
  classical
  induction h with
  | base => change 0 < atom b b ∧ atom b b ≤ 1; simp
  | @more x _ ih =>
    change 0 < pair (atom a) (weights x) b ∧ pair (atom a) (weights x) b ≤ 1
    simp only [pair_apply, atom_apply, ite_eq_right ab]
    constructor <;> linarith

theorem legal (ab : a ≠ b) (h : Numeral a b x) : Formed (weights x) := by
  classical
  induction h with
  | base => exact .individual b
  | @more x hx ih =>
    refine .collect (.individual a) ih ?_
    intro eq
    have pos := (contribution ab hx).1
    change atom a = weights x at eq
    rw [← eq] at pos
    simp [ab] at pos

theorem cancel {p q : W I} (h : pair (atom a) p = pair (atom a) q) : p = q := by
  funext i
  have e := congrFun h i
  simp only [pair_apply] at e
  linarith

theorem fresh (ab : a ≠ b) (h : Numeral a b x) :
    weights (wrap a x) ≠ weights (.point b) := by
  classical
  intro eq
  have e := congrFun eq b
  change pair (atom a) (weights x) b = atom b b at e
  simp [ab] at e
  linarith [(contribution ab h).2]

theorem other {i : I} (ha : a ≠ i) (hb : b ≠ i) (h : Numeral a b x) :
    weights x i = 0 := by
  classical
  induction h with
  | base => change atom b i = 0; simp [hb]
  | @more x _ ih =>
    change pair (atom a) (weights x) i = 0
    simp [ha,ih]

/-- Uniqueness of Collections loses no information on this grammar. -/
theorem unique (ab : a ≠ b) (h : Numeral a b x) (k : Numeral a b y) :
    weights x = weights y ↔ x = y := by
  refine ⟨?_, congrArg weights⟩
  induction h generalizing y with
  | base =>
    cases k with
    | base => exact fun _ => rfl
    | more g => exact fun e => (fresh ab g e.symm).elim
  | more g ih =>
    cases k with
    | base => exact fun e => (fresh ab g e).elim
    | more k => exact fun e => congrArg (wrap _) (ih k (cancel (a := a) e))

end

/-! These are syntactic operations on a supplied description. -/
def fold {X : Type*} (z : X) (f : X → X) : Term I → X
  | .point _ => z
  | .joint _ t => f (fold z f t)

def add (a : I) (x y : Term I) := fold y (wrap a) x
def mul (a b : I) (x y : Term I) := fold (.point b) (add a y) x

theorem addition (h : Numeral a b x) (k : Numeral a b y) : Numeral a b (add a x y) := by
  induction h with
  | base => exact k
  | more _ ih => exact .more ih

theorem multiplication (h : Numeral a b x) (k : Numeral a b y) :
    Numeral a b (mul a b x y) := by
  induction h with
  | base => exact .base
  | more _ ih => exact addition k ih

theorem recursion (a b : I) {X : Type*} (z : X) (f : X → X) :
    ∃! g : {t // Numeral a b t} → X, g ⟨_,.base⟩ = z ∧
      ∀ x h, g ⟨wrap a x,.more h⟩ = f (g ⟨x,h⟩) := by
  refine ⟨fun t => fold z f t.val, ⟨rfl, fun _ _ => rfl⟩, ?_⟩
  rintro g ⟨init,rule⟩
  funext ⟨x,h⟩
  induction h with
  | base => exact init
  | more _ ih => exact (rule _ _).trans (congrArg f ih)

/-! Comparison with ordinary arithmetic. -/
def number (x : Term I) := fold 0 Nat.succ x

theorem same_number (h : Numeral a b x) (k : Numeral a b y) :
    number x = number y ↔ x = y := by
  refine ⟨?_,congrArg number⟩
  induction h generalizing y with
  | base =>
    cases k with
    | base => exact fun _ => rfl
    | more _ => exact fun e => (Nat.succ_ne_zero _ e.symm).elim
  | more _ ih =>
    cases k with
    | base => exact fun e => (Nat.succ_ne_zero _ e).elim
    | more g => exact fun e => congrArg (wrap _) (ih g (Nat.succ.inj e))

theorem every_number (a b : I) (n : ℕ) : ∃ t, Numeral a b t ∧ number t = n := by
  induction n with
  | zero => exact ⟨_,.base,rfl⟩
  | succ n ih =>
    obtain ⟨t,h,rfl⟩ := ih
    exact ⟨_,.more h,rfl⟩

theorem number_add (h : Numeral a b x) (y : Term I) :
    number (add a x y) = number x + number y := by
  induction h with
  | base => exact (Nat.zero_add _).symm
  | more _ ih => exact (congrArg Nat.succ ih).trans (Nat.succ_add _ _).symm

theorem number_mul (h : Numeral a b x) (k : Numeral a b y) :
    number (mul a b x y) = number x * number y := by
  induction h with
  | base => exact (Nat.zero_mul _).symm
  | @more x _ ih =>
    change number (add a y (mul a b x y)) = Nat.succ (number x) * number y
    rw [number_add k, ih, Nat.succ_mul, Nat.add_comm]

theorem weight_b (ab : a ≠ b) (h : Numeral a b x) :
    weights x b = (1/2 : ℝ) ^ number x := by
  classical
  induction h with
  | base => change atom b b = (1/2:ℝ)^0; simp
  | @more x _ ih =>
    change pair (atom a) (weights x) b = (1/2:ℝ)^(number x + 1)
    rw [pair_apply, atom_apply, ite_eq_right ab, pow_succ, ih]
    ring

end ReasonProblem.Numerals
