import Knowing.SignedTests

/-!
# The test on every distribution of pairs

Weight pairs of yes and no instances by arbitrary natural numbers.
Two monotone tests are allowed. One bets on the yes instance, with
multiplier M, the other on the no instance, with multiplier M-1.
-/

noncomputable section
namespace Knowing.Inversions.Dual
open Finset Votes
open scoped Classical

variable {X J : Type} [Fintype J] {src : Set (Signal X)} {s M : ℕ}

def total (W : J → ℕ) (x : J → X) (f : X → ℕ) := ∑ j, f (x j) * W j

def count (W : J → ℕ) (x : J → X) (g : Signal X) := total W x (fun v => bit (g v))

/-- A pair of tests of size at most s beats the requested weighted
margin for each choice of weights. The tests may depend on the weights. -/
def Duel (src : Set (Signal X)) (s M : ℕ) (x y : J → X) :=
  ∀ W : J → ℕ, ∃ g h, Small src s g ∧ Small src s h ∧
    (∑ j, W j) + M*count W y g + (M-1)*count W x h ≤
      M*count W x g + (M-1)*count W y h

private theorem best (x y : J → X) (W : J → ℕ) (l : List (Signal X))
    (tests : ∀ g ∈ l, Small src s g) (zero : (fun _ => False) ∈ src) :
    ∃ g, Small src s g ∧ total W x (votes l) + l.length * count W y g ≤
      total W y (votes l) + l.length * count W x g := by
  induction l with
  | nil => exact ⟨_,⟨0,Nat.zero_le _,_,.start,zero⟩,by simp [total]⟩
  | cons f l ih =>
    obtain ⟨g,c,le⟩ := ih (fun v hv => tests _ (List.mem_cons_of_mem _ hv))
    have add (z : J → X) : total W z (votes (f :: l)) =
        count W z f + total W z (votes l) := by
      simp [total,count,add_mul,sum_add_distrib]
    rw [List.length_cons,add,add]
    by_cases win : count W x f + count W y g ≤ count W x g + count W y f
    · exact ⟨g,c,by rw [Nat.succ_mul,Nat.succ_mul]; omega⟩
    have := Nat.mul_le_mul_left l.length (le_of_not_ge win)
    rw [mul_add,mul_add] at this
    exact ⟨f,tests _ List.mem_cons_self,by rw [Nat.succ_mul,Nat.succ_mul]; omega⟩

theorem Signed.duel {f : Signal X} (rep : Signed src s M f) (x y : J → X)
    (yes : ∀ i, f (x i)) (no : ∀ i, ¬f (y i)) (zero : (fun _ => False) ∈ src) :
    Duel src s M x y := by
  obtain ⟨P,N,p,n,ap,an,v⟩ := rep
  intro W
  obtain ⟨g,cg,eg⟩ := best x y W _ ap zero
  obtain ⟨h,ch,eh⟩ := best y x W _ an zero
  have pos : total W x (votes P) = total W x (votes N) + ∑ j, W j := by
    simp [total,v,bit,yes,add_mul,sum_add_distrib]
  have neg : total W y (votes P) = total W y (votes N) := by simp [total,v,bit,no]
  rw [pos,neg,p] at eg
  rw [show N.length = M-1 by omega] at eh
  exact ⟨g,h,cg,ch,by omega⟩

theorem necessary {A : Set (Signal X)} {b : ℕ} {f : Signal X} (c : Code src s b A)
    (out : f ∈ A) (constants : ∀ p : Prop, (fun _ => p) ∈ src)
    (x y : J → X) (yes : ∀ i, f (x i)) (no : ∀ i, ¬f (y i)) :
    Duel src ((b+1)*(s+1)) (2^b) x y :=
  (signed c out constants).duel x y yes no (constants False)

end Knowing.Inversions.Dual
