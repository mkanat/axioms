import Knowing.CliqueLog

/-! # Bounds for every polynomial size and every sufficiently large graph -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Cslib.Circuits.Monotone.RealWPluck

def loss (d u : ℕ) := 524288 * d * digits u * digits (digits u)

theorem parameters (d : ℕ) (pos : 0 < d) :
    ∃ N : ℕ, ∀ u ≥ N,
      let l := d * digits u
      10 ≤ l ∧ 16 * hrQ 2 l ≤ loss d u ∧ 2^extra (hrBits 2 l) (sideLength l) ≤ u := by
  obtain ⟨T,sq⟩ := square_limit (1000000*d)
  refine ⟨2^(T+d+10),?_⟩
  intro u large
  let x := digits u
  let l := d*x
  have a : T+d+10 ≤ x := many_digits large
  have big : 10 ≤ l := by unfold l; nlinarith only [a,pos,Nat.zero_le T,Nat.zero_le d]
  have upper : l ≤ x^2 := by
    rw [pow_two]
    exact Nat.mul_le_mul_right _ (by omega : d ≤ x)
  obtain ⟨q,v⟩ := alphabet_bound big upper
  have small : extra (hrBits 2 l) (sideLength l) + 2 ≤ x :=
    few_bits pos (by have := digits_pos x; omega) big v (sq x (by omega))
  have room : 2^extra (hrBits 2 l) (sideLength l) ≤ u := by
    refine (Nat.pow_le_pow_right (by decide : 0 < 2)
      (show extra (hrBits 2 l) (sideLength l) ≤ Nat.log 2 u by unfold x digits at small; omega)).trans ?_
    exact Nat.pow_log_le_self _ (ne_of_gt (lt_of_lt_of_le (by positivity) large))
  have size : 16 * hrQ 2 l ≤ loss d u := by
    change _ ≤ 524288*d*x*digits x
    unfold l at q ⊢
    linarith only [q]
  exact ⟨big,size,room⟩

/-- The slack u is n−k. For each degree d, the size, threshold and
negation count cannot all be small. -/
theorem slack_bound (d : ℕ) (pos : 0 < d) :
    ∃ N : ℕ, ∀ n k s b : ℕ, N ≤ n-k → loss d (n-k) ≤ k →
      s ≤ (n-k)^d → solves n k s b → (n-k)^2 < (loss d (n-k))^2 * 2^b := by
  obtain ⟨N,ready⟩ := parameters d pos
  refine ⟨N,?_⟩
  intro n k s b large roles budget solve
  let l := d * digits (n-k)
  obtain ⟨big,size,room⟩ := ready (n-k) large
  have fits : 7 * hrQ 2 l ≤ k := (Nat.mul_le_mul_right _ (by decide : 7 ≤ 16)).trans (size.trans roles)
  rcases trade solve big fits room with h|h
  · exact False.elim ((polynomial_size pos budget).not_ge h)
  apply h.trans_le
  have bound := Nat.pow_le_pow_left size 2
  rw [mul_pow] at bound
  exact Nat.mul_le_mul_right _ bound

theorem loss_mono (d : ℕ) : Monotone (loss d) := by
  have h : Monotone digits := fun _ _ e => Nat.add_le_add_right (Nat.log_mono_right e) _
  exact fun _ _ e => Nat.mul_le_mul (Nat.mul_le_mul_left _ (h e)) (h (h e))

theorem loss_small (d : ℕ) : ∃ N : ℕ, ∀ x ≥ N, loss d x ≤ x := by
  obtain ⟨N,sq⟩ := square_limit (2*524288*d)
  refine ⟨N,fun x hx => le_trans ?_ (sq x hx)⟩
  have h : digits (digits x) ≤ 2*digits x := by
    have a := Nat.log_le_self 2 (digits x)
    have b := digits_pos x
    change Nat.log 2 (digits x) + 2 ≤ _
    omega
  exact (Nat.mul_le_mul_left _ h).trans_eq (by ring)


theorem half_bound (d : ℕ) :
    ∃ N : ℕ, ∀ n s b : ℕ, N ≤ n → s ≤ n^d → solves n ((n+1)/2) s b →
      n^2 < (3*loss (2*d+1) n)^2 * 2^b := by
  let e := 2*d+1
  obtain ⟨L,h⟩ := slack_bound e (by unfold e; omega)
  obtain ⟨M,small⟩ := loss_small e
  refine ⟨2*(L+M+3),?_⟩
  intro n s b hn hs solve
  let k := (n+1)/2
  let u := n-k
  have lo : L+M+3 ≤ u := by unfold u k; omega
  have few : loss e u ≤ k := (small u (by omega)).trans (by unfold u k; omega)
  have le : n ≤ 3*u := by unfold u k; omega
  have budget : s ≤ u^e := by
    have sz : n ≤ u^2 := by nlinarith
    refine hs.trans ((Nat.pow_le_pow_left sz _).trans ?_)
    rw [← pow_mul]
    exact Nat.pow_le_pow_right (by omega) (Nat.le_succ _)
  have hit : u^2 < (loss e u)^2 * 2^b := h n k s b (by exact show L ≤ u by omega) few budget solve
  have lim : loss e u ≤ loss e n := loss_mono e (Nat.sub_le ..)
  calc
    _ ≤ (3*u)^2 := Nat.pow_le_pow_left le _
    _ = 9*u^2 := by ring
    _ < 9*((loss e u)^2*2^b) := Nat.mul_lt_mul_of_pos_left hit (by decide)
    _ ≤ 9*((loss e n)^2*2^b) := by gcongr
    _ = _ := by unfold e; ring

/-- With log the floor binary logarithm, this is
2 log n − 2 log log n − 2 log log log n − O_d(1) negations. -/
theorem half_negations (d : ℕ) :
    ∃ C N : ℕ, ∀ n s b : ℕ, N ≤ n → s ≤ n^d → solves n ((n+1)/2) s b →
      2 * Nat.log 2 n < b + 2*digits (digits n) + 2*digits (digits (digits n)) + C := by
  obtain ⟨N,h⟩ := half_bound d
  let c := 3*524288*(2*d+1)
  refine ⟨2*digits c,N+1,?_⟩
  intro n s b hn hs solve
  have cost := h n s b (by omega) hs solve
  have up : 3*loss (2*d+1) n ≤
      2^(digits c + digits (digits n) + digits (digits (digits n))) := by
    rw [pow_add,pow_add]
    rw [show 3*loss (2*d+1) n = c*digits n*digits (digits n) from by unfold loss c; ring]
    exact Nat.mul_le_mul (Nat.mul_le_mul (digits_limit c).le (digits_limit _).le) (digits_limit _).le
  have bound := (Nat.pow_le_pow_left (Nat.pow_log_le_self 2 (by omega : n ≠ 0)) 2).trans_lt
    (cost.trans_le (Nat.mul_le_mul_right _ (Nat.pow_le_pow_left up 2)))
  rw [← pow_mul,← pow_mul,← pow_add] at bound
  have r := (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mp bound
  omega

end Knowing.Packing
