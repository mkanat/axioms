import Knowing.Layers

/-!
# Counting successful adaptive computations

On a hit the machine sees the cell and can remember it for free.
On a miss it may probe the cell again. We do not charge a miss
against the number of remaining choices for the cell. This is an
upper bound, even if different misses convey correlated information.
-/

noncomputable section
namespace Knowing.Layers
open Finset
open scoped Classical

variable {H I X G : Type} {S : I → Type} [∀ i, Fintype (S i)]

def successes (accept : G → Finset H) (f : World H S → G) (pool : Finset (World H S)) :=
  pool.filter fun w => w.1 ∈ accept (f w)

inductive Computes (T : Table H I X S) (r : ℝ) :
    ℕ → (World H S → G) → Prop
  | output (q g) : Computes T r q (fun _ => g)
  | probe {q : ℕ} (i : I)
      (reveal : Finset X) (miss : Bool)
      (covers : ∀ w, T.value w i ∈ reveal ∨ miss = true)
      (rate : (reveal.card:ℝ) + (if miss then Fintype.card (S i) else 0 : ℝ) ≤
        r * Fintype.card (S i))
      (read : X → World H S → G) (skip : World H S → G)
      (hits : ∀ x ∈ reveal, Computes T r q (read x))
      (other : Computes T r q skip) :
      Computes T r (q+1) (fun w => if T.value w i ∈ reveal then read (T.value w i) w else skip w)

variable {T : Table H I X S} {r : ℝ}

theorem combine {P : Type} [DecidableEq P] (s : Finset X) (parts : X → Finset P) {b : ℝ}
    (per : ∀ x ∈ s, ((parts x).card:ℝ) ≤ b) :
    ((s.biUnion parts).card:ℝ) ≤ s.card*b := by
  refine ((Nat.cast_le.mpr card_biUnion_le).trans ?_)
  rw [Nat.cast_sum]
  simpa only [sum_const,nsmul_eq_mul] using sum_le_sum per

theorem Computes.bound {v : Finset I} {q : ℕ} {f : World H S → G}
    (run : Computes T r q f) (hr : 1 ≤ r)
    (accept : G → Finset H) {b : ℝ} (pos : 0 ≤ b)
    (size : ∀ g, ((accept g).card:ℝ) ≤ b)
    (c : Finset (World H S)) (seen : Known T v c) :
    ((successes accept f c).card : ℝ) ≤ b * r^q * capacity v S := by
  have rr : 0 ≤ r := le_trans zero_le_one hr
  induction run generalizing v c with
  | output q g =>
    exact (seen.leaf (accept g)).trans
      (mul_le_mul_of_nonneg_right ((size g).trans (le_mul_of_one_le_right pos
        (one_le_pow₀ hr))) (capacity_nonneg v))
  | @probe q i reveal miss covers rate read skip _ _ yes no =>
    by_cases fresh : i ∈ v
    swap
    · have monotone : b * r^q * capacity v S ≤ b * r^(q+1) * capacity v S :=
        mul_le_mul_of_nonneg_right (mul_le_mul_of_nonneg_left
          (pow_le_pow_right₀ hr (Nat.le_succ _)) pos) (capacity_nonneg _)
      refine le_trans ?_ monotone
      by_cases ne : c.Nonempty
      swap
      · rw [Finset.not_nonempty_iff_eq_empty.mp ne]
        simp only [successes,filter_empty,card_empty,Nat.cast_zero]
        exact mul_nonneg (by positivity) (capacity_nonneg _)
      obtain ⟨w,hw⟩ := ne
      by_cases hit : T.value w i ∈ reveal
      · refine le_trans (Nat.cast_le.mpr (card_le_card ?_)) (yes _ hit c seen)
        intro z hz
        obtain ⟨mem,ok⟩ := mem_filter.mp hz
        dsimp only at ok
        rw [seen z mem w hw i fresh,ite_eq_left hit] at ok
        exact mem_filter.mpr ⟨mem,ok⟩
      refine le_trans (Nat.cast_le.mpr (card_le_card ?_)) (no c seen)
      intro z hz
      obtain ⟨mem,ok⟩ := mem_filter.mp hz
      dsimp only at ok
      rw [seen z mem w hw i fresh,ite_eq_right hit] at ok
      exact mem_filter.mpr ⟨mem,ok⟩
    let pieces := fun x => successes accept (read x) (c.filter (fun w => T.value w i = x))
    let rest := if miss then successes accept skip c else ∅
    have union : successes accept (fun w => if T.value w i ∈ reveal then
        read (T.value w i) w else skip w) c ⊆ (reveal.biUnion pieces) ∪ rest := by
      intro w hw
      obtain ⟨mem,h⟩ := mem_filter.mp hw
      dsimp only at h
      by_cases hit : T.value w i ∈ reveal
      · rw [ite_eq_left hit] at h
        exact mem_union_left _ (mem_biUnion.mpr ⟨_,hit,mem_filter.mpr ⟨mem_filter.mpr ⟨mem,rfl⟩,h⟩⟩)
      rw [ite_eq_right hit] at h
      have on := (covers w).resolve_left hit
      exact mem_union_right _ (by simpa [rest,on,successes] using And.intro mem h)
    have all := combine reveal pieces (b:=b*r^q*capacity (v.erase i) S)
      (fun x hx => yes x hx _ (seen.seen i x))
    have last : (rest.card:ℝ) ≤ (if miss then Fintype.card (S i) else 0 : ℝ) *
        (b*r^q*capacity (v.erase i) S) := by
      cases miss with
      | false => simp [rest]
      | true =>
        simp only [rest,ite_true]
        rw [mul_left_comm,remove fresh]
        exact no c seen
    have le := (Nat.cast_le (α:=ℝ)).mpr ((card_le_card union).trans (card_union_le _ _))
    rw [Nat.cast_add] at le
    refine le.trans ((add_le_add all last).trans ?_)
    rw [← add_mul]
    refine (mul_le_mul_of_nonneg_right rate (mul_nonneg (by positivity) (capacity_nonneg _))).trans ?_
    rw [pow_succ,← remove (S:=S) fresh]
    exact le_of_eq (by ring)

