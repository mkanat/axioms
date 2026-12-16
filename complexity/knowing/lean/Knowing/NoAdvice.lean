import Knowing.Auxiliary

/-!
# The probability of certifying every empty block with auxiliary data

The advice string can depend on the entire oracle. A test of any one
coordinate may have arbitrarily many certificates. The uniformity needed
here is that after fixing a world each coordinate test is a narrow DNF
of the auxiliary bits, and after fixing the auxiliary bits every yes
answer has a short certificate in the base blocks.
-/

noncomputable section
namespace Knowing.Auxiliary
open Finset Cslib Cslib.DecisionTree Cslib.BitString EmptyBlocks
open scoped Classical

variable {I J L X R A : Type} [DecidableEq I] [DecidableEq J] [DecidableEq X]
  [Fintype I] [Fintype J] [Fintype L] [Fintype X] [Fintype R] [Fintype A] [Nonempty L]
  {q k d H l : ℕ}

def answer (T : (X → Bool) → Test I J q) (w : World I J) (i : I) (x : X → Bool) :=
  decide ((T x).yes w i)

omit [DecidableEq I] [DecidableEq J] [DecidableEq X] [Fintype I] [Fintype J] [Fintype X] in
theorem correct_iff (T : (X → Bool) → Test I J q) (w : World I J) (x : X → Bool) :
    Correct (T x) w ↔ ∀ i, answer T w i x = !(w i).1 := by
  unfold Correct answer
  apply forall_congr'
  intro i
  conv_rhs => rw [Bool.eq_iff_iff,decide_eq_true_eq,Bool.not_eq_true']

theorem joint (lines : Lines I L k) (supply : 2*(Fintype.card I*q) ≤ Fintype.card L)
    (room : 2*(k*q) ≤ Fintype.card J)
    (T : (X → Bool) → Test I J q) (trees : ∀ w i, complexity (answer T w i) ≤ d)
    (draw : World I J → R → X → Bool) (flat : ∀ w, Flat (Fintype.card I*d) (draw w)) :
    (∑ w, (univ.filter fun r => Correct (T (draw w r)) w).card) * 2^k ≤
      8 * Fintype.card (World I J) * Fintype.card R := by
  have each (w : World I J) :
      (univ.filter fun r => Correct (T (draw w r)) w).card * 2^Fintype.card X ≤
        (univ.filter fun x => Correct (T x) w).card * (2*Fintype.card R) := by
    simpa only [correct_iff] using compare (draw w) (flat w) (answer T w) (trees w)
      (fun i => !(w i).1)
  have flip : (∑ w, (univ.filter fun x => Correct (T x) w).card) =
      ∑ x, (univ.filter (Correct (T x))).card := by
    simp_rw [card_filter]
    exact sum_comm
  have fair := sum_le_sum (s:=univ) fun x _ => success (T x) lines supply room
  rw [← sum_mul,sum_const,smul_eq_mul,card_univ,Fintype.card_fun,Fintype.card_bool] at fair
  have all := sum_le_sum (s:=univ) fun w _ => each w
  rw [← sum_mul,← sum_mul,flip] at all
  apply Nat.le_of_mul_le_mul_right _ (show 0 < 2^Fintype.card X by positivity)
  rw [mul_right_comm]
  refine (Nat.mul_le_mul_right _ all).trans ?_
  rw [mul_right_comm]
  exact (Nat.mul_le_mul_right _ fair).trans (le_of_eq (by ring))

theorem advised (lines : Lines I L k) (supply : 2*(Fintype.card I*q) ≤ Fintype.card L)
    (room : 2*(k*q) ≤ Fintype.card J)
    (tests : A → (X → Bool) → Test I J q)
    (trees : ∀ a w i, complexity (answer (tests a) w i) ≤ d)
    (draw : World I J → R → X → Bool) (flat : ∀ w, Flat (Fintype.card I*d) (draw w)) :
    (∑ w, (univ.filter fun r => ∃ a, Correct (tests a (draw w r)) w).card) * 2^k ≤
      Fintype.card A * (8 * Fintype.card (World I J) * Fintype.card R) := by
  let P := fun a w => univ.filter fun r => Correct (tests a (draw w r)) w
  have one (w : World I J) :
      (univ.filter fun r => ∃ a, Correct (tests a (draw w r)) w).card ≤
        ∑ a, (P a w).card := by
    refine le_trans (card_le_card ?_) (card_biUnion_le (s:=univ) (t:=fun a => P a w))
    intro r hr
    obtain ⟨u,a,h⟩ := mem_filter.mp hr
    exact mem_biUnion.mpr ⟨a,mem_univ _,mem_filter.mpr ⟨u,h⟩⟩
  have total := sum_le_sum (s:=univ) fun w _ => one w
  rw [sum_comm] at total
  refine (Nat.mul_le_mul_right _ total).trans ?_
  rw [sum_mul]
  simpa only [sum_const,smul_eq_mul,card_univ] using
    sum_le_sum (s:=univ) fun a _ => joint lines supply room (tests a) (trees a) draw flat


/-- In more than half the draws, say, the auxiliary table meets its
density requirements. Then there is a valid table on which every advice
string fails, allowing an arbitrary dependence of the rare replacements
on the base world and the rest of the auxiliary table. -/
theorem escape (lines : Lines I L k)
    (supply : 2*(Fintype.card I*q) ≤ Fintype.card L)
    (room : 2*(k*q) ≤ Fintype.card J)
    (tests : A → (X → Bool) → Test I J q)
    (width : ∀ a w i, Narrow q (answer (tests a) w i))
    (deep : d ≤ l) (few : (16*q+1)*l ≤ Fintype.card X)
    (depth : 4*Fintype.card (A × World I J × I) ≤ 2^d)
    (small : 32*Fintype.card A ≤ 2^k)
    (pos : 0 < H) (rare : 2*(Fintype.card I*d) ≤ H)
    (draw : PartialAssignment X → World I J → Coins X H → X → Bool)
    (coin : ∀ ρ w r i, (r i).2.val ≠ 0 → draw ρ w r i = (r i).1)
    (valid : PartialAssignment X → World I J → Coins X H → Prop)
    (often : (PartialAssignment.withFree X l).card *
        (Fintype.card (World I J) * Fintype.card (Coins X H)) <
      2*(∑ ρ ∈ PartialAssignment.withFree X l, ∑ w, (univ.filter (valid ρ w)).card)) :
    ∃ ρ ∈ PartialAssignment.withFree X l, ∃ w r, valid ρ w r ∧
      ∀ a, ¬Correct (tests a (ρ.fill (draw ρ w r))) w := by
  let W := PartialAssignment.withFree X l
  let B := Fintype.card (World I J) * Fintype.card (Coins X H)
  let val := fun ρ => ∑ w, (univ.filter (valid ρ w)).card
  let F := fun a : A × World I J × I => answer (tests a.1) a.2.1 a.2.2
  have switch : 4*(W.filter (Miss d F)).card ≤ W.card := by
    have count := simultaneous F (fun _ => width _ _ _) deep few
    by_cases e : Fintype.card (A × World I J × I) = 0
    · rw [e,zero_mul] at count
      have z := (Nat.eq_zero_of_le_zero count)
      have y := (Nat.mul_eq_zero.mp z).resolve_left (by positivity)
      exact le_trans (Nat.mul_le_mul_left _ y.le) (by simp)
    apply Nat.le_of_mul_le_mul_left _ (Nat.pos_of_ne_zero e)
    rw [← mul_assoc, mul_comm _ 4]
    exact (Nat.mul_le_mul_right _ depth).trans count
  by_contra! blocks
  have single (ρ : PartialAssignment X) (hρ : ρ ∈ W) :
      4*val ρ ≤ B + if Miss d F ρ then 4*B else 0 := by
    by_cases fail : Miss d F ρ
    · rw [ite_eq_left fail]
      have bound : val ρ ≤ B := by
        have h := sum_le_sum (s:=univ) fun w _ => card_filter_le univ (valid ρ w)
        simpa only [sum_const,smul_eq_mul,card_univ] using h
      omega
    rw [ite_eq_right fail,add_zero]
    let U := fun a x => tests a (ρ.fill x)
    have costs (a w i) : complexity (answer (U a) w i) ≤ d := by
      exact (lt_of_not_ge fun h => fail ⟨(a,w,i),h⟩).le
    have total := advised lines supply room U costs (draw ρ)
      (fun w => forced_flat pos rare _ (coin ρ w))
    have sub : val ρ ≤ ∑ w, (univ.filter fun r => ∃ a, Correct (U a (draw ρ w r)) w).card := by
      apply sum_le_sum
      intro w _
      apply card_le_card
      intro r hr
      exact mem_filter.mpr ⟨mem_univ _,blocks ρ hρ w r (mem_filter.mp hr).2⟩
    have cap := (Nat.mul_le_mul_right (2^k) sub).trans total
    apply Nat.le_of_mul_le_mul_right _ (show 0 < 2^k by positivity)
    rw [mul_assoc]
    refine (Nat.mul_le_mul_left 4 cap).trans ?_
    exact (le_of_eq (by unfold B; ring :
      4 * (Fintype.card A * (8 * Fintype.card (World I J) * Fintype.card (Coins X H))) =
        B*(32*Fintype.card A))).trans (Nat.mul_le_mul_left _ small)
  have limit := sum_le_sum single
  rw [← mul_sum,sum_add_distrib,sum_const,smul_eq_mul,← sum_filter,sum_const,
    smul_eq_mul,mul_left_comm _ 4 B] at limit
  change W.card * B < 2*(∑ ρ ∈ W, val ρ) at often
  have h := Nat.mul_le_mul_right B switch
  rw [mul_assoc] at h
  have cap : 4*(∑ ρ ∈ W, val ρ) ≤ W.card*B + W.card*B :=
    limit.trans (Nat.add_le_add_left h _)
  omega

end Knowing.Auxiliary
