import ReasonProblem.Current
import ReasonProblem.Patterns

/-! Transfer for a two-sorted language. Full ranges of quantification
are used in the proof. No infinite object is placed at a stage. -/
namespace ReasonProblem.Transfer
open Current HF
universe u v
structure Model (N : Type u) (S : Type v) where
  z : N
  step : N → N
  add : N → N → N
  mul : N → N → N
  mem : N → S → Prop

inductive Term where
  | var (i : ℕ)
  | nil
  | succ (t : Term)
  | plus (a b : Term)
  | times (a b : Term)

inductive Statement where
  | eq (x y : Term)
  | member (x : Term) (i : ℕ)
  | neg (p : Statement)
  | conj (p q : Statement)
  | allN (p : Statement)
  | allS (p : Statement)

variable {N : Type u} {S : Type v}

def val (m : Model N S) (x : ℕ → N) : Term → N
  | .var i => x i
  | .nil => m.z
  | .succ t => m.step (val m x t)
  | .plus a b => m.add (val m x a) (val m x b)
  | .times a b => m.mul (val m x a) (val m x b)

def bind {X : Type*} (x : ℕ → X) (a : X) : ℕ → X
  | 0 => a
  | n+1 => x n

def holds (m : Model N S) (x : ℕ → N) (s : ℕ → S) : Statement → Prop
  | .eq a b => val m x a = val m x b
  | .member a i => m.mem (val m x a) (s i)
  | .neg p => ¬ holds m x s p
  | .conj p q => holds m x s p ∧ holds m x s q
  | .allN p => ∀ n, holds m (bind x n) s p
  | .allS p => ∀ t, holds m x (bind s t) p

def ordinary : Model ℕ (Set ℕ) :=
  ⟨0,Nat.succ,(· + ·),(· * ·),fun n t => n ∈ t⟩
def collections : Model Count Pattern :=
  ⟨zero,next,plus,times,fun n p => Mem (standard n) (p.code (standard n + 1))⟩

theorem term (t : Term) (x : ℕ → Count) :
    standard (val collections x t) = val ordinary (standard ∘ x) t := by
  induction t with
  | var | nil => rfl
  | succ t h => exact (standard_next _).trans (congrArg Nat.succ h)
  | plus a b h g => exact (standard_plus _ _).trans (congrArg₂ Nat.add h g)
  | times a b h g => exact (standard_times _ _).trans (congrArg₂ Nat.mul h g)

theorem bind_map {X Y : Type*} (f : X → Y) (x : ℕ → X) (a : X) :
    f ∘ bind x a = bind (f ∘ x) (f a) := by
  funext i
  cases i <;> rfl

theorem transfer (p : Statement) (x : ℕ → Count) (s : ℕ → Pattern) :
    holds collections x s p ↔ holds ordinary (standard ∘ x) (answers ∘ s) p := by
  induction p generalizing x s with
  | eq a b =>
    simp only [holds, ← term, standard.injective.eq_iff]
  | member a i =>
    simp only [holds, ← term]
    rfl
  | neg _ ih => exact not_congr (ih x s)
  | conj _ _ i j => exact and_congr (i x s) (j x s)
  | allN _ ih =>
    simp only [holds, ih, bind_map]
    rw [standard.surjective.forall]
  | allS _ ih =>
    simp only [holds, ih, bind_map]
    rw [all_patterns.symm.surjective.forall]
    rfl

/-- Predicates may themselves quantify over patterns. At this point
comprehension is in the surrounding logic. -/
theorem comprehension (P : Count → Prop) :
    ∃! s : Pattern, ∀ x, collections.mem x s ↔ P x := by
  let t : Set ℕ := {i | P (standard.symm i)}
  have e (s : Pattern) : (∀ x, collections.mem x s ↔ P x) ↔ all_patterns.symm s = t := by
    rw [Set.ext_iff, standard.surjective.forall]
    change (∀ x, collections.mem x s ↔ P x) ↔
      (∀ x, collections.mem x s ↔ P (standard.symm (standard x)))
    simp
  simp_rw [e]
  exact ⟨all_patterns t, Equiv.symm_apply_apply _ _,
    fun s h => all_patterns.symm.injective (h.trans (Equiv.symm_apply_apply _ _).symm)⟩

end ReasonProblem.Transfer
