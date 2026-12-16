import Knowing.HornTree
import Mathlib.Algebra.Ring.Nat
import Mathlib.Algebra.BigOperators.Group.Finset.Basic

/-! # The exact number of additional lines needed by the binary proof system -/

noncomputable section
namespace Knowing.Horn
open Finset BinaryProof
open scoped Classical

variable {S K T : Type} (a : K → S) (b : K → T) [Fintype T] (L : Layout T)
  (active : K → Prop) (p : T → K)

def sources := univ.image (a ∘ p)
theorem mem_sources {v : S} : v ∈ sources a p ↔ ∃ t, a (p t) = v := by
  simp [sources]

def missing := univ.filter (fun t => ¬active (p t))
def inputs : Finset (Line S K T) :=
  insert .stop (L.tree.branches.image Line.branch ∪
    ((sources a p).image Line.src ∪
    (univ.image (Line.rule ∘ p) ∪ univ.image (Line.key ∘ p))))

theorem inputs_cost (hp : ∀ t, b (p t) = t) :
    ∑ i ∈ inputs a L p, weight (loaded active) i =
      5 * Fintype.card T + 2 * (sources a p).card + (missing active p).card := by
  have inj : Function.Injective p := (show Function.LeftInverse b p from hp).injective
  unfold inputs
  rw [sum_insert (by simp [Function.comp_def]),
    sum_union (disjoint_left.mpr (by simp [Function.comp_def])),
    sum_union (disjoint_left.mpr (by simp [Function.comp_def])),
    sum_union (disjoint_left.mpr (by simp [Function.comp_def]))]
  rw [sum_image (by intro i _ j _ e; simpa using e),
      sum_image (by intro i _ j _ e; simpa using e),
      sum_image (by intro i _ j _ e; apply inj; simpa using e),
      sum_image (by intro i _ j _ e; apply inj; simpa using e)]
  have keq (t : T) :
      weight (loaded active) (Line.key (S:=S) (T:=T) (p t)) =
        (1:ℕ) + if ¬active (p t) then 1 else 0 := by
    by_cases h : active (p t) <;> simp [weight, loaded, h]
  simp only [Function.comp_apply, keq, sum_add_distrib, ← sum_filter]
  simp [weight, loaded]
  have size := L.size
  unfold missing
  omega

theorem bad_inputs (hp : ∀ t, b (p t) = t) :
    Inconsistent (holds a b L) (inputs a L p) := by
  apply contradiction
  · exact mem_insert_self ..
  · intro c hc
    simp [inputs, hc]
  intro t
  refine ⟨p t, hp t, ?_, ?_, ?_⟩
  · simp [inputs, sources]
  · simp [inputs]
  · simp [inputs]

theorem subset_inputs {U : Finset (Line S K T)} (h : Inconsistent (holds a b L) U)
    (hu : ∀ t, Line.src (a (p t)) ∈ U ∧ Line.key (p t) ∈ U ∧ Line.rule (p t) ∈ U) :
    inputs a L p ⊆ U := by
  apply insert_subset (stop_mem h)
  intro i hi
  simp only [mem_union, mem_image, sources] at hi
  rcases hi with ⟨c,hc,rfl⟩ | ⟨_,⟨t,_,rfl⟩,rfl⟩ | ⟨t,_,rfl⟩ | ⟨t,_,rfl⟩
  · exact branch_mem h hc
  · exact (hu t).1
  · exact (hu t).2.2
  · exact (hu t).2.1

theorem cost_iff (budget : ℕ) :
    Refuted (holds a b L) (loaded active) budget ↔
    ∃ p : T → K, (∀ t, b (p t) = t) ∧
      5 * Fintype.card T + 2 * (sources a p).card + (missing active p).card ≤ budget+1 := by
  constructor
  · intro h
    obtain ⟨U,le,unsat⟩ := core h
    choose p hp hu using fun t => show ∃ k, b k = t ∧
      (Line.src (a k) ∈ U ∧ Line.key k ∈ U ∧ Line.rule k ∈ U) from ports unsat t
    refine ⟨p,hp,?_⟩
    rw [← inputs_cost a b L active p hp]
    exact le_trans (sum_le_sum_of_subset_of_nonneg (subset_inputs a b L p unsat hu)
      (fun _ _ _ => Nat.zero_le _)) le
  rintro ⟨p,hp,le⟩
  rw [← inputs_cost a b L active p hp] at le
  exact from_core (by simp [inputs]) le (bad_inputs a b L p hp)

end Knowing.Horn
