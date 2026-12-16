import Knowing.Masks

/-!
# Keeping a list of possible answers without knowing the weights

Each parity question is encoded as the set of positions it reads.
The filtering test is feasibility of a finite system of strict linear
inequalities. Only the feature map occurs in the filter.
-/

noncomputable section
namespace Knowing.Batch
open Finset Matrix
open scoped Classical

variable {I D : Type} [Fintype I] [Fintype D]

def bits (k : ℕ) := Nat.clog 2 (k^2 + 1)

theorem cost (k : ℕ) :
    k^2 < Fintype.card (Masks (bits k)) ∧ Fintype.card (Masks (bits k)) ≤ 2*(k^2+1) := by
  simp only [Masks,Fintype.card_fun,Fintype.card_fin,Fintype.card_bool]
  refine ⟨Nat.le_pow_clog (by decide) _,?_⟩
  by_cases e : bits k = 0
  · rw [e,pow_zero]; omega
  have pos : 1 < k^2+1 := by
    by_contra! le
    have : k^2+1=1 := by omega
    exact e (by simp [bits,this])
  have lt := Nat.pow_pred_clog_lt_self 2 pos
  change 2^(bits k).pred < _ at lt
  have plus : (bits k).pred + 1 = bits k := Nat.succ_pred_eq_of_ne_zero e
  have eq : 2^bits k = 2^(bits k).pred * 2 := by rw [← pow_succ,plus]
  omega

def key (C : Finset (Finset I)) : I → Masks (bits C.card) :=
  Classical.choose (compress C (cost C.card).1)

def label (C : Finset (Finset I)) (a : Finset I) := ∑ i ∈ a, key C i

theorem injective (C : Finset (Finset I)) : Set.InjOn (label C) ↑C :=
  Classical.choose_spec (compress C (cost C.card).1)

def parity (a : Finset I) (q : I → Bool) := ∑ i ∈ a, q i

def mask (C : Finset (Finset I)) (t : Finset I) (x : Masks (bits C.card)) (i : I) :=
  if i ∈ t then x ⬝ᵥ key C i else 0

theorem mask_read (C : Finset (Finset I)) (t a : Finset I) (x : Masks (bits C.card)) :
    parity a (mask C t x) = x ⬝ᵥ label C (a ∩ t) := by
  unfold parity mask label
  rw [← sum_filter,filter_mem_eq_inter,dotProduct_sum]

abbrev Map (I D : Type) := (I → Bool) → D → ℝ

def filter (U : Map I D) (t : Finset I) (C : Finset (Finset I)) :=
  C.filter (fun a => Fits (fun x => U (mask C t x)) (fun x => x ⬝ᵥ label C a))

theorem keeps (U : Map I D) {a : Finset I} (ok : Fits U (parity a))
    {t : Finset I} {C : Finset (Finset I)} (mem : a ∩ t ∈ C) :
    a ∩ t ∈ filter U t C := by
  obtain ⟨w,hw⟩ := ok
  refine mem_filter.mpr ⟨mem,w,fun x => ?_⟩
  have h := hw (mask C t x)
  rw [mask_read] at h
  exact h

theorem width (U : Map I D) (t : Finset I) (C : Finset (Finset I)) :
    (filter U t C).card ≤ Fintype.card D ^ 2 := by
  let S := filter U t C
  have sub (y : S) : y.val ∈ C := (mem_filter.mp y.property).1
  have inj : Function.Injective (fun a : S => label C a.val) :=
    fun a b e => Subtype.ext (injective C (sub a) (sub b) e)
  have h := columns _ (orthogonal inj) (fun x => U (mask C t x))
    (fun y : S => (mem_filter.mp y.property).2)
  simpa [S] using h

def children (i : I) (C : Finset (Finset I)) := C ∪ C.image (insert i)

omit [Fintype I] in
theorem double (i : I) (C : Finset (Finset I)) : (children i C).card ≤ 2*C.card := by
  rw [two_mul]
  exact (card_union_le ..).trans (Nat.add_le_add_left card_image_le _)

def build (U : Map I D) : List I → Finset (Finset I)
  | [] => {∅}
  | i :: l => filter U (insert i l.toFinset) (children i (build U l))

theorem at_most (U : Map I D) (l : List I) : (build U l).card ≤ Fintype.card D ^ 2 + 1 := by
  cases l with
  | nil => simp [build]
  | cons i l => exact (width _ _ _).trans (Nat.le_succ _)

theorem survives (U : Map I D) {a : Finset I} (ok : Fits U (parity a)) (l : List I) :
    a ∩ l.toFinset ∈ build U l := by
  induction l with
  | nil => simp [build]
  | cons i l ih =>
    rw [List.toFinset_cons,build]
    apply keeps _ ok
    by_cases h : i ∈ a
    · have e : a ∩ insert i l.toFinset = insert i (a ∩ l.toFinset) := by
        ext j
        by_cases v : j = i <;> simp [v,h]
      rw [e]
      exact mem_union.mpr (.inr (mem_image_of_mem _ ih))
    have e : a ∩ insert i l.toFinset = a ∩ l.toFinset := by
      ext j
      by_cases v : j = i <;> simp [v,h]
    rw [e]
    exact mem_union.mpr (.inl ih)

def candidates (U : Map I D) : Finset (Finset I) := build U univ.toList

theorem shortlist (U : Map I D) :
    (candidates U).card ≤ Fintype.card D ^ 2 + 1 ∧
      ∀ a, Fits U (parity a) → a ∈ candidates U := by
  refine ⟨at_most _ _,fun a w => ?_⟩
  simpa [candidates] using survives _ w univ.toList

end Knowing.Batch
