import Knowing.Duel
import Knowing.Update

/-!
# From a response to every weighting to one pair of voting lists

After T rounds every yes/no pair is separated by more than
(T/M) (M-1) votes, with the two list counts scaled by M and M-1.
The resulting slack is what permits exactly M levels of the counter.
-/

noncomputable section
namespace Knowing.Inversions.Dual
open Finset Votes
open scoped Classical

variable {X J : Type} {src : Set (Signal X)} {s M d : ℕ}

def cap (M : ℕ) := (2*M)*(2*M)
def base (M : ℕ) := cap M * cap M + 1
def rounds (M d : ℕ) := (base M - 1)*d

def credit (M : ℕ) (g h : Signal X) (x y : X) :=
  2*M*(M*bit (g x) + (M-1)*bit (h y))

def debit (M : ℕ) (g h : Signal X) (x y : X) :=
  credit M g h y x + 2*(M-1)

variable (g h : Signal X) (x y : X)

private theorem bounds (p : 0 < M) :
    credit M g h x y + 2*(M-1) ≤ cap M := by
  have a := Nat.mul_le_mul_left M (bit_le (g x))
  have b := Nat.mul_le_mul_left (M-1) (bit_le (h y))
  have c : M*bit (g x) + (M-1)*bit (h y) + 1 ≤ 2*M := by omega
  have e := Nat.mul_le_mul_left (2*M) c
  rw [mul_add (2*M) _ 1,mul_one] at e
  unfold credit cap
  omega

def weight (M : ℕ) (g h : Signal X) (x y : X) :=
  base M + debit M g h x y - credit M g h x y

private theorem equation (p : 0 < M) :
    weight M g h x y + credit M g h x y = base M + debit M g h x y := by
  have := bounds g h x y p
  have := Nat.le_mul_self (cap M)
  unfold weight base
  omega

def mark (M : ℕ) (l r : List (Signal X)) (x y : X) :=
  M*votes l x + (M-1)*votes r y

variable [Fintype J] {x y : J → X}

private theorem choose (p : 0 < M) (ok : Duel src s M x y) (W : J → ℕ) :
    ∃ g h, Small src s g ∧ Small src s h ∧
      ∑ j, weight M g h (x j) (y j) * W j ≤ (base M - 2) * ∑ j, W j := by
  obtain ⟨g,h,c,e,good⟩ := ok W
  refine ⟨g,h,c,e,?_⟩
  have law (z u : J → X) :
      ∑ j, credit M g h (z j) (u j) * W j =
      2*M*(M*count W z g + (M-1)*count W u h) := by
    simp only [credit,count,total,mul_sum,sum_add_distrib,mul_add,add_mul,mul_assoc]
  have eq := sum_congr (s₁:=univ) rfl fun j _ =>
    congrArg (· * W j) (equation g h (x j) (y j) p)
  simp only [debit,add_mul,sum_add_distrib,law,← mul_sum] at eq
  have v := Nat.mul_le_mul_left (2*M) good
  rw [add_assoc,mul_add] at v
  have r : 2*M = 2*(M-1)+2 := by omega
  have z : base M = base M - 2 + 2 := by
    have := Nat.mul_pos (Nat.mul_pos (by decide : 0<2) p) (Nat.mul_pos (by decide : 0<2) p)
    have pos : 0 < cap M := this
    have := Nat.mul_pos pos pos
    unfold base
    omega
  rw [show 2*M*(∑ j, W j) = 2*(M-1)*(∑ j, W j) + 2*(∑ j, W j)
      from by rw [← add_mul,r]] at v
  rw [show base M * (∑ j, W j) = (base M - 2) * (∑ j, W j) + 2 * (∑ j, W j)
    from by rw [← add_mul,← z]] at eq
  omega

private theorem play (p : 0 < M) (ok : Duel src s M x y) (t : ℕ) :
    ∃ (l r : List (Signal X)) (W : J → ℕ), l.length = t ∧ r.length = t ∧
      (∀ g ∈ l, Small src s g) ∧ (∀ h ∈ r, Small src s h) ∧
      (∑ j, W j) ≤ (base M - 2)^t * Fintype.card J ∧
      ∀ j, Margin.Balance (base M) t (2*M*mark M l r (x j) (y j))
        (2*M*mark M l r (y j) (x j) + 2*(M-1)*t) (W j) := by
  induction t with
  | zero =>
    exact ⟨[],[],fun _ => 1,rfl,rfl,by simp,by simp,by simp,by simp [Margin.Balance,mark]⟩
  | succ t ih =>
    obtain ⟨l,r,W,L,R,a,b,c,f⟩ := ih
    obtain ⟨g,h,cg,ch,le⟩ := choose p ok W
    refine ⟨g::l,h::r,fun j => weight M g h (x j) (y j) * W j,by simp [L],by simp [R],
      by simpa [cg] using a,by simpa [ch] using b,?_,fun j => ?_⟩
    · rw [pow_succ',mul_assoc]
      exact le.trans (Nat.mul_le_mul_left _ c)
    have A : credit M g h (x j) (y j) ≤ cap M :=
      (Nat.le_add_right _ _).trans (bounds g h _ _ p)
    have B : debit M g h (x j) (y j) ≤ cap M := bounds g h _ _ p
    have u : 0 < base M := Nat.succ_pos _
    have eq : cap M * cap M ≤ base M := Nat.le_succ _
    have v := (f j).update u eq A B
    unfold weight
    convert v using 1 <;> simp only [mark,debit,credit,add] <;> ring

theorem aggregate (p : 0 < M) (ok : Duel src s M x y) (size : Fintype.card J < 2^d) :
    ∃ l r : List (Signal X), l.length = rounds M d ∧ r.length = rounds M d ∧
      (∀ g ∈ l, Small src s g) ∧ (∀ h ∈ r, Small src s h) ∧
      ∀ j, M*mark M l r (y j) (x j) + (M-1)*rounds M d < M*mark M l r (x j) (y j) := by
  obtain ⟨l,r,W,L,R,a,b,c,f⟩ := play p ok (rounds M d)
  refine ⟨l,r,L,R,a,b,fun j => ?_⟩
  have pos : 0 < cap M :=
    Nat.mul_pos (Nat.mul_pos (by decide) p) (Nat.mul_pos (by decide) p)
  have q : 0 < base M - 1 := by simpa [base] using Nat.mul_pos pos pos
  have lt := shrink q size
  have v : W j < (base M - 1)^rounds M d :=
    lt_of_le_of_lt (single_le_sum (f:=W) (fun _ _ => Nat.zero_le _) (mem_univ j))
      (lt_of_le_of_lt c lt)
  have := Margin.win (Nat.succ_pos _) v (f j)
  simp only [mul_assoc] at this ⊢
  omega

end Knowing.Inversions.Dual
