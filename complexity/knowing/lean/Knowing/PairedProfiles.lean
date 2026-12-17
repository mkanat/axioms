import Knowing.SubsetClique

/-! # A compression collision that certifies a missing guard pattern -/

noncomputable section
namespace Knowing.GuardProfile
open Finset
open scoped Classical

open Blocks Fast Computability CliqueBits CircuitBanks
variable {I : Type} [Fintype I] {q : Position I → Word} {b : Bool} {L : Finset I}

/-- The reported bit is a subset-containment test in one outside graph.
It is meaningful even on a batch of entirely negative formulas. -/
inductive Reading (q : Position I → Word) (b : Bool) (L : Finset I) :
    CliqueInstance → Prop → Prop where
  | of_built {X A Z : Type} [Fintype X] [Code (X ⊕ Position I)]
      {n p k h : ℕ} {a : Rooms X (Slip (Position I) n ⊕ A)} {E : X → X → Prop}
      {N : X → Finset (Position I)} {V : Bool → View Z I} {g : Bool → Z → X}
      {H : A → A → Prop}
      (ok : Built a E N q H p k h V g) (len : L.card = k) :
      Reading q b L (request a E N q p k) ((V b).profile k L)

theorem Reading.correct {x : CliqueInstance} {u : Prop} (read : Reading q b L x u)
    (one : truths q = marked b L) : x ∈ cliqueLanguage ↔ u := by
  cases read with
  | of_built ok len => exact subset_case ok len one

theorem Reading.no {x : CliqueInstance} {u : Prop} (read : Reading q b L x u)
    (empty : ∀ j, FormulaSAT.sat (q j) = false) : x ∉ cliqueLanguage := by
  cases read with
  | of_built ok _ => exact empty_case ok empty

def collision (f : Pack) (q : Position I → Word) (b : Bool) (L : Finset I) :=
  ∃ x y u v, Reading q b L x u ∧ Reading q b L y v ∧ f x = f y ∧ ¬(u ↔ v)

theorem collision.missing {f : Pack} (ok : agrees cliqueLanguage f)
    (hit : collision f q b L) : truths q ≠ marked b L := by
  obtain ⟨x,y,u,v,l,r,eq,diff⟩ := hit
  intro one
  exact diff ((l.correct one).symm.trans ((ok _ _ eq).trans (r.correct one)))

end Knowing.GuardProfile
