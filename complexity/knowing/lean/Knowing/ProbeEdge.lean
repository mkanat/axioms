import Knowing.ClauseTicket

/-! # Two bit positions detect any third address -/

noncomputable section
namespace Knowing.CliqueBits
open Finset
open scoped Classical

open Blocks Fast Computability Batch
open scoped Knowing.SATBits

abbrev Pos (u : ℕ) := Bool × Fin u
abbrev Probe (u : ℕ) := Pos u × Pos u
abbrev Item (u : ℕ) := Cell (Masks u)
abbrev Pair (u : ℕ) := Item u × Item u

variable {u n : ℕ}

def atBit (x : Item u) (p : Pos u) := if p.1 then x.2 p.2 else x.1 p.2

def correct (c : Pair u) (p : Probe u) : Reply := (atBit c.1 p.1,atBit c.2 p.2)

def sees (x : Item u) (p : Probe u) (b : Reply) :=
  atBit x p.1 = b.1 ∨ atBit x p.2 = b.2

theorem bits_determine {x y : Item u} (h : ∀ p, atBit x p = atBit y p) : x = y :=
  Prod.ext (funext fun i => h (false,i)) (funext fun i => h (true,i))

theorem passes {x : Item u} {c : Pair u} :
    (∀ p, sees x p (correct c p)) ↔ x = c.1 ∨ x = c.2 := by
  constructor
  · intro h
    by_cases eq : ∀ p, atBit x p = atBit c.1 p
    · exact Or.inl (bits_determine eq)
    obtain ⟨i,ne⟩ := not_forall.mp eq
    exact Or.inr (bits_determine fun j => (h (i,j)).resolve_left ne)
  rintro (rfl|rfl) _
  · exact Or.inl rfl
  exact Or.inr rfl

def looks (q : Jobs (Probe u)) (x : Item u) (v : Ticket (Probe u) n) :=
  valid q v ∧ sees x v.1.1 v.2.1

abbrev Board (u n : ℕ) := Vertex (Masks u) (Ticket (Probe u) n)

def build (n : ℕ) (q : Jobs (Probe u)) (B : Table (Masks u)) : CliqueInstance :=
  instanceOf (panel B (checks (n:=n) q) (looks q))
    (threshold (Masks u) (Fintype.card (Row (Probe u) n)))

variable {B : Table (Masks u)} {q : Jobs (Probe u)}

theorem build_iff (len : ∀ a, (q a).length ≤ n) :
    build n q B ∈ cliqueLanguage ↔ ∃ x y, edge B x y ∧
      ∀ p, ∃ b, FormulaSAT.sat (q (p,b)) = true ∧ sees x p b ∧ sees y p b := by
  rw [build,accepts_iff,threshold_iff (ticket_cap q)]
  refine exists_congr fun x => exists_congr fun y => and_congr_right fun _ => ?_
  rw [← supplies_iff len (fun p b => sees x p b ∧ sees y p b)]
  unfold supplies looks
  have absorb (A B C : Prop) : (A ∧ B) ∧ (A ∧ C) ↔ A ∧ B ∧ C := by tauto
  simp only [absorb]

theorem build_no (len : ∀ a, (q a).length ≤ n) (hu : 0 < u)
    (neg : ∀ a, FormulaSAT.sat (q a) = false) : build n q B ∉ cliqueLanguage := by
  rw [build_iff len]
  rintro ⟨_,_,_,all⟩
  let j : Pos u := (false,⟨0,hu⟩)
  obtain ⟨_,yes,_⟩ := all (j,j)
  exact Bool.noConfusion (yes.symm.trans (neg _))

theorem build_reads (len : ∀ a, (q a).length ≤ n) {c : Pair u}
    (only : ∀ p b, FormulaSAT.sat (q (p,b)) = true ↔ b = correct c p) :
    build n q B ∈ cliqueLanguage ↔ edge B c.1 c.2 := by
  rw [build_iff len]
  constructor
  · rintro ⟨x,y,h,all⟩
    have both (p) : sees x p (correct c p) ∧ sees y p (correct c p) := by
      obtain ⟨b,yes,hb⟩ := all p
      rwa [← (only p b).mp yes]
    have ne : x ≠ y := fun eq => h.1.1 (congrArg Prod.fst eq)
    rcases passes.mp (fun p => (both p).1) with rfl|rfl <;>
      rcases passes.mp (fun p => (both p).2) with rfl|rfl
    · contradiction
    · exact h
    · exact ⟨h.2,h.1⟩
    contradiction
  exact fun h => ⟨_,_,h,fun p => ⟨correct c p,(only p _).mpr rfl,Or.inl rfl,Or.inr rfl⟩⟩

end Knowing.CliqueBits
