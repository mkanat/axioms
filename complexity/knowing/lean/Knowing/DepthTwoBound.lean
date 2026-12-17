import Knowing.WireWindow

/-! # Separate lower bounds for the two layers -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity

variable {n s L B r : ℕ} {q K : ℝ} {p : Word → ℝ} {v : Board n} {H U : Finset Word}
  {M : Bits n → Word → Bool}

theorem Window.rows (w : Window v p B r L q K s H U)
    (pr : 0 < r) (pos : ∀ a, 0 ≤ p a) :
    ∃ R : Bits n, n ≤ 2*R.card ∧ (∀ i ∈ R, (s:ℝ)*wt p (v i \ U) ≤ 1/32) ∧
      (64*q ≤ (r:ℝ)^2 → ∀ i ∈ R, (v i ∩ (U \ H)).card ≤ r) := by
  have a : Usually univ 4 (fun i => (s:ℝ)*wt p (v i \ U) ≤ 1/32) := by
    apply by_budget _ (1/32) (by norm_num) _
      (fun i hi => hi)
    · rw [card_univ,Fintype.card_fin]
      push_cast
      linarith [w.tail]
    · exact fun i => mul_nonneg (by positivity) (sum_nonneg fun a _ => pos a)
  have b : Usually univ 4 (fun i => 64*q ≤ (r:ℝ)^2 → (v i ∩ (U \ H)).card ≤ r) := by
    by_cases small : 64*q ≤ (r:ℝ)^2
    · have rp := (Nat.cast_pos (α:=ℝ)).mpr pr
      apply by_budget (fun i => ((v i ∩ (U \ H)).card:ℝ)) r rp
        (fun _ => Nat.cast_nonneg _) (fun i hi _ => Nat.cast_le.mp hi)
      rw [card_univ,Fintype.card_fin]
      push_cast
      apply le_of_mul_le_mul_left _ rp
      nlinarith only [w.inputs,mul_le_mul_of_nonneg_right small (Nat.cast_nonneg (α:=ℝ) n),
        show 0 ≤ (r:ℝ)^2*n by positivity]
    simp [Usually,fails,small]
  obtain ⟨R,_,size,ok⟩ := two_costs a b
  rw [card_univ,Fintype.card_fin] at size
  exact ⟨R,size,fun i hi => (ok i hi).1,fun h i hi => (ok i hi).2 h⟩

/-- A counterexample to one layer bound produces sparse messages with few
core gates, a cheap exceptional set, and a small tail on each input. -/
theorem Window.restrict {ε : ℝ} (pos : ∀ a, 0 ≤ p a) (w : Window v p B r L q K s H U)
    (b : 2 ≤ B) (pr : 0 < r) (pl : r ≤ L) (base : B^r ≤ 2^L)
    (pn : 2^(8*L) ≤ n) (nn : 0 ≤ ε) (low : 64*q ≤ (r:ℝ)^2 ∨ 8*K ≤ (r:ℝ)*ε) :
    ∃ (R : Bits n) (C E : Finset Word), 2^(6*L) ≤ R.card ∧ C.card ≤ 3*(s*L) ∧
      (∀ i ∈ R, v i ∩ U ⊆ C ∪ E) ∧ wt p E ≤ ε ∧
      ∀ i ∈ R, (s:ℝ)*wt p (v i \ U) ≤ 1/32 := by
  obtain ⟨R,hR,light,sparse⟩ := w.rows pr pos
  have hl : 0 < L := by omega
  have large : 2^(6*L)*B^r ≤ R.card := by
    apply Nat.le_of_mul_le_mul_left _ (by decide : 0 < 2)
    refine le_trans (Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ base)) ?_
    rw [← pow_add,mul_comm,← pow_succ]
    exact (Nat.pow_le_pow_right (by decide) (by omega : 6*L+L+1 ≤ 8*L)).trans (pn.trans hR)
  have ps := w.positive
  have pb : 0 < B := by omega
  rcases low with h|h
  · let P := (R,U \ H)
    have rt : r ≤ s*L := pl.trans (Nat.le_mul_of_pos_left _ ps)
    have top : P.2.card ≤ s*L*B := (card_le_card sdiff_subset).trans w.top
    obtain ⟨⟨sub,_,cov⟩,nc,nr⟩ := save_rows v P (mul_pos ps hl) pb rt top large (sparse h)
    let D := thin v P (s*L)
    refine ⟨D.1,H ∪ D.2,∅,nr,?_,?_,by simpa [wt] using nn,?_⟩
    · have few : D.2.card ≤ 2*(s*L) := nc
      exact (card_union_le H D.2).trans (by have := w.core; omega)
    · intro i hi a ha
      rw [union_empty]
      by_cases m : a ∈ H
      · exact mem_union.mpr (.inl m)
      obtain ⟨x,y⟩ := mem_inter.mp ha
      exact mem_union.mpr (.inr (cov i hi (mem_inter.mpr ⟨x,mem_sdiff.mpr ⟨y,m⟩⟩)))
    · exact fun i hi => light i (sub hi)
  · have m := (Nat.le_mul_of_pos_right _ (pow_pos pb r)).trans large
    refine ⟨R,H,U \ H,m,by have := w.core; omega,?_,?_,light⟩
    · intro i _ a ha
      by_cases k : a ∈ H
      · exact mem_union.mpr (.inl k)
      exact mem_union.mpr (.inr (mem_sdiff.mpr ⟨(mem_inter.mp ha).2,k⟩))
    · apply le_of_mul_le_mul_left _ (Nat.cast_pos.mpr pr : (0:ℝ) < r)
      linarith [w.outputs]

theorem lower_in_window (far : Distant v M p) (w : Window v p B r L q K s H U)
    (b : 2 ≤ B) (pr : 0 < r) (pl : r ≤ L) (base : B^r ≤ 2^L)
    (pn : 2^(8*L) ≤ n) :
    (r:ℝ)^2 < 64*q ∧ (r:ℝ) < 64*K := by
  by_contra! low
  obtain ⟨R,C,E,many,few,cover,light,tail⟩ := w.restrict far.2.1 b pr pl base pn
    (by norm_num : (0:ℝ) ≤ 1/8) (by
      by_cases h : 64*q ≤ (r:ℝ)^2
      · exact Or.inl h
      right
      linarith [low (lt_of_not_ge h)])
  exact too_close far R C E U (pr.trans_le pl) w.positive (w.small.trans base)
    many few cover light tail

/-- Finite tradeoff for arbitrary Boolean middle gates. q and K may be averages. -/
theorem layers_lower {b : ℕ} (far : Distant v M p) (hb : 0 < b) (hr : 0 < r)
    (size : 2^(8*(b*r)) ≤ n) (pq : 0 < q) (pk : 0 < K)
    (ins : wires v ≤ q*n) (outs : wt p (sites v) ≤ K)
    (prod : 2^20*q*K ≤ (2:ℝ)^b*r^2*(b*r)) :
    (r:ℝ)^2 < 64*q ∧ (r:ℝ) < 64*K := by
  have b2 : 2 ≤ 2^b := (pow_one (2:ℕ)) ▸ Nat.pow_le_pow_right (by decide : 0 < 2) hb
  have hn := lt_of_lt_of_le (by positivity) size
  obtain ⟨_,_,_,w⟩ := window_exists b2 hr (mul_pos hb hr) hn pq pk far.2.1 ins outs
    (by push_cast; exact prod)
  exact lower_in_window far w b2 hr (Nat.le_mul_of_pos_left _ hb) (pow_mul 2 b r).symm.le size

end Knowing.Encoder
