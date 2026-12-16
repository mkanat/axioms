import Knowing.Coins

/-!
# Retaining a random set of rows

Every forbidden cell of a permutation input names two distinct rows.
Keep each row independently with probability p. Previously avoided
pairs can only reduce the chance that the next pair is retained.
-/

noncomputable section
open scoped Classical
namespace Knowing.Split
open Finset
variable {V : Type} [Fintype V] [DecidableEq V]

theorem prob_split (p : ℝ) (A B : (V → Bool) → Prop) :
    prob p A = prob p (fun G => A G ∧ B G) + prob p (fun G => A G ∧ ¬ B G) := by
  unfold prob
  rw [← sum_add_distrib]
  apply sum_congr rfl
  intro G _
  by_cases ha : A G <;> by_cases hb : B G <;> simp [ha,hb]

private def toggle (i : V) : Equiv.Perm (V → Bool) :=
  let f (G : V → Bool) := Function.update G i (!G i)
  let h : Function.LeftInverse f f := by
    intro G
    simp [f]
  ⟨f,f,h,h⟩

omit [Fintype V] in
private theorem toggled (i : V) (G : V → Bool) : toggle i G i = !G i :=
  Function.update_self _ _ _

omit [Fintype V] in
private theorem untouched {i j : V} (ne : j ≠ i) (G : V → Bool) : toggle i G j = G j :=
  Function.update_of_ne ne _ _

private theorem adjusted (p : ℝ) (G : V → Bool) (i : V) (hi : G i = true) :
    (1-p) * mass p G = p * mass p (toggle i G) := by
  have rest : (∏ j ∈ univ.erase i, coin p (toggle i G j)) =
      ∏ j ∈ univ.erase i, coin p (G j) := by
    exact prod_congr rfl (fun j hj => by rw [untouched (mem_erase.mp hj).1])
  unfold mass
  rw [← prod_erase_mul _ _ (mem_univ i),← prod_erase_mul _ (fun j => coin p (toggle i G j))
    (mem_univ i),rest,toggled,hi]
  simp [coin]
  ring

private theorem retain {p : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1) (A : (V → Bool) → Prop) (i : V)
    (down : ∀ G, A G → G i = true → A (toggle i G)) :
    prob p (fun G => A G ∧ G i = true) ≤ p * prob p A := by
  let yes (G : V → Bool) := A G ∧ G i = true
  let no (G : V → Bool) := A G ∧ ¬ G i = true
  have shift : (1-p) * prob p yes ≤ p * prob p no := by
    unfold prob
    rw [mul_sum,mul_sum]
    refine sum_le_sum_of_injOn (toggle i) (toggle i).injective.injOn (subset_univ _) ?_ ?_
    case refine_2 =>
      intro G _ _
      exact mul_nonneg hp (by split; exact mass_nonneg hp hp' _; exact le_rfl)
    intro G _
    by_cases h : yes G
    · have h' : no (toggle i G) :=
        ⟨down G h.1 h.2,by rw [toggled,h.2]; decide⟩
      rw [ite_eq_left h,ite_eq_left h']
      exact (adjusted p G i h.2).le
    · rw [ite_eq_right h,mul_zero]
      exact mul_nonneg hp (by split; exact mass_nonneg hp hp' _; exact le_rfl)
  have split : prob p A = prob p yes + prob p no := prob_split p A (fun G => G i = true)
  change prob p yes ≤ _
  rw [split]
  linarith

def clean (σ : Equiv.Perm V) (Z : Finset (V × V)) (G : V → Bool) :=
  ∀ e ∈ Z, ¬ (G e.1 = true ∧ G (σ.symm e.2) = true)

omit [Fintype V] in
private theorem closed (σ : Equiv.Perm V) (Z : Finset (V × V)) (i : V)
    (G) (h : clean σ Z G) (hi : G i = true) : clean σ Z (toggle i G) := by
  have sub (j : V) (hj : toggle i G j = true) : G j = true := by
    by_cases e : j = i
    · exact e.symm ▸ hi
    · rwa [untouched e] at hj
  exact fun e he a => h e he ⟨sub _ a.1,sub _ a.2⟩

theorem clean_bound {p : ℝ} (hp : 0 ≤ p) (hp' : p ≤ 1)
    (σ : Equiv.Perm V) (Z : Finset (V × V)) (legal : ∀ i, (i,σ i) ∉ Z) :
    (1-p^2)^Z.card ≤ prob p (clean σ Z) := by
  have pos : 0 ≤ 1-p^2 := by nlinarith
  induction Z using Finset.induction_on with
  | empty => simp [prob,clean,mass_sum]
  | @insert e Z h ih =>
    let A := clean σ Z
    let i := e.1
    let j := σ.symm e.2
    have ne : i ≠ j := by
      intro eq
      have ej : e.2 = σ e.1 := by rw [show e.1 = σ.symm e.2 from eq, Equiv.apply_symm_apply]
      exact legal i (by unfold i; rw [← ej]; exact mem_insert_self _ _)
    let B (G : V → Bool) := G i = true ∧ G j = true
    have hit : prob p (fun G => A G ∧ B G) ≤ p^2 * prob p A := by
      have one := retain hp hp' A i (closed σ Z i)
      have two := retain hp hp' (fun G => A G ∧ G i = true) j
        (fun G ok hj => ⟨closed σ Z j G ok.1 hj,by rw [untouched ne,ok.2]⟩)
      simpa only [B,and_assoc,sq,mul_assoc] using le_trans two (mul_le_mul_of_nonneg_left one hp)
    have eq : clean σ (insert e Z) = fun G => A G ∧ ¬ B G := by
      funext G
      simp [clean,A,B,i,j,and_comm]
    have old := ih (fun k hk => legal k (mem_insert_of_mem hk))
    rw [eq,card_insert_of_notMem h,pow_succ]
    refine le_trans (mul_le_mul_of_nonneg_right old pos) ?_
    change prob p A * (1-p^2) ≤ _
    have split := prob_split p A B
    linarith

end Knowing.Split
