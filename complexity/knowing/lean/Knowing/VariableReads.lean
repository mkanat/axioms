import Knowing.CheapCollision

/-! # Reading different sets of cells on different messages -/

noncomputable section
namespace Knowing.Encoder
open Finset
open scoped Classical

open Blocks Hash SparseParity
open scoped symmDiff

variable {n s L : ℕ} {v : Board n} {M : Bits n → Word → Bool}
  {p : Bits n → Word → ℝ} {e : Bits n → ℝ}

def prices (p : Bits n → Word → ℝ) (a : Word) := avg fun x => p x a

theorem price_wt (p : Bits n → Word → ℝ) (U : Finset Word) :
    avg (fun x => wt (p x) U) = wt (prices p) U := avg_sum U p

/-- Two different messages need a costly conflict. A and B may split the changed
cells in *any* way. Each side pays only for cells read on its own input. -/
structure Conflicts (v : Board n) (M : Bits n → Word → Bool)
    (p : Bits n → Word → ℝ) (e : Bits n → ℝ) : Prop where
  localBit : ∀ x y a, (∀ i, a ∈ v i → (i ∈ x ↔ i ∈ y)) → M x a = M y a
  nn : ∀ x a, 0 ≤ p x a
  err : ∀ x, 0 ≤ e x
  split : ∀ x y, x ≠ y → ∀ A B : Finset Word,
    (∀ a, M x a ≠ M y a → a ∈ A ∪ B) →
    1/4 ≤ (e x + wt (p x) A) + (e y + wt (p y) B)

theorem Conflicts.nonneg (h : Conflicts v M p e) : ∀ a, 0 ≤ prices p a :=
  fun a => div_nonneg (sum_nonneg fun x _ => h.nn x a) (by positivity)

def bill (v : Board n) (E U : Finset Word) (S : Bits n) :=
  E ∪ S.biUnion (fun i => v i \ U)

theorem bill_price (R : Bits n) (E U : Finset Word) (pos : ∀ a, 0 ≤ prices p a)
    (light : wt (prices p) E ≤ 1/64)
    (tail : ∀ i ∈ R, (s:ℝ)*wt (prices p) (v i \ U) ≤ 1/32)
    (S : ↥(R.powersetCard s)) : wt (prices p) (bill v E U S.val) ≤ 3/64 := by
  obtain ⟨sub,eq⟩ := mem_powersetCard.mp S.property
  refine (wt_union pos _ _).trans ((add_le_add light (wt_cover pos _ _)).trans ?_)
  have hi := sum_le_sum (s:=S.val) (fun i hi => tail i (sub hi))
  rw [← mul_sum,sum_const,nsmul_eq_mul,eq] at hi
  by_cases hs : s = 0
  · rw [card_eq_zero.mp (eq.trans hs),sum_empty]
    norm_num
  have := le_of_mul_le_mul_left hi (Nat.cast_pos.mpr (Nat.pos_of_ne_zero hs))
  linarith

theorem bill_cover (h : Conflicts v M p e) (C E U : Finset Word) (z S T : Bits n)
    (cover : ∀ i ∈ S ∪ T, v i ∩ U ⊆ C ∪ E)
    (same : ∀ a ∈ C, M (z ∆ S) a = M (z ∆ T) a) :
    ∀ a, M (z ∆ S) a ≠ M (z ∆ T) a → a ∈ bill v E U S ∪ bill v E U T := by
  intro a ne
  by_contra no
  apply ne
  apply h.localBit
  intro i hi
  have off : i ∉ S ∪ T := by
    intro m
    by_cases u : a ∈ U
    · have he := (mem_union.mp (cover i m (mem_inter.mpr ⟨hi,u⟩))).resolve_left (fun ha =>
        ne (same a ha))
      exact no (mem_union.mpr (.inl (mem_union.mpr (.inl he))))
    have inside (A : Bits n) (ha : i ∈ A) : a ∈ bill v E U A :=
      mem_union.mpr (.inr (mem_biUnion.mpr ⟨i,ha,mem_sdiff.mpr ⟨hi,u⟩⟩))
    exact no (mem_union.mpr ((mem_union.mp m).imp (inside S) (inside T)))
  simp only [mem_union,not_or] at off
  simp [mem_symmDiff,off.1,off.2]

