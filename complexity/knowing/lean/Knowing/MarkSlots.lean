import Knowing.HitCount

/-! # Encoding a query by a position in the remaining table -/

noncomputable section
namespace Knowing.Capacity
open Finset
open scoped Classical

variable {I A : Type} {k j : ℕ} {S : Finset A} {T : Tree A} {v : Hit A}

def slot (U : Finset A) (a : A) : ℕ :=
  if m : a ∈ U then (Fintype.equivFin (↥U) ⟨a,m⟩).val else 0

def remaining (S : Finset A) (p : List A) := S \ p.toFinset

def number (S : Finset A) (v : Hit A) := slot (remaining S v.1) v.2

theorem slot_inj {U : Finset A} {a b : A} (ma : a ∈ U) (mb : b ∈ U)
    (eq : slot U a = slot U b) : a = b := by
  simp only [slot,dite_eq_left ma,dite_eq_left mb] at eq
  exact congrArg Subtype.val ((Fintype.equivFin (↥U)).injective (Fin.ext eq))

theorem Tree.rest (yes : T.next S j = some v) : v.2 ∈ remaining S v.1 := by
  obtain ⟨_,_,m,h⟩ := at_next yes
  exact mem_sdiff.mpr ⟨m,fun e => h (List.mem_toFinset.mp e)⟩

theorem Tree.length_bound (T : Tree A) (S : Finset A) : (T.path S).length ≤ S.card := by
  rw [← List.toFinset_card_of_nodup (T.fresh S)]
  exact card_le_card (fun a m => marked _ _ a (List.mem_toFinset.mp m))

theorem Tree.small_slot (yes : T.next S j = some v) (size : S.card ≤ k) :
    number S v < k-j := by
  have ok := rest yes
  have e : (remaining S v.1).card = S.card - j := by
    obtain ⟨ha,hb,_⟩ := at_next yes
    have sub : v.1.toFinset ⊆ S := by
      rw [ha]
      exact fun a h => marked _ _ a (List.mem_of_mem_take (List.mem_toFinset.mp h))
    have nd : v.1.Nodup := by rw [ha]; exact (T.fresh S).take
    rw [remaining,card_sdiff_of_subset sub,List.toFinset_card_of_nodup nd,hb]
  rw [number,slot,dite_eq_left ok]
  apply (Fin.isLt _).trans_le
  rw [Fintype.card_coe,e]
  exact Nat.sub_le_sub_right size _

theorem Tree.slot_equal {U : Tree A} {w : Hit A}
    (same : (T.path S).take j = (U.path S).take j)
    (f : T.next S j = some v) (g : U.next S j = some w)
    (num : number S v = number S w) : v = w := by
  have e := (at_next f).1.trans (same.trans (at_next g).1.symm)
  have m := rest f
  unfold number at num
  rw [e] at m num
  exact Prod.ext e (slot_inj m (rest g) num)

end Knowing.Capacity
