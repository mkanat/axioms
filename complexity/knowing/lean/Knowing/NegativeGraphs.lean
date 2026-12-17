import Knowing.EdgeCollapse

/-! # Exponentially many distinguishable NO instances with the same tests -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits
open ComplexityTheory RoundProof

variable {f : Pack} {u n : ℕ}
open Cslib.BitString

variable {q : Jobs (Probe u)}

structure Hard (f : Pack) (n : ℕ) (q : Jobs (Probe u)) : Prop where
  small : ∀ a, (q a).length ≤ n
  negative : ∀ a, FormulaSAT.sat (q a) = false
  recovers : ∀ B D, f (build n q B) = f (build n q D) →
    ∀ x y, edge B x y ↔ edge D x y

theorem hard (ne : NP ≠ coNP) (fast : ComputableInPolyTime encodeClique raw f)
    (ok : agrees cliqueLanguage f) (N : ℕ) :
    ∃ n, ∃ q : Jobs (Probe (level N n)), Hard f n q := by
  by_contra none
  apply ne
  have h : RefutePattern true FormulaSAT.sat SATBits.includes := by
    apply refute (level_cost N) (side_cost N) fast ok
    intro n r len neg
    by_contra bad
    apply none
    refine ⟨n,sample r,fun _ => len _,fun _ => neg _,?_⟩
    intro B D eq x y
    constructor
    · intro a
      by_contra b
      exact bad ⟨(B,D,(x,y)),eq,a,b⟩
    intro b
    by_contra a
    exact bad ⟨(D,B,(x,y)),eq.symm,b,a⟩
  exact (Compression.pull h (Tape.formula.complete.2 _ Book.complete.1)).target SATBits.includes_time

theorem Hard.no (h : Hard f n q) (hu : 0 < u) (B : Table (Masks u)) :
    build n q B ∉ cliqueLanguage :=
  build_no h.small hu h.negative

theorem Hard.count (h : Hard f n q) :
    ((entries u).powerset.image (fun S => f (build n q (store S)))).card =
      2^(entries u).card := by
  rw [card_image_of_injOn,card_powerset]
  intro S hS T hT eq
  have s := mem_powerset.mp hS
  have t := mem_powerset.mp hT
  ext p
  by_cases hp : p ∈ entries u
  · rw [← lookup s hp,← lookup t hp]
    exact h.recovers _ _ eq _ _
  exact iff_of_false (mt (@s _) hp) (mt (@t _) hp)

theorem Hard.long (h : Hard f n q) :
    ∃ S ∈ (entries u).powerset, (entries u).card ≤ (f (build n q (store S))).length := by
  by_contra! short
  have pos := short ∅ (mem_powerset.mpr (empty_subset _))
  let b := (entries u).card - 1
  have eq : (entries u).card = b+1 := by unfold b; omega
  have sub : (entries u).powerset.image (fun S => f (build n q (store S))) ⊆ shortWords b := by
    intro w hw
    obtain ⟨S,hS,rfl⟩ := mem_image.mp hw
    exact mem_shortWords.mpr (Nat.le_of_lt_succ ((short S hS).trans_eq eq))
  have le := card_le_card sub
  rw [h.count,eq] at le
  exact (not_lt_of_ge le) (card_shortWords_lt b)

end Knowing.CliqueBits