theorem variable_collision (h : Conflicts v M p e) (smallErr : avg e ≤ 1/64)
    (R : Bits n) (C E U : Finset Word) (hl : 0 < L) (hs : 0 < s) (small : s ≤ 2^L)
    (many : 2^(6*L) ≤ R.card) (few : C.card ≤ 3*(s*L))
    (cover : ∀ i ∈ R, v i ∩ U ⊆ C ∪ E)
    (light : wt (prices p) E ≤ 1/64)
    (tail : ∀ i ∈ R, (s:ℝ)*wt (prices p) (v i \ U) ≤ 1/32) : False := by
  let F := ↥(R.powersetCard s)
  let c := fun (z : Bits n) (S : F) => e (z ∆ S.val) + wt (p (z ∆ S.val)) (bill v E U S.val)
  let f := fun (z : Bits n) (S : F) (a : ↥C) => M (z ∆ S.val) a.val
  have pos (z S) : 0 ≤ c z S :=
    add_nonneg (h.err _) (sum_nonneg fun _ _ => h.nn _ _)
  have low (S : F) : avg (fun z => c z S) ≤ 1/16 := by
    refine (avg_flip S.val (fun x => e x + wt (p x) (bill v E U S.val))).trans_le ?_
    rw [avg_add,price_wt]
    linarith [bill_price R E U h.nonneg light tail S]
  have count : 2*Fintype.card (↥C → Bool) < Fintype.card F := by
    unfold F
    rw [Fintype.card_fun,Fintype.card_bool,Fintype.card_coe,Fintype.card_coe,
      card_powersetCard,mul_comm,← pow_succ]
    have : 0 < s*L := mul_pos hs hl
    exact (Nat.pow_le_pow_right (by decide) (by omega : C.card+1 ≤ 4*(s*L))).trans_lt
      (spare_messages hl hs small many)
  obtain ⟨z,S,T,ne,eq,cheap⟩ := cheap_collision c f pos low count
  have dif : z ∆ S.val ≠ z ∆ T.val := by
    intro he
    apply ne
    apply Subtype.ext
    simpa only [symmDiff_symmDiff_cancel_left] using congrArg (z ∆ ·) he
  have sub := union_subset (mem_powersetCard.mp S.property).1 (mem_powersetCard.mp T.property).1
  exact cheap.not_ge (h.split _ _ dif _ _ (bill_cover h C E U z S.val T.val
    (fun i hi => cover i (sub hi)) (fun a ha => congrFun eq ⟨a,ha⟩)))


theorem variable_lower {b r : ℕ} {q K : ℝ} (h : Conflicts v M p e) (smallErr : avg e ≤ 1/64)
    (hb : 0 < b) (hr : 0 < r) (size : 2^(8*(b*r)) ≤ n) (pq : 0 < q) (pk : 0 < K)
    (ins : wires v ≤ q*n) (outs : avg (fun x => wt (p x) (sites v)) ≤ K)
    (prod : 2^20*q*K ≤ (2:ℝ)^b*r^2*(b*r)) :
    (r:ℝ)^2 < 64*q ∧ (r:ℝ) < 512*K := by
  rw [price_wt] at outs
  have b2 : 2 ≤ 2^b := (pow_one (2:ℕ)) ▸ Nat.pow_le_pow_right (by decide : 0 < 2) hb
  have hn := lt_of_lt_of_le (by positivity) size
  obtain ⟨s,H,U,w⟩ := window_exists b2 hr (mul_pos hb hr) hn pq pk h.nonneg ins outs
    (by push_cast; exact prod)
  by_contra! low
  obtain ⟨R,C,E,many,few,cover,light,tail⟩ := w.restrict h.nonneg b2 hr
    (Nat.le_mul_of_pos_left _ hb) (pow_mul 2 b r).symm.le size
    (by norm_num : (0:ℝ) ≤ 1/64) (by
      by_cases small : 64*q ≤ (r:ℝ)^2
      · exact Or.inl small
      right
      linarith [low (lt_of_not_ge small)])
  exact variable_collision h smallErr R C E U (mul_pos hb hr) w.positive
    (w.small.trans (pow_mul 2 b r).symm.le) many few cover light tail

end Knowing.Encoder
