import Knowing.Switch

/-!
# The cost of using a single triple

Sum the local inequalities over all permutations and all ordered
row pairs. Each zero test receives exactly one charge in each
orientation. Switching two rows permutes the list of permutations.
-/

namespace Knowing.Split
open Finset
variable {V : Type} [Fintype V] [DecidableEq V]

private theorem square (m k a b c : ℕ) (h : a+b+c = m+k) (ha : a ≤ m)
    (hb : b ≤ m) (hc : c ≤ m) : a^2+b^2+c^2 ≤ m^2+k^2 := by
  by_cases h₀ : m = 0
  · simp [show a = 0 by omega, show b = 0 by omega, show c = 0 by omega]
  have hm := Nat.pos_of_ne_zero h₀
  zify at h ha hb hc hm ⊢
  refine (mul_le_mul_iff_right₀ hm).mp ?_
  have pos := mul_nonneg (mul_nonneg (sub_nonneg.mpr ha) (sub_nonneg.mpr hb)) (sub_nonneg.mpr hc)
  have pos' : 0 ≤ (a:ℤ)*b*c := by positivity
  have eq : (k:ℤ) = a+b+c-(m:ℤ) := by linarith
  rw [eq]
  linarith

omit [DecidableEq V] in
private theorem colors (s : Tests V) (h : Balanced s.owner) :
    2 * ((Fintype.card V / 2) * ((Fintype.card V+1)/2)) ≤ ∑ i, ∑ j, cross s i j := by
  let n := Fintype.card V
  let m := (n+1)/2
  let k := n/2
  have mn : n = m+k := by unfold m k; omega
  have total : ∑ t, count s.owner t = n := by
    simp only [count,Fintype.card_subtype,sum_card_fiberwise_eq_card_filter]
    simp [n]
  rw [Fin.sum_univ_three] at total
  have upper : (∑ t, (count s.owner t)^2) ≤ m^2+k^2 := by
    rw [Fin.sum_univ_three]
    exact square _ _ _ _ _ (total.trans mn) (h 0) (h 1) (h 2)
  have row (i) : (∑ j, cross s i j) + count s.owner (s.owner i) = n := by
    have hb : (∑ j : V, if s.owner j = s.owner i then (1:ℕ) else 0) = count s.owner (s.owner i) := by
      simp [count,Fintype.card_subtype]
    rw [← hb, ← sum_add_distrib]
    calc
      _ = ∑ _ : V, 1 := by
        apply sum_congr rfl
        intro j _
        by_cases e : s.owner i = s.owner j
        · simp [cross,e]
        · simp [cross,e,Ne.symm e]
      _ = n := by simp [n]
  have ans : (∑ i, ∑ j, cross s i j) + (∑ t, (count s.owner t)^2) = n^2 := by
    have hsq : (∑ i, count s.owner (s.owner i)) = ∑ t, (count s.owner t)^2 := by
      rw [← sum_fiberwise univ s.owner]
      apply sum_congr rfl
      intro t _
      calc
        _ = ∑ _i ∈ univ.filter (fun i => s.owner i = t), count s.owner t :=
          sum_congr rfl (fun i hi => by rw [(mem_filter.mp hi).2])
        _ = _ := by simp [count,Fintype.card_subtype,sq]
    rw [← hsq, ← sum_add_distrib]
    simp_rw [row]
    simp [sq,n]
  have h₂ : n^2 = m^2+k^2 + 2*(k*m) := by rw [mn]; ring
  change 2*(k*m) ≤ _
  omega

private theorem bill_total (σ : Equiv.Perm V) (s : Tests V) :
    ∑ i, ∑ j, bill s σ i j = s.zeros.card := by
  let hit (e : V × V) : ℕ := if e ∈ s.zeros then 1 else 0
  calc
    _ = ∑ e, hit e := by
      rw [Fintype.sum_prod_type]
      exact sum_congr rfl (fun i _ => Fintype.sum_equiv σ _ _ (fun _ => rfl))
    _ = _ := by simp [hit]

private def exchange (i j : V) : Equiv.Perm (Equiv.Perm V) where
  toFun σ := switch σ i j
  invFun σ := switch σ i j
  left_inv σ := switch_twice σ i j
  right_inv σ := switch_twice σ i j

theorem one_needs {f : Triple V} (hf : Sound f) {w : ℕ}
    (all : ∀ σ : Equiv.Perm V, ∃ s, Explains f 0 w σ s) :
    (Fintype.card V / 2) * ((Fintype.card V+1) / 2) ≤ w := by
  choose a ha using all
  let X (σ : Equiv.Perm V) (i j : V) := cross (a σ) i j
  let Y (σ : Equiv.Perm V) (i j : V) := bill (a σ) σ i j + bill (a σ) σ j i
  have single (i j : V) :
      ∑ σ : Equiv.Perm V, X σ i j ≤ ∑ σ, Y σ i j := by
    have e (A : Equiv.Perm V → V → V → ℕ) :
        ∑ σ, A (switch σ i j) i j = ∑ σ, A σ i j :=
      Fintype.sum_equiv (exchange i j) _ _ (fun _ => rfl)
    have le : (∑ σ, (X σ i j + X (switch σ i j) i j)) ≤
        ∑ σ, (Y σ i j + Y (switch σ i j) i j) :=
      sum_le_sum (fun σ _ => swap_cost hf i j (ha σ) (ha _))
    rw [sum_add_distrib,sum_add_distrib,e,e] at le
    omega
  have together : (∑ σ, ∑ i, ∑ j, X σ i j) ≤ ∑ σ, ∑ i, ∑ j, Y σ i j := by
    rw [sum_comm, sum_comm (s := (univ : Finset (Equiv.Perm V)))]
    apply sum_le_sum
    intro i _
    rw [sum_comm, sum_comm (s := (univ : Finset (Equiv.Perm V)))]
    exact sum_le_sum (fun j _ => single i j)
  have bound (σ) : (∑ i, ∑ j, Y σ i j) ≤ 2*w := by
    unfold Y
    simp_rw [sum_add_distrib]
    rw [bill_total, sum_comm, bill_total]
    have := (ha σ).misses
    omega
  have h := le_trans (sum_le_sum (fun σ _ => colors (a σ) (ha σ).balanced))
    (le_trans together (sum_le_sum (fun σ _ => bound σ)))
  simp only [sum_const,card_univ,smul_eq_mul] at h
  exact Nat.le_of_mul_le_mul_left
    (Nat.le_of_mul_le_mul_left h Fintype.card_pos) (by decide)

end Knowing.Split
