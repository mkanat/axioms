import Knowing.BoardGame

/-! # A circuit-independent distribution on positive and negative arrays -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

variable {X I R : Type} {B : Set (Signal X)} {f : Signal X} {o : X} {δ : ℝ}
variable (D : Trial B f o δ)

def put (x : I → X) (i : I) (z : X) (j : I) := if j = i then z else x j

@[simp] theorem put_hit (x : I → X) (i : I) (z : X) : put x i z i = z := by simp [put]

theorem put_legal (x : I → X) (i : I) (fixed : constants B) :
    project B (bundle I B) (put x i) := by
  rintro g (⟨c,rfl⟩|⟨j,a,ha,rfl⟩)
  · exact fixed _
  by_cases e : j = i
  · subst j
    simpa [Function.comp_def] using ha
  have eq : (fun y => a (y j)) ∘ put x i = fun _ => a (x j) := by
    funext z
    simp [put,e]
  rw [eq]
  exact fixed _

def score (order : List I) (x : I → X) (g : (I → X) → ℝ) : ℝ :=
  match order with
  | [] => 0
  | i::is => D.yes.ev (fun z => g (put x i z)) - D.no.ev (fun z => g (put x i z)) +
    D.no.ev (fun z => score is (put x i z) g)

theorem interchange (order : List I) (x : I → X) (g : R → (I → X) → ℝ) (p : Draw R) :
    score D order x (fun y => p.ev (fun r => g r y)) =
    p.ev (fun r => score D order x (g r)) := by
  induction order generalizing x with
  | nil => simp [score]
  | cons i order ih =>
    simp only [score,ih]
    rw [Draw.commute D.yes p, Draw.commute D.no p, Draw.commute D.no p, p.add, p.sub]

theorem score_lower (order : List I) {x : I → X} {u v : ℝ} {g : (I → X) → ℝ}
    (ok : ¬ copies I f x) (yes : ∀ y, copies I f y → u ≤ g y)
    (no : ∀ y, ¬ copies I f y → g y ≤ v) :
    order.length * (u-v) ≤ score D order x g := by
  induction order generalizing x with
  | nil => simp [score]
  | cons i order ih =>
    have trueY (z : D.yes.sample) : copies I f (put x i (D.yes.val z)) :=
      ⟨i,by rw [put_hit]; exact D.accept _⟩
    have falseN (z : D.no.sample) : ¬ copies I f (put x i (D.no.val z)) := by
      rintro ⟨j,h⟩
      by_cases e : j = i
      · rw [e,put_hit] at h
        exact D.reject _ h
      rw [put,ite_eq_right e] at h
      exact ok ⟨j,h⟩
    rw [score,List.length_cons,Nat.cast_add,Nat.cast_one,add_mul,one_mul,add_comm]
    exact add_le_add (sub_le_sub (D.yes.lower fun z => yes _ (trueY z))
      (D.no.upper fun z => no _ (falseN z))) (D.no.lower fun z => ih (falseN z))

end Knowing.Packing
