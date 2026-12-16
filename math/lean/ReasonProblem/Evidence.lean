import ReasonProblem.Consequence
import Mathlib.Logic.Equiv.List
import Mathlib.Data.Set.Countable

/-! Finite evidence for properties of possible completions.
An existence statement about a finite record supplies no algorithm for
finding it or for checking an arbitrary predicate of completions. -/
namespace ReasonProblem.Evidence
open Consequence
variable {W Q Y : Type} (read : W → Q → Y)
def Agree (qs : List Q) (w v : W) := ∀ q ∈ qs, read w q = read v q
def Local (P : W → Prop) (w : W) := ∃ qs, ∀ v, Agree read qs w v → P v
def Observable (P : W → Prop) := ∀ w, P w → Local read P w

variable {read} {P T R : W → Prop} {w v : W}

theorem here (h : Local read P w) : P w := by
  obtain ⟨qs,h⟩ := h
  exact h w fun _ _ => rfl

theorem local_open (read : W → Q → Y) (P : W → Prop) : Observable read (Local read P) := by
  rintro w ⟨qs,h⟩
  refine ⟨qs, fun v hv => ⟨qs,fun t ht => h t ?_⟩⟩
  exact fun q m => (hv q m).trans (ht q m)

theorem greatest (hr : Observable read R) :
    Forces R (Local read P) ↔ Forces R P := by
  refine ⟨fun f v h => here (f v h), ?_⟩
  intro f v h
  obtain ⟨qs,g⟩ := hr v h
  exact ⟨qs, fun t ok => f t (g t ok)⟩

theorem atom (read : W → Q → Y) (q : Q) (test : Y → Prop) :
    Observable read (fun w => test (read w q)) :=
  fun _ h => ⟨[q], fun _ g => Eq.mp (congrArg test (g q (by simp))) h⟩

theorem meet (hp : Observable read P) (ht : Observable read T) :
    Observable read (fun w => P w ∧ T w) := by
  rintro w ⟨a,b⟩
  obtain ⟨p,h⟩ := hp w a
  obtain ⟨t,g⟩ := ht w b
  exact ⟨p ++ t, fun v eq => ⟨h v fun _ m => eq _ (List.mem_append_left _ m),
    g v fun _ m => eq _ (List.mem_append_right _ m)⟩⟩

theorem join (hp : Observable read P) (ht : Observable read T) :
    Observable read (fun w => P w ∨ T w) := by
  rintro w (a|b)
  · obtain ⟨qs,h⟩ := hp w a
    exact ⟨qs,fun v e => .inl (h v e)⟩
  obtain ⟨qs,h⟩ := ht w b
  exact ⟨qs,fun v e => .inr (h v e)⟩

theorem exists_open {I : Type*} (A : I → W → Prop) (h : ∀ i, Observable read (A i)) :
    Observable read (fun w => ∃ i, A i w) := by
  rintro w ⟨i,hi⟩
  obtain ⟨qs,h⟩ := h i w hi
  exact ⟨qs, fun v e => ⟨i,h v e⟩⟩

def implies (read : W → Q → Y) (P T : W → Prop) := Local read (fun w => P w → T w)
def refute (read : W → Q → Y) (P : W → Prop) := Local read (fun w => ¬ P w)

theorem deduction (hr : Observable read R) :
    Forces R (implies read P T) ↔ Forces (fun w => R w ∧ P w) T :=
  (greatest hr).trans (implication R P T).symm

/-- The deduction rule forces this meaning, up to pointwise agreement. -/
theorem unique_implication (h : Observable read T)
    (rule : ∀ U, Observable read U →
      (Forces U T ↔ Forces (fun w => U w ∧ P w) R)) :
    T = implies read P R := by
  have a := (deduction h).mpr ((rule T h).mp fun _ x => x)
  have b := (rule _ (local_open read _)).mpr
    ((deduction (P := P) (T := R) (local_open read _)).mp fun _ x => x)
  exact funext fun w => propext ⟨a w,b w⟩

theorem every {I : Type*} (A : I → W → Prop) (hr : Observable read R) :
    Forces R (Local read (fun w => ∀ i, A i w)) ↔ ∀ i, Forces R (A i) :=
  (greatest hr).trans (universal R (fun w i => A i w))

theorem excluded (read : W → Q → Y) (P : W → Prop) :
    (∀ w, P w ∨ refute read P w) ↔ Observable read (fun w => ¬ P w) := by
  classical
  exact ⟨fun h w n => (h w).resolve_left n, fun h w => (Classical.em (P w)).imp_right (h w)⟩

theorem dense (read : W → Q → Y) (P : W → Prop) :
    (∀ w, refute read (refute read P) w) ↔ ∀ w qs, ∃ v, Agree read qs w v ∧ P v := by
  classical
  constructor
  · intro h w qs
    by_contra! n
    exact here (h w) ⟨qs,n⟩
  intro h _
  refine ⟨[],?_⟩
  rintro v _ ⟨qs,k⟩
  obtain ⟨t,e,m⟩ := h v qs
  exact k t e m

end ReasonProblem.Evidence