theorem Computes.total [Fintype H] [Fintype I] {q : ℕ} {f : World H S → G}
    (run : Computes T r q f) (hr : 1 ≤ r)
    (accept : G → Finset H) {b : ℝ} (pos : 0 ≤ b)
    (size : ∀ g, ((accept g).card:ℝ) ≤ b) :
    ((successes accept f univ).card:ℝ) ≤ b * r^q * Fintype.card (∀ i, S i) := by
  have h := run.bound hr accept pos size (v:=univ) univ (fun _ _ _ _ i bad => False.elim (bad (mem_univ i)))
  simpa only [capacity,Fintype.card_pi,Nat.cast_prod] using h

omit [∀ i, Fintype (S i)] in
theorem mem_successes (accept : G → Finset H) (f : World H S → G)
    (pool : Finset (World H S)) (w) :
    w ∈ successes accept f pool ↔ w ∈ pool ∧ w.1 ∈ accept (f w) := mem_filter

variable {q : ℕ} {i : I} {D : ℝ}

omit [∀ i, Fintype (S i)] in
theorem overhead {c : ℕ} (pos : 0 < D) (large : D ≤ c) :
    (c:ℝ)+1 ≤ (1+1/D) * c := by
  rw [add_mul,one_mul,one_div,inv_mul_eq_div]
  exact add_le_add_right ((one_le_div pos).mpr large) _

theorem Computes.lookup (pos : 0 < D) (large : D ≤ Fintype.card (S i))
    (answers : Finset X) (any : answers.Nonempty) (limit : answers.card ≤ Fintype.card (S i)+1)
    (all : ∀ w, T.value w i ∈ answers)
    (read : X → World H S → G)
    (steps : ∀ x ∈ answers, Computes T (1+1/D) q (read x)) :
    Computes T (1+1/D) (q+1) (fun w => read (T.value w i) w) := by
  obtain ⟨x,hx⟩ := any
  have p := Computes.probe i answers false (fun w => Or.inl (all w))
    (r:=1+1/D) (T:=T) (by
      simp only [Bool.false_eq_true,ite_false,add_zero]
      exact le_trans (by exact_mod_cast limit) (overhead pos large))
    read (read x) steps (steps x hx)
  simpa only [all,ite_true] using p

theorem Computes.pin (pos : 0 < D) (large : D ≤ Fintype.card (S i))
    (x : X) {yes no : World H S → G} (a : Computes T (1+1/D) q yes)
    (b : Computes T (1+1/D) q no) :
    Computes T (1+1/D) (q+1) (fun w => if T.value w i = x then yes w else no w) := by
  have t := Computes.probe i {x} true (fun _ => Or.inr rfl) (T:=T)
    (r:=1+1/D) (by
      simp only [card_singleton,Nat.cast_one,ite_true]
      rw [add_comm]
      exact overhead pos large) (fun _ => yes) no (fun _ _ => a) b
  simpa only [mem_singleton] using t

end Knowing.Layers
