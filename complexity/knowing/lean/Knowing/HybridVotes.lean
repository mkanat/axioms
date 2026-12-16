import Knowing.TagPrefixes
import Mathlib.Data.Fintype.Sigma

/-!
# Separating pairs by a short list of single-source experiments

For every distribution on the pairs, some experiment does better than
chance. Reweight each pair by the cost of the current list and repeat.
The distribution can be a uniform index with repeated pairs.
-/

noncomputable section
namespace Knowing.Isolation
open Finset Inversions Matching Inversions.Votes
open scoped Classical

variable {X J : Type} [Fintype J] [Nonempty J] {K : ℕ}

def Advantage (K : ℕ) (P : Signal X → Prop) (x y : J → X) :=
  ∀ (I : Type) [Fintype I] [Nonempty I] (a : I → J),
    ∃ f, P f ∧
      K * (∑ i, bit (f (y (a i)))) + Fintype.card I < K * (∑ i, bit (f (x (a i))))

private theorem next {P : Signal X → Prop} {x y : J → X} (h : Advantage K P x y)
    (W : J → ℕ) (p : ∀ j, 0 < W j) :
    ∃ f, P f ∧ (∑ j, factor (2*K) (f (x j)) (f (y j)) * W j) ≤
      (scale (2*K)-1) * ∑ j, W j := by
  let I := Σ j, Fin (W j)
  let j := Classical.arbitrary J
  let _ : Nonempty I := ⟨⟨j,0,p j⟩⟩
  obtain ⟨f,ok,gap⟩ := h I Sigma.fst
  let g : I → Signal Bool := fun i b => if b then f (x i.1) else f (y i.1)
  have v : K * score g false + Fintype.card I < K * score g true := by
    simpa [g,score] using gap
  have e := average v
  refine ⟨f,ok,?_⟩
  simp only [I,g,Bool.false_eq_true,↓reduceIte,Fintype.sum_sigma,sum_const,card_univ,
    Fintype.card_fin,Fintype.card_sigma,nsmul_eq_mul,Nat.cast_id] at e
  simpa only [mul_comm] using e

theorem short_votes {P : Signal X → Prop} {x y : J → X} (h : Advantage K P x y)
    {s : ℕ} (size : Fintype.card J < 2^s) (pos : 0 < K) :
    ∃ l : List (Signal X), l.length = steps K s ∧ (∀ f ∈ l, P f) ∧
      ∀ j, votes l (y j) < votes l (x j) := by
  have p : 0 < 2*K := by omega
  have paid (l : List (Signal X)) (j : J) : 0 < cost (2*K) (x j) (y j) l := by
    induction l with
    | nil => exact Nat.zero_lt_one
    | cons f l ih => exact Nat.mul_pos (Nat.mul_pos (by omega) (by omega)) ih
  have get (n : ℕ) : ∃ l : List (Signal X), l.length = n ∧ (∀ f ∈ l, P f) ∧
      ∑ j, cost (2*K) (x j) (y j) l ≤ (scale (2*K)-1)^n * Fintype.card J := by
    induction n with
    | zero => exact ⟨[],rfl,by simp,by simp [cost]⟩
    | succ n ih =>
      obtain ⟨l,el,all,le⟩ := ih
      obtain ⟨f,pf,hf⟩ := next h _ (paid l)
      refine ⟨f :: l,by simp [el],?_,?_⟩
      · intro g hg
        rcases List.mem_cons.mp hg with rfl|old
        · exact pf
        exact all _ old
      rw [pow_succ',mul_assoc]
      exact hf.trans (Nat.mul_le_mul_left _ le)
  obtain ⟨l,el,all,le⟩ := get (steps K s)
  have a := shrink (Nat.mul_pos p (Nat.succ_pos (2*K))) size
  refine ⟨l,el,all,fun j => win (q:=2*K) p ?_⟩
  rw [el]
  exact lt_of_le_of_lt (single_le_sum (f:=fun i => cost (2*K) (x i) (y i) l)
    (fun _ _ => Nat.zero_le _) (mem_univ j)) (lt_of_le_of_lt le a)

end Knowing.Isolation
