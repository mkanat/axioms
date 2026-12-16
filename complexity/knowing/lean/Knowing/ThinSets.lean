import Knowing.PatternCost
import Knowing.PowerTable
import Mathlib.Data.Finset.Sum

/-! # Printing the small subsets under a binomial bound -/

noncomputable section
namespace Knowing.Probes
open Blocks Fast Finset
open scoped Classical

open Patterns

theorem count_small {T : Type} (s : Finset T) (h : ℕ) :
    (small s h).card ≤ (s.card+h).choose h := by
  have size : ((s.disjSum (range h)).powersetCard h).card = (s.card+h).choose h := by simp
  rw [← size]
  apply card_le_card_of_injOn (fun z => z.disjSum (range (h - z.card)))
  · intro z hz
    obtain ⟨sub,le⟩ := mem_small.mp hz
    refine mem_powersetCard.mpr ⟨?_,by rw [card_disjSum,card_range,Nat.add_sub_of_le le]⟩
    rw [disjSum_subset,toLeft_disjSum,toRight_disjSum]
    exact ⟨sub,range_mono (Nat.sub_le _ _)⟩
  · exact fun _ _ _ _ e => (disjSum_inj.mp e).1

variable {I : Type} {e : I → Word} {T : I → Type} [∀ i, Code (T i)]
    {s : ∀ i, Finset (T i)} {k : I → ℕ}

theorem thin_sets (h : E e s) (steps : E e k)
    (size : Sized e (fun i => ((s i).card + k i).choose (k i))) :
    E e (fun i => small (s i) (k i)) := by
  let z := fun i j => small (s i) j
  let m := fun i => (s i).card * (2*(put (s i)).length+2)
  have cap : E e m := h.card.mul (((fixed 2).mul h.write.length).add (fixed 2))
  have bound := size.mul (((fixed 2).mul cap).add (fixed 2)).bound
  have cost (i : I) (j : ℕ) (le : j ≤ k i) :
      (put (z i j)).length ≤ ((s i).card+k i).choose (k i) * (2*m i+2) := by
    have sub : z i j ⊆ small (s i) (k i) := by
      intro u hu
      obtain ⟨a,b⟩ := mem_small.mp hu
      exact mem_small.mpr ⟨a,b.trans le⟩
    refine (set_length (m:=m i) ?_).trans (Nat.mul_le_mul_right _
      ((card_le_card sub).trans (count_small ..)))
    intro u hu
    have st := (mem_small.mp hu).1
    exact (set_length (fun _ h => key_le (st h))).trans
      (Nat.mul_le_mul_right _ (card_le_card st))
  let d := indexed e k
  let t := fun x : Σ i, Fin (k i) => z x.1 x.2.val
  have init : E e (fun i => z i 0) := (empty (T:=T) (e:=e)).one
  have step : E (given d t) (fun x => z x.1 (x.2.val+1)) := by
    have hs := (h.ix k).more t
    have current := state d t
    have more := current.biUnion (f:=fun x a => (s x.1).image (fun j => Insert.insert j a))
      ((hs.over t).image (f:=fun x j => Insert.insert j x.2.val)
        (((item (given d t) t).over _).insert (item _ _)))
    exact current.union more
  exact run z steps init step bound cost

end Knowing.Probes
