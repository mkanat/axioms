import Knowing.BatchErrors
import Mathlib.Tactic.Ring
import Mathlib.Data.Fintype.Sigma
import Mathlib.Algebra.BigOperators.Ring.Finset

/-! # Choose one context with small weighted prediction error -/

noncomputable section
namespace Knowing.ProofCode
open Finset
open scoped Classical

variable {X I : Type} {t r : ℕ}

abbrev Batch (X : Type) (t : ℕ) := Fin t → X
abbrev Lists (X : Type) (t : ℕ) := Batch X t → Guesses t

structure Context (X : Type) (t : ℕ) where
  points : Batch X t
  known : Answers t
  slot : Fin t

def vote (B : Lists X t) (a : Context X t) (z : X) :=
  predict (B (Function.update a.points a.slot z)) a.known a.slot

def miss (f : X → Bool) (B : Lists X t) (a : Context X t) (z : X) : ℕ :=
  if vote B a z = f z then 0 else 1

def exampleOf (f : X → Bool) (p : Batch X t) (i : Fin t) : Context X t :=
  ⟨p,f ∘ p,i⟩

theorem replace (f : X → Bool) (B : Lists X t) (d : I → X)
    (x : Batch I t) (i : Fin t) (u : I) :
    miss f B (exampleOf f (d ∘ x) i) (d u) =
    err (B (d ∘ Function.update x i u)) (f ∘ d ∘ Function.update x i u) i := by
  have same : Function.update (d ∘ x) i (d u) = d ∘ Function.update x i u := by
    funext j
    by_cases b : j = i <;> simp [b]
  have prefixEq : ∀ j : Fin t, j.val < i.val →
      (f ∘ d ∘ x) j = (f ∘ d ∘ Function.update x i u) j := by
    intro j lt
    exact (congrArg (f ∘ d) (Function.update_of_ne (show j ≠ i by omega) u x)).symm
  have eq := predict_prefix (L:=B (d ∘ Function.update x i u)) prefixEq
  simp only [miss,vote,exampleOf,err,same,eq,Function.comp_apply,
    Function.update_self]

theorem weak [Fintype I] [Nonempty I] {f : X → Bool} {B : Lists X t}
    (len : 0 < t) (slack : 8*r ≤ t)
    (good : ∀ p, f ∘ p ∈ B p) (size : ∀ p, (B p).card ≤ 2^r) (d : I → X) :
    ∃ a : Context X t, 8 * (∑ u, miss f B a (d u)) ≤ Fintype.card I := by
  have : Nonempty (Fin t) := ⟨⟨0,len⟩⟩
  have : Nonempty (Batch I t) := ⟨fun _ => Classical.arbitrary I⟩
  let b (x : Batch I t) (i : Fin t) :=
    err (B (d ∘ x)) (f ∘ d ∘ x) i
  have bound (x) : 8 * (∑ i, b x i) ≤ t :=
    (Nat.mul_le_mul_left 8 (halving (good (d ∘ x)) (size _))).trans slack
  by_contra! fail
  have total (i : Fin t) :
      Fintype.card (Batch I t) * Fintype.card I <
      8 * (Fintype.card I * (∑ x : Batch I t, b x i)) := by
    have small (x : Batch I t) :
        Fintype.card I < 8 * (∑ u, b (Function.update x i u) i) := by
      simpa only [replace,b] using fail (exampleOf f (d ∘ x) i)
    have lt := sum_lt_sum_of_nonempty univ_nonempty (fun x _ => small x)
    rw [sum_const,card_univ,nsmul_eq_mul,← mul_sum,Inversions.recount i (fun x => b x i)] at lt
    exact lt
  have over := sum_lt_sum_of_nonempty univ_nonempty (fun i _ => total i)
  rw [sum_const,card_univ,Fintype.card_fin,nsmul_eq_mul,← mul_sum,← mul_sum,
    sum_comm] at over
  have lim := sum_le_sum (s:=univ) (fun x _ => bound x)
  rw [← mul_sum,sum_const,card_univ,nsmul_eq_mul] at lim
  simp only [Nat.cast_id] at over lim
  apply over.not_ge
  calc
    _ = Fintype.card I * (8 * ∑ x : Batch I t, ∑ i, b x i) := by ring
    _ ≤ Fintype.card I * (Fintype.card (Batch I t) * t) := Nat.mul_le_mul_left _ lim
    _ = _ := by ring

theorem weighted [Fintype X] [Nonempty X] {f : X → Bool} {B : Lists X t}
    (len : 0 < t) (slack : 8*r ≤ t)
    (good : ∀ p, f ∘ p ∈ B p) (size : ∀ p, (B p).card ≤ 2^r)
    (weight : X → ℕ) (pos : ∀ x, 0 < weight x) :
    ∃ a : Context X t, 8 * (∑ x, weight x * miss f B a x) ≤ ∑ x, weight x := by
  let I := Σ x : X, Fin (weight x)
  obtain ⟨x⟩ := ‹Nonempty X›
  let _ : Nonempty I := ⟨⟨x,⟨0,pos x⟩⟩⟩
  obtain ⟨a,h⟩ := weak len slack good size (fun i : I => i.1)
  refine ⟨a,?_⟩
  simpa [I,Fintype.sum_sigma,Fintype.card_sigma] using h

end Knowing.ProofCode
