import Knowing.SingleYes
import Knowing.CertifiedClasses

/-! # Eliminating too few binary answers in the uniform polynomial-time model -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

open Blocks Batch Fast ComplexityTheory

/-- Candidate names are a possibly proper initial set of labels, so
the number of candidates need not be a power of two. Enumerate all
answer tapes, stopping each run after q bits or the polynomial clock. -/
theorem omit_label {I : Type} {e : I → Word} {m q t : I → ℕ}
    {out : ∀ i, Masks (q i) → Finset (Fin (m i+1))}
    (sites : E e m) (work : Small e (fun i => Masks (q i))) (fast : Point e out)
    (few : ∀ i b, (out i b).card ≤ t i) (room : ∀ i, 2^q i * t i < m i + 1) :
    ∃ j : ∀ i, Fin (m i+1), E e j ∧ ∀ i b, j i ∉ out i b := by
  let tapes i := (univ : Finset (Masks (q i)))
  let seen i := (tapes i).biUnion (out i)
  have read : E e seen := work.sets.biUnion (f:=out) ((fast.over tapes).eval (item _ _))
  have enough (i) : ((univ : Finset (Fin (m i+1))) \ seen i).Nonempty := by
    have bound := card_biUnion_le_card_mul (tapes i) (out i) (t i) (fun b _ => few i b)
    have short : (seen i).card < (univ : Finset (Fin (m i+1))).card := by
      apply lt_of_le_of_lt bound
      simpa [tapes,Masks,Fintype.card_fun] using room i
    exact sdiff_nonempty.mpr (fun h => short.not_ge (card_le_card h))
  obtain ⟨j,cost,miss⟩ := (sites.succ.finset.diff read).choose enough
  exact ⟨j,cost,fun i b h => (mem_sdiff.mp (miss i)).2 (mem_biUnion.mpr ⟨b,mem_univ _,h⟩)⟩

abbrev Requests (T : I → Type) (m : I → ℕ) :=
  Fast.Columns T (fun i => SingleYes.width (m i))

/-- Assume access only to the simulator. There need only exist one
successful answer tape when a unique output maps to the given label. -/
def SavesAnswer : Prop :=
  ∀ {I : Type} {e : I → Word} {T U : I → Type}
    [∀ i, Code (T i)] [∀ i, Fintype (T i)] [∀ i, Code (U i)] [∀ i, Fintype (U i)],
    Small e T → Small e U →
    ∀ (v : ∀ i, Finset (U i) → Bool) (f : ∀ i, Finset (U i) → Finset (T i)),
    Point e v → Point e f →
    ∃ m q t : I → ℕ, E e m ∧ Small e (fun i => Masks (q i)) ∧
      (∀ i, 2^q i * t i < m i + 1) ∧
      ∃ out : ∀ x : Sigma (Requests T m), Masks (q x.1) → Finset (Fin (m x.1 + 1)),
        Point (extra e (Requests T m)) out ∧ (∀ x b, (out x b).card ≤ t x.1) ∧
        ∀ x y, (∀ a, (∃ w, v x.1 w = true ∧ f x.1 w = a) ↔ a = y) →
          ∀ j, SingleYes.code j = Hash.value x.2 y → ∃ b, j ∈ out x b

theorem collapse (h : SavesAnswer) : P = NP := by
  suffices CertifiedLists false from CertifiedLists.target this
  intro I e T U _ _ _ _ d s v f valid vals
  obtain ⟨m,q,t,sites,work,room,out,fast,few,ok⟩ := h d s v f valid vals
  let R := Requests T m
  obtain ⟨j,speed,miss⟩ := omit_label (sites.up R) (work.sets.up R) fast few (fun x => room x.1)
  apply Fast.Excludes.list (r:=fun i => SingleYes.width (m i)) _ d sites.succ.clog
    (sites.succ.clog.masks sites.succ.round.bound)
  apply Can.pure (SingleYes.writeCode (sites.up R) speed)
  intro x y same hit
  obtain ⟨b,k⟩ := ok x y same (j x) hit
  exact miss x b k

end Knowing.ProofCut
