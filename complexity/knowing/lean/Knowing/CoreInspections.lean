import Knowing.Inspection
import Knowing.PairedRestriction

/-! # Every small group of input clauses has a common model -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

open PrefixProof
variable {X Y V : Type} [DecidableEq X] [DecidableEq Y]
  {G : Board X Y} {w : ℕ} {desk : Desk G w}

/-- Read a variable from at most one inspected position, plus the
permanent root. For each sign a setting on that position makes the
literal true, independently of all choices of bundles. -/
structure Display (desk : Desk G w) (V : Type) where
  touch : V → Finset Y
  one : ∀ v, (touch v).card ≤ 1
  eval : (Y → Setting) → Stocks X Y → V → Bool
  stable : ∀ f Q p t, Ready desk Q p → Keeps Q p t →
    ∀ v, touch v ⊆ Q → eval f t v = eval f p v
  hit : ∀ v, ∀ y ∈ touch v, ∀ b, ∃ a : Setting, ∀ f p, f y = a → eval f p v = b

variable (m : Display desk V)

def reads (c : PrefixProof.Clause V) := c.biUnion (fun l => m.touch l.1)

omit [DecidableEq X] in
theorem reads_le (c : PrefixProof.Clause V) : (reads m c).card ≤ c.card :=
  (card_biUnion_le_card_mul c (fun l => m.touch l.1) 1 (fun l _ => m.one l.1)).trans_eq
    (mul_one _)

omit [DecidableEq X] in
theorem preserve {p t : Stocks X Y} {Q : Finset Y} (f : Y → Setting)
    (r : Ready desk Q p) (k : Keeps Q p t) {c : PrefixProof.Clause V} (sub : reads m c ⊆ Q) :
    TrueAt (m.eval f t) c ↔ TrueAt (m.eval f p) c := by
  have eq (l) (hl : l ∈ c) : m.eval f t l.1 = m.eval f p l.1 :=
    m.stable f Q p t r k l.1 (fun _ h => sub (mem_biUnion.mpr ⟨l,hl,h⟩))
  constructor
  · rintro ⟨l,h,e⟩
    exact ⟨l,h,(eq _ h).symm.trans e⟩
  · rintro ⟨l,h,e⟩
    exact ⟨l,h,(eq _ h).trans e⟩

def LocalInput (c : PrefixProof.Clause V) :=
  ∀ f Q p, Ready desk Q p → reads m c ⊆ Q → TrueAt (m.eval f p) c

/-- This statement applies to every choice of the permanently
disabled copies. No resolution derivation is needed. -/
theorem small_core {H : Finset (PrefixProof.Clause V)} (inputs : ∀ c ∈ H, LocalInput m c)
    (few : (H.biUnion (reads m)).card ≤ 3*w) (f : Y → Setting) :
    ∃ a : V → Bool, ∀ c ∈ H, TrueAt a c := by
  obtain ⟨p,h⟩ := desk.opening
  obtain ⟨t,ready,_⟩ := h.extend (empty_subset _) few
  exact ⟨m.eval f t,fun c hc => inputs c hc f _ _ ready
    (fun _ h => mem_biUnion.mpr ⟨c,hc,h⟩)⟩

theorem no_tiny_core {H : Finset (PrefixProof.Clause V)}
    (inputs : ∀ c ∈ H, LocalInput m c) (triples : ∀ c ∈ H, c.card ≤ 3)
    (few : H.card ≤ w) : ∃ a : V → Bool, ∀ c ∈ H, TrueAt a c := by
  apply small_core m inputs _ (fun _ => (false,false))
  have upper := card_biUnion_le_card_mul H (reads m) 3
    (fun c hc => (reads_le m c).trans (triples c hc))
  omega

/-- An inference can use far more variables in its premises than
in its conclusion. Record only the small support of the current line. -/
def Passed (f : Y → Setting) (c : PrefixProof.Clause V) :=
  ∃ S : Finset Y, S.card ≤ w ∧
    ∀ Q p, Ready desk Q p → S ⊆ Q → TrueAt (m.eval f p) c

theorem pass_step {f : Y → Setting} {a b c : PrefixProof.Clause V}
    (left : Passed m f a) (right : Passed m f b)
    (sound : ∀ v, TrueAt v a → TrueAt v b → TrueAt v c)
    (narrow : (reads m c).card ≤ w) : Passed m f c := by
  obtain ⟨A,smallA,l⟩ := left
  obtain ⟨B,smallB,r⟩ := right
  let S := reads m c
  let U := A ∪ B ∪ S
  have size : U.card ≤ 3*w := by
    have bound := (card_union_le (A ∪ B) S).trans (Nat.add_le_add_right (card_union_le A B) _)
    unfold U S at *
    omega
  refine ⟨S,narrow,?_⟩
  intro Q p ready sub
  obtain ⟨t,h,k⟩ := ready.trim sub
  obtain ⟨z,big,e⟩ := h.extend subset_union_right size
  apply (preserve m f h k Subset.rfl).mpr
  apply (preserve m f h e Subset.rfl).mp
  exact sound (m.eval f z) (l _ _ big (subset_union_left.trans subset_union_left))
    (r _ _ big (subset_union_right.trans subset_union_left))

end Knowing.CoreGap
