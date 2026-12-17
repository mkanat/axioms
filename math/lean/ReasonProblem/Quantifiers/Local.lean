import ReasonProblem.Quantifiers.Range
import ReasonProblem.Higher.Bundle

/-! Observability on the sequence of answers. A continuous recoding
settles any requested finite beginning after some finite observation. -/
namespace ReasonProblem.Quantifiers
open Possibility Higher Current

def Open (P : Replies → Prop) :=
  ∀ p, P p → ∃ n, ∀ q, Prefix p q n → P q

def Continuous (f : Replies → Replies) :=
  ∀ p n, ∃ m, ∀ q, Prefix p q m → Prefix (f p) (f q) n

theorem Open.pull {P : Replies → Prop} {f : Replies → Replies}
    (h : Open P) (g : Continuous f) : Open (fun x => P (f x)) := by
  intro x a
  obtain ⟨n,k⟩ := h (f x) a
  obtain ⟨m,t⟩ := g x n
  exact ⟨m,fun y l => k (f y) (t y l)⟩

theorem Open.bit (i : ℕ) (b : Bool) : Open (fun x => x i = b) :=
  fun _ h => ⟨i+1,fun _ e => (e i (by omega)).symm.trans h⟩

theorem Open.both {P R : Replies → Prop} (h : Open P) (k : Open R) :
    Open (fun x => P x ∧ R x) := by
  rintro x ⟨a,b⟩
  obtain ⟨m,g⟩ := h _ a
  obtain ⟨n,f⟩ := k _ b
  exact ⟨max m n,fun y e => ⟨g y (cut e (le_max_left ..)),f y (cut e (le_max_right ..))⟩⟩

theorem Open.any {A : Type} {P : A → Replies → Prop} (h : ∀ i, Open (P i)) :
    Open (fun x => ∃ i, P i x) := by
  rintro x ⟨i,a⟩
  obtain ⟨m,g⟩ := h i x a
  exact ⟨m,fun y e => ⟨i,g y e⟩⟩

theorem Continuous.copy (f : ℕ → ℕ) : Continuous (fun x n => x (f n)) := by
  intro x n
  induction n with
  | zero => exact ⟨0,fun _ _ _ h => (Nat.not_lt_zero _ h).elim⟩
  | succ n ih =>
    obtain ⟨k,h⟩ := ih
    refine ⟨k + f n + 1,fun y e i t => ?_⟩
    rcases Nat.lt_or_eq_of_le (Nat.le_of_lt_succ t) with l|rfl
    · exact h y (cut e (by omega)) _ l
    exact e (f i) (by omega)

theorem unchanged : Continuous (fun x => x) := fun _ n => ⟨n,fun _ e => e⟩
theorem constant (p : Replies) : Continuous (fun _ => p) := fun _ _ => ⟨0,fun _ _ _ _ => rfl⟩

theorem Continuous.comp {f g : Replies → Replies} (a : Continuous f) (b : Continuous g) :
    Continuous (fun x => f (g x)) := by
  intro x n
  obtain ⟨m,h⟩ := a (g x) n
  obtain ⟨j,r⟩ := b x m
  exact ⟨j,fun y e => h (g y) (r y e)⟩

theorem Continuous.pair {f g : Replies → Replies} (a : Continuous f) (b : Continuous g) :
    Continuous (fun x => Higher.join (f x) (g x)) := by
  intro x n
  obtain ⟨k,h⟩ := uses n
  obtain ⟨i,r⟩ := a x k
  obtain ⟨j,s⟩ := b x k
  exact ⟨max i j,fun y e =>
    h _ _ _ _ (r y (cut e (le_max_left ..))) (s y (cut e (le_max_right ..)))⟩

def left (x : Replies) : Replies := fun i => x (standard (Loop.table (standard.symm i)))
def right (x : Replies) : Replies := fun i => x (standard (Loop.data (standard.symm i)))

theorem fst : Continuous left := Continuous.copy _
theorem snd : Continuous right := Continuous.copy _

@[simp] theorem take_left (x y : Replies) : left (Higher.join x y) = x := by
  funext i
  simp [left,Higher.join,Loop.table,ReasonProblem.Selection.head_front,
    ReasonProblem.Selection.rest_front]

@[simp] theorem take_right (x y : Replies) : right (Higher.join x y) = y := by
  funext i
  simp [right,Higher.join,Loop.data,ReasonProblem.Selection.head_front,
    ReasonProblem.Selection.rest_front]

@[simp] theorem reunite (x : Replies) : Higher.join (left x) (right x) = x := by
  obtain ⟨p,q,rfl⟩ := Higher.split x
  simp

end ReasonProblem.Quantifiers
