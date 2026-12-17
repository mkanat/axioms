import Knowing.SpanningRows

/-! # Enough named probes exist, and each unresolved pair still halves -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

variable {V I : Type} [Fintype V] [Fintype I]

def singles (E : Finset (Pair V)) := univ \ E.biUnion Subtype.val

theorem singles_bound (E : Finset (Pair V)) :
    Fintype.card V ≤ (singles E).card + 2 * E.card := by
  have large : (E.biUnion Subtype.val).card ≤ 2 * E.card := by
    refine card_biUnion_le.trans ?_
    simp [show ∀ e : Pair V, e.val.card = 2 from fun e => e.property,mul_comm]
  rw [singles,card_sdiff_of_subset (subset_univ _),card_univ]
  omega

theorem singles_disjoint (E : Finset (Pair V)) (e : Pair V) (mem : e ∈ E) :
    Disjoint (singles E) e.val := by
  apply Finset.disjoint_left.mpr
  intro i hi h
  exact (mem_sdiff.mp hi).2 (mem_biUnion.mpr ⟨e,mem,h⟩)

theorem select_probes (U : V → I → F) (E : Finset (Pair V)) (a : ℕ)
    (room : Fintype.card I + a ≤ (singles E).card) :
    ∃ (B : Finset V) (s : Fin a → V), Guard U B s ∧
      B ⊆ singles E ∧ ∀ i, s i ∈ singles E := by
  obtain ⟨B,sub,h,small⟩ := small_control U (singles E)
  have supply : Fintype.card (Fin a) ≤ Fintype.card ↥(singles E \ B) := by
    rw [Fintype.card_coe,Fintype.card_fin,card_sdiff_of_subset sub]
    omega
  obtain ⟨f⟩ := Function.Embedding.nonempty_of_card_le supply
  let s : Fin a → V := fun i => f i
  have mem (i) : s i ∈ singles E := (mem_sdiff.mp (f i).property).1
  refine ⟨B,s,⟨?_,?_,?_⟩,sub,mem⟩
  · exact fun _ _ eq => f.injective (Subtype.ext eq)
  · exact fun i => (mem_sdiff.mp (f i).property).2
  exact fun c zero i => h c zero _ (mem i)

def protects (U : V → I → F) (E : Finset (Pair V)) : Prop :=
  (∀ c, predict U c = 0 → c = 0) ∧
  ∀ e ∈ E, ∀ c, predict U c ≠ flip e

theorem Clean.probe (U : V → I → F) (h : Clean U) (E : Finset (Pair V)) (a : ℕ)
    (room : Fintype.card I + a ≤ (singles E).card) :
    ∃ s : Fin a → V, Function.Injective s ∧ (∀ i, s i ∈ singles E) ∧
      ∀ J : Type, ∀ f : J ↪ Fin a, ∀ [Fintype J], protects (augmented U (s ∘ f)) E := by
  obtain ⟨B,s,g,sub,mem⟩ := select_probes U E a room
  refine ⟨s,g.separate,mem,?_⟩
  intro J f _
  have p : Guard U B (s ∘ f) :=
    ⟨g.separate.comp f.injective,fun i => g.outside (f i),fun c z i => g.enough c z (f i)⟩
  refine ⟨p.full h,?_⟩
  intro e he
  have away := singles_disjoint E e he
  exact p.apart h e (Disjoint.mono_left sub away)
    (fun i => Finset.disjoint_left.mp away (mem (f i)))

theorem three_probes (U : V → I → F) (h : Clean U) (E : Finset (Pair V))
    (short : E.card < 8) (room : Fintype.card I + 17 ≤ Fintype.card V) :
    ∃ s : Fin 3 → V, Function.Injective s ∧ (∀ i, s i ∈ singles E) ∧
      ∀ J : Type, ∀ f : J ↪ Fin 3, ∀ [Fintype J], protects (augmented U (s ∘ f)) E :=
  h.probe U E 3 (by have := singles_bound E; omega)

theorem protected_step (U : V → I → F) (E : Finset (Pair V))
    (h : protects U E) (b : I → F) :
    2^Fintype.card I * (fiber U b).card = 2^Fintype.card V ∧
    2 * ∑ x ∈ fiber U b, (E.filter fun e => dot (flip e) x = 0).card =
      (fiber U b).card * E.card := by
  refine ⟨count_of_full h.1 b,?_⟩
  simp only [card_filter]
  rw [sum_comm,mul_sum]
  calc
    _ = ∑ _e ∈ E, (fiber U b).card := by
      refine sum_congr rfl fun e he => ?_
      simpa only [card_filter] using half_of_apart b e (h.2 e he)
    _ = _ := by simp [mul_comm]

theorem protected_width (U : V → I → F) (E : Finset (Pair V))
    (h : protects U E) (b : I → F) (q : ℕ) :
    (fiber U b).card * (2^Fintype.card V - q * E.card) ≤
    ∑ x ∈ fiber U b, (2^Fintype.card V -
        2*q * (E.filter fun e => dot (flip e) x = 0).card) := by
  refine le_trans ?_ (clamp_split (fiber U b) (fun _ => 2^Fintype.card V)
    (fun x => 2*q * (E.filter fun e => dot (flip e) x = 0).card))
  simp only [sum_const,nsmul_eq_mul,Nat.cast_id,← mul_sum,Nat.mul_sub]
  rw [mul_comm 2 q,mul_assoc q 2,(protected_step U E h b).2,mul_left_comm q]

end Knowing.Unnamed
