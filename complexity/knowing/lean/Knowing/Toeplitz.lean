import Knowing.TagBlocks
import CslibFrontier.Probability.BitString.ToeplitzHash
import Mathlib.Data.Nat.Log

/-!
# From arbitrary witnesses to unique witnesses without increasing their length

Use the Valiant–Vazirani lemma for a pairwise independent family, with
Toeplitz matrices. The same short list at each number of rows works for
every input description of the given length.
-/

noncomputable section
namespace Knowing.Isolation
open Finset Cslib.Probability Inversions.Votes
open scoped Classical

variable {q k s : ℕ} {X : Type}

abbrev Seed (q k : ℕ) := Tag (k+q-1) × Tag k
def keeps (a : Seed q k) (t : Tag q) := (toeplitzHash a t : Tag k) = 0
def picks (S : Finset (Tag q)) (a : Seed q k) := (S.filter (keeps a)).card = 1

theorem density {S : Finset (Tag q)} (ne : S.Nonempty) (scale : k = Nat.log 2 S.card + 2) :
    Fintype.card (Seed q k) ≤ 6 * (univ.filter (picks (k:=k) S)).card := by
  have lower := Nat.pow_log_le_self 2 ne.card_pos.ne'
  have upper := Nat.lt_pow_succ_log_self (b:=2) (by decide) S.card
  have card : Fintype.card (Tag k) = 2^k := by simp [Tag]
  have small : 2 * S.card ≤ Fintype.card (Tag k) := by
    rw [card,scale,show Nat.log 2 S.card + 2 = Nat.log 2 S.card + 1 + 1 from rfl,pow_succ]
    omega
  have large : Fintype.card (Tag k) ≤ 4 * S.card := by
    rw [card,scale,pow_add]
    omega
  have h := (Cslib.BitString.isPairwiseIndependentHash_toeplitzHash_bool (m:=k) (n:=q)
    ).three_sixteenths_le_dens_filter_card_filter_eq_one (S:=S) 0 large small
  rw [Finset.dens,le_div_iff₀ (by positivity)] at h
  have j : (3:ℚ≥0)*Fintype.card (Seed q k) ≤
      16*(univ.filter (picks (k:=k) S)).card := by
    have v := mul_le_mul_of_nonneg_left h (by norm_num : (0:ℚ≥0) ≤ 16)
    have eq : univ.filter (picks (k:=k) S) =
        univ.filter fun a : Seed q k => (S.filter fun x => (toeplitzHash a x : Tag k) = 0).card = 1 := by
      ext a
      simp only [mem_filter,picks]
      have same : S.filter (keeps a) = S.filter fun x => (toeplitzHash a x : Tag k) = 0 := by
        ext x
        simp [keeps]
      rw [same]
    rw [eq]
    calc
      _ = 16 * (3/16 * (Fintype.card (Seed q k) : ℚ≥0)) := by ring
      _ ≤ _ := v
  have i : 3*Fintype.card (Seed q k) ≤ 16*(univ.filter (picks (k:=k) S)).card := by
    exact_mod_cast j
  omega


