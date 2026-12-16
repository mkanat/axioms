import Knowing.CertifiedLists
import Knowing.RestrictionCost
import Knowing.CertificateRows

/-!
# Certifying proposed sets of prefixes

We ask the list service only for positive counts. Consequently
every question it is required to address on an empty search space
is itself empty. The zero-count candidate is supplied directly.
-/

noncomputable section
namespace Knowing.Fast
open Blocks Hash Finset Batch Knowing.Shrink
open scoped Classical

variable {I : Type} {e : I → Word} {k a : I → ℕ} {t : ∀ i, Bits (k i)}
  {cert : Bool} {v : ∀ i, Bits (k i) → Bool}

theorem Point.propose (ev : Point e v) (comp : CertifiedLists cert)
    (ha : E e a) (hk : E e k) (ht : E e t) :
    Can cert e (fun i => ¬feasible (v i)) (A:=fun i => Groups (k i))
      (fun i L => (Shrink.active (solutions (v i)) (t i)).card = a i →
        Shrink.active (solutions (v i)) (t i) ∈ L) := by
  let U := fun i => StringOf (a i) (k i)
  have rows := (ha.up U).decode (hk.up U) (inner e U)
  have good := rows.forall_mem (p:=fun x b => b ∈ solutions (v x.1))
    ((((ev.up U).over _).eval (item _ _)).test.iff fun _ => mem_solutions.symm)
  have proj := rows.active (ht.up U)
  let set := fun i (w : U i) => Shrink.active (Shrink.decode w) (t i)
  let check := fun i (w : U i) => decide (((∀ b ∈ Shrink.decode w, b ∈ solutions (v i)) ∧
    (set i w).card = a i) ∧ 0 < a i)
  let read := fun i (w : U i) => Shrink.proposed (a i) (set i w)
  have test := (good.and (proj.card.eq (ha.up U))).and ((fixed 0).lt (ha.up U))
  have run := comp (coordinates ha hk) (coordinates ha hk) check read
    test.decide ((ha.up U).proposed (hk.up U) proj)
  have spec (i : I) (z : U i) (pos : 0 < a i) :
      (∃ w, check i w = true ∧ read i w = z) ↔ Project (solutions (v i)) (t i) (a i) z := by
    rw [project_witness]
    simp only [check,decide_eq_true_eq,pos,and_true]
    constructor
    · rintro ⟨w,⟨all,eq⟩,rfl⟩
      exact ⟨w,fun _ h => all _ h,eq,dite_eq_left eq⟩
    rintro ⟨w,all,eq,rfl⟩
    exact ⟨w,⟨fun _ h => all h,eq⟩,dite_eq_left eq⟩
  let D := fun i => Finset (U i)
  let out := fun i (L : D i) => insert (∅ : Prefixes (k i)) (L.image Shrink.decode)
  have time : Point e out := by
    let L := fun x : Sigma D => x.2
    have body := (inner e D).image (f:=fun _ => Shrink.decode)
      (((ha.up D).over L).decode ((hk.up D).over L) (item _ _))
    exact body.insert empty
  have dead (i) (no : ¬feasible (v i)) : ¬∃ w, check i w = true := by
    rintro ⟨w,h⟩
    obtain ⟨⟨ok,_⟩,pos⟩ := of_decide_eq_true h
    have j : Fin (a i) := ⟨0,pos⟩
    exact no ⟨_,mem_solutions.mp (ok _ (mem_image_of_mem _ (mem_univ j)))⟩
  refine (run.weaken dead (fun _ _ h => h)).map time ?_
  intro i L ok h
  rcases Nat.eq_zero_or_pos (a i) with zero|pos
  · exact mem_insert.mpr (.inl (card_eq_zero.mp (h.trans zero)))
  exact mem_insert.mpr (.inr (mem_image.mpr
    ⟨_,ok _ (fun z => (spec i z pos).trans (Shrink.unique _ _ h z)),decoded _ h⟩))

end Knowing.Fast
