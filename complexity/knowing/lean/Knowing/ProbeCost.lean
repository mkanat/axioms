import Knowing.Advice

/-!
# Adaptive equality tests with different prices

We charge at least the reciprocal of the number of choices at the
queried cell. The maximum total charge along a path controls how many
worlds the program can serve, even with repeated visits to a cell.
-/

noncomputable section
namespace Knowing.Layers
open Finset Real
open scoped Classical

variable {H I X G J : Type} {S : I → Type} [∀ i, Fintype (S i)]

inductive Charged (T : Table H I X S) : ℝ → (World H S → G) → Prop where
  | finish (p g) (pos : 0 ≤ p) : Charged T p (fun _ => g)
  | raise {p q f} (run : Charged T p f) (le : p ≤ q) : Charged T q f
  | test {r p : ℝ} (i : I) (x : X) (rate : 1 ≤ r * Fintype.card (S i))
      {yes no : World H S → G} (a : Charged T p yes) (b : Charged T p no) :
      Charged T (r+p) (fun w => if T.value w i = x then yes w else no w)

variable {T : Table H I X S} {p q : ℝ} {f : World H S → G}

theorem Charged.bind (run : Charged T p f) (g : G → World H S → J)
    (next : ∀ y, Charged T q (g y)) : Charged T (p+q) (fun w => g (f w) w) := by
  induction run with
  | finish p y pos => exact (next y).raise (by linarith)
  | raise _ le ih => exact ih.raise (by linarith)
  | test i x rate _ _ a b =>
    rw [add_assoc]
    convert Charged.test i x rate a b using 1
    funext w
    by_cases h : T.value w i = x <;> simp [h]

theorem Charged.bound {v : Finset I} (run : Charged T p f)
    (accept : G → Finset H) {b : ℝ} (pos : 0 ≤ b)
    (size : ∀ g, ((accept g).card:ℝ) ≤ b)
    (c : Finset (World H S)) (seen : Known T v c) :
    ((successes accept f c).card : ℝ) ≤ b * exp p * capacity v S := by
  have mono {p q : ℝ} (le : p ≤ q) (v : Finset I) :
      b * exp p * capacity v S ≤ b * exp q * capacity v S :=
    mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left (exp_le_exp.mpr le) pos)
      (capacity_nonneg _)
  induction run generalizing v c with
  | finish p g hp =>
    exact (seen.leaf (accept g)).trans (mul_le_mul_of_nonneg_right
      ((size g).trans (le_mul_of_one_le_right pos (one_le_exp_iff.mpr hp))) (capacity_nonneg v))
  | raise _ le ih => exact (ih c seen).trans (mono le v)
  | @test r p i x rate yes no _ _ a d =>
    have hr : 0 ≤ r := by
      by_contra! neg
      linarith [mul_nonpos_of_nonpos_of_nonneg neg.le (Nat.cast_nonneg (α:=ℝ) (Fintype.card (S i)))]
    by_cases fresh : i ∈ v
    swap
    · refine le_trans ?_ (mono (show p ≤ r+p by linarith) v)
      by_cases ne : c.Nonempty
      swap
      · rw [Finset.not_nonempty_iff_eq_empty.mp ne]
        simp only [successes,filter_empty,card_empty,Nat.cast_zero]
        exact mul_nonneg (by positivity) (capacity_nonneg _)
      obtain ⟨w,hw⟩ := ne
      by_cases hit : T.value w i = x
      · refine le_trans (Nat.cast_le.mpr (card_le_card ?_)) (a c seen)
        intro z hz
        obtain ⟨mem,ok⟩ := mem_filter.mp hz
        dsimp only at ok
        exact mem_filter.mpr ⟨mem,by simpa only [seen z mem w hw i fresh,ite_eq_left hit] using ok⟩
      refine le_trans (Nat.cast_le.mpr (card_le_card ?_)) (d c seen)
      intro z hz
      obtain ⟨mem,ok⟩ := mem_filter.mp hz
      dsimp only at ok
      exact mem_filter.mpr ⟨mem,by simpa only [seen z mem w hw i fresh,ite_eq_right hit] using ok⟩
    have sub : successes accept (fun w => if T.value w i = x then yes w else no w) c ⊆
        successes accept yes (c.filter fun w => T.value w i = x) ∪ successes accept no c := by
      intro w hw
      obtain ⟨mem,ok⟩ := mem_filter.mp hw
      dsimp only at ok
      split at ok
      · exact mem_union_left _ (mem_filter.mpr ⟨mem_filter.mpr ⟨mem,by assumption⟩,ok⟩)
      · exact mem_union_right _ (mem_filter.mpr ⟨mem,ok⟩)
    have le := (Nat.cast_le (α:=ℝ)).mpr ((card_le_card sub).trans (card_union_le _ _))
    rw [Nat.cast_add] at le
    refine le.trans ((add_le_add (a _ (seen.seen i x)) (d c seen)).trans ?_)
    rw [← remove (S:=S) fresh,exp_add]
    have scale : 1 + (Fintype.card (S i) : ℝ) ≤ exp r * Fintype.card (S i) := by
      exact le_trans (by rw [add_mul,one_mul]; exact add_le_add_left rate _)
        (mul_le_mul_of_nonneg_right (add_one_le_exp r) (Nat.cast_nonneg _))
    have step := mul_le_mul_of_nonneg_right scale
      (mul_nonneg (show 0 ≤ b * exp p by positivity) (capacity_nonneg (S:=S) (v.erase i)))
    linarith only [step]

theorem Charged.total [Fintype H] [Fintype I] (run : Charged T p f)
    (accept : G → Finset H) {b : ℝ} (pos : 0 ≤ b)
    (size : ∀ g, ((accept g).card:ℝ) ≤ b) :
    ((successes accept f univ).card:ℝ) ≤ b * exp p * Fintype.card (∀ i, S i) := by
  have h := run.bound accept pos size (v:=univ) univ
    (fun _ _ _ _ i bad => False.elim (bad (mem_univ i)))
  simpa only [capacity,Fintype.card_pi,Nat.cast_prod] using h

end Knowing.Layers