private theorem fixed {Y : Type} [Fintype Y] [Nonempty Y] [Fintype X] (win : X → Y → Prop)
    (often : ∀ x, Fintype.card Y ≤ 6 * (univ.filter (win x)).card)
    (size : Fintype.card X < 2^s) :
    ∃ a : Finset Y, a.card ≤ 6*s ∧ ∀ x, ∃ y ∈ a, win x y := by
  have advance (U : Finset X) :
      ∃ y, 6 * (U.filter fun x => ¬win x y).card ≤ 5 * U.card := by
    have each (x : X) : 6 * (univ.filter fun y => ¬win x y).card ≤ 5 * Fintype.card Y := by
      have part := card_filter_add_card_filter_not (s:=univ) (win x)
      rw [card_univ] at part
      have := often x
      omega
    by_contra! bad
    have hi := sum_lt_sum_of_nonempty univ_nonempty fun y _ => bad y
    have lo := sum_le_sum (s:=U) fun x _ => each x
    have flip : (∑ y, (U.filter fun x => ¬win x y).card) =
        ∑ x ∈ U, (univ.filter fun y => ¬win x y).card := by
      simp_rw [card_filter]
      exact sum_comm
    rw [sum_const,card_univ,nsmul_eq_mul,Nat.cast_id,← mul_sum,flip] at hi
    rw [sum_const,nsmul_eq_mul,Nat.cast_id,← mul_sum] at lo
    exact (hi.trans_le lo).not_ge (le_of_eq (by ring))
  let left := fun a : Finset Y => univ.filter fun x => ∀ y ∈ a, ¬win x y
  have step (n : ℕ) : ∃ a : Finset Y, a.card ≤ n ∧
      6^n * (left a).card ≤ 5^n * Fintype.card X := by
    induction n with
    | zero => exact ⟨∅,by simp,by simp [left]⟩
    | succ n ih =>
      obtain ⟨a,ca,le⟩ := ih
      obtain ⟨y,best⟩ := advance (left a)
      have sub : left (insert y a) ⊆ (left a).filter fun x => ¬win x y := by
        intro x hx
        have no := (mem_filter.mp hx).2
        exact mem_filter.mpr ⟨mem_filter.mpr ⟨mem_univ _,fun u hu =>
          no _ (mem_insert_of_mem hu)⟩,no y (mem_insert_self _ _)⟩
      refine ⟨insert y a,(card_insert_le ..).trans (by omega),?_⟩
      rw [pow_succ,pow_succ',mul_assoc,mul_assoc]
      refine (Nat.mul_le_mul_left (6^n) ((Nat.mul_le_mul_left 6 (card_le_card sub)).trans best)).trans ?_
      rw [mul_left_comm]
      exact Nat.mul_le_mul_left 5 le
  obtain ⟨a,ca,le⟩ := step (6*s)
  have zero : (left a).card = 0 := by
    have lt := le.trans_lt (shrink (q:=6) (by decide) size)
    by_contra ne
    exact lt.not_ge (Nat.le_mul_of_pos_right _ (Nat.pos_of_ne_zero ne))
  refine ⟨a,ca,?_⟩
  intro x
  by_contra! h
  have : x ∈ left a := mem_filter.mpr ⟨mem_univ _,h⟩
  simp [card_eq_zero.mp zero] at this

def solutions (P : X → Tag q → Prop) (x : X) := univ.filter (P x)
def rows (S : Finset (Tag q)) := Nat.log 2 S.card + 2

/-- A list of at most 6s Toeplitz maps at each of q+3 row counts. -/
theorem all_scales [Fintype X] (P : X → Tag q → Prop) (size : Fintype.card X < 2^s) :
    ∃ a : (k : Fin (q+3)) → Finset (Seed q k.val),
      (∀ k, (a k).card ≤ 6*s) ∧ ∀ x, (∃ t, P x t) →
        ∃ k, ∃ y ∈ a k, ∃! t, P x t ∧ keeps y t := by
  let S := solutions P
  let pool (k : Fin (q+3)) := {x : X // (S x).Nonempty ∧ rows (S x) = k.val}
  have each (k : Fin (q+3)) :
      ∃ a : Finset (Seed q k.val), a.card ≤ 6*s ∧
        ∀ x : pool k, ∃ y ∈ a, picks (S x.val) y := by
    refine fixed (fun x : pool k => picks (k:=k.val) (S x.val)) (fun x =>
      density x.property.1 x.property.2.symm) ?_
    exact lt_of_le_of_lt (Fintype.card_subtype_le _) size
  choose a count ok using each
  refine ⟨a,count,?_⟩
  rintro x ⟨t,pt⟩
  have bound : (S x).card ≤ 2^q := (card_le_univ _).trans_eq (by simp [Tag])
  have le := Nat.log_mono_right (b:=2) bound
  rw [Nat.log_pow (by decide)] at le
  let k : Fin (q+3) := ⟨rows (S x),by unfold rows; omega⟩
  obtain ⟨y,hy,one⟩ := ok k ⟨x,⟨t,mem_filter.mpr ⟨mem_univ _,pt⟩⟩,rfl⟩
  obtain ⟨z,eq⟩ := card_eq_one.mp one
  have iff (v : Tag q) : P x v ∧ keeps y v ↔ v = z := by
    have h := congrArg (fun c => v ∈ c) eq
    simpa [S,solutions] using h
  exact ⟨k,y,hy,z,(iff z).mpr rfl,fun v h => (iff v).mp h⟩


/-- Unrestricted satisfiability from the same list of single-slot tests on
every hashed source. Encoding a hash changes the source description and
leaves the witness length q unchanged. -/
theorem decide_all {Y R : Type} [Fintype X] [Fintype Y] [Fintype R]
    {d b r l : ℕ} (room : d ≤ b*r) (pos : 0 < r) (hd : 0 < d)
    (P : X → Tag q → Prop) (Q : Y → Tag q → Prop)
    (write : (k : Fin (q+3)) → X → Seed q k.val → Y)
    (spec : ∀ k x a t, Q (write k x a) t ↔ P x t ∧ keeps a t)
    (size : Fintype.card X < 2^s) (cap : Fintype.card Y * Fintype.card Y < 2^l)
    {F : Output d (b*2^r) (Fin b) Y (Tag q) R}
    (ok : Succeeds (chunks room pos) Q F) :
    ∃ (a : (k : Fin (q+3)) → Finset (Seed q k.val)) (fs : List (Signal Y)) (h : ℕ),
      (∀ k, (a k).card ≤ 6*s) ∧ fs.length ≤ steps (d*(b*2^r)) l ∧ h ≤ fs.length+1 ∧
      (∀ f ∈ fs, Probe (chunks room pos) F f) ∧
      ∀ x, (∃ t, P x t) ↔ ∃ k, ∃ z ∈ a k, votes fs (write k x z) < h := by
  obtain ⟨a,na,good⟩ := all_scales P size
  obtain ⟨fs,h,len,small,tests,yes,no⟩ := chunk_threshold room pos hd ok cap
  refine ⟨a,fs,h,na,len,small,tests,fun x => ⟨?_,?_⟩⟩
  · intro has
    obtain ⟨k,z,hz,unique⟩ := good x has
    exact ⟨k,z,hz,yes _ (by simpa only [spec] using unique)⟩
  · rintro ⟨k,z,_,low⟩
    by_contra! none
    exact low.not_ge (no _ (fun t e => none t ((spec k x z t).mp e).1))

end Knowing.Isolation
