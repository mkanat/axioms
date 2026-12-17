import Knowing.LeafCounter
import Knowing.CoreInspections

/-! # Clause lists selected by words and partial models of their unions -/

noncomputable section
namespace Knowing.ProofCut
open Finset
open scoped Classical

open CoreGap PrefixProof

variable {X Z W Y V I R : Type}
    {trial : X → Z → Prop} [DecidableEq W] [DecidableEq Y] {G : Board W Y}
    {w : ℕ} {desk : Desk G w} {D : Display desk V}
    {F : I → Line V} {J : Finset I}

def Wins (trial : X → Z → Prop) (x : X) := ¬ ∃ z, trial x z

def Contradiction (F : I → Line V) (J : Finset I) :=
  ∀ v, ¬∀ i ∈ J, TrueAt v (F i)

/-- Each input needing a counterexample is charged to one live word
at most. The list of charges is determined before testing any word. -/
structure Report (trial : X → Z → Prop) (D : Display desk V)
    (F : I → Line V) (J : Finset I) (p : Stocks W Y) where
  word : I → Option X
  evaluate : (X → Z) → V → Bool
  sound : ∀ a i, i ∈ J → (∀ x, word i = some x → trial x (a x)) →
    TrueAt (evaluate a) (F i)
  watched : Ready desk (J.biUnion (fun i => reads D (F i))) p

variable [Nonempty Z] [DecidableEq X] {p : Stocks W Y}

def Report.labels (r : Report trial D F J p) : Finset X :=
  J.biUnion fun i => (r.word i).toFinset

omit [DecidableEq W] [Nonempty Z] in
theorem Report.count (r : Report trial D F J p) : r.labels.card ≤ J.card := by
  apply (card_biUnion_le_card_mul J (fun i => (r.word i).toFinset) 1 ?_).trans_eq (mul_one _)
  intro i _
  cases r.word i <;> simp

omit [DecidableEq W] in
theorem Report.hit (r : Report trial D F J p) (bad : Contradiction F J) :
    ∃ x ∈ r.labels, Wins trial x := by
  by_contra! fails
  have each (x : X) : ∃ z, x ∈ r.labels → trial x z := by
    by_cases h : x ∈ r.labels
    · obtain ⟨z,ok⟩ := Classical.not_not.mp (fails x h)
      exact ⟨z,fun _ => ok⟩
    exact ⟨Classical.arbitrary Z,fun hx => (h hx).elim⟩
  choose a ok using each
  apply bad (r.evaluate a)
  intro i hi
  apply r.sound a i hi
  intro x hx
  exact ok x (mem_biUnion.mpr ⟨i,hi,by simp [hx]⟩)

/-- With a fixed local method for reading the inspected positions,
the very same inspection computes a list for every proposed core. -/
theorem inspect_list (m : Display desk V) (triples : ∀ i ∈ J, (F i).card ≤ 3)
    (small : J.card ≤ w)
    (make : ∀ s, Ready desk (J.biUnion (fun i => reads m (F i))) s → Report trial m F J s) :
    ∃ s, ∃ r : Report trial m F J s, r.labels.card ≤ J.card ∧
      (Contradiction F J → ∃ x ∈ r.labels, Wins trial x) := by
  have bound := card_biUnion_le_card_mul J (fun i => reads m (F i)) 3
    (fun i h => (reads_le m _).trans (triples i h))
  obtain ⟨t,start⟩ := desk.opening
  obtain ⟨s,ok,_⟩ := start.extend (empty_subset _) (bound.trans (by omega))
  exact ⟨s,make s ok,(make s ok).count,(make s ok).hit⟩

omit [Nonempty Z] [DecidableEq X] in
/-- A sparse set chosen for a single word. The start forces a visited
row at rank r. Such an active row either passes to a smaller rank or
gives a counterexample for that word. -/
theorem marked_core (rank : R → ℕ) (active : (V → Bool) → R → Prop)
    (root : R) {x : X} (win : Wins trial x)
    (start : ∀ v, (∀ i ∈ J, TrueAt v (F i)) → active v root)
    (next : ∀ v, (∀ i ∈ J, TrueAt v (F i)) → ∀ u, active v u →
        (∃ t, rank t < rank u ∧ active v t) ∨ ∃ z, trial x z) :
    Contradiction F J := by
  intro v ok
  have stop (n) : ∀ u, rank u = n → ¬active v u := by
    induction n using Nat.strong_induction_on with
    | ind n ih =>
      rintro u rfl hu
      obtain ⟨t,lt,h⟩ := (next v ok u hu).resolve_right win
      exact ih _ lt _ rfl h
  exact stop _ root rfl (start v ok)

variable [DecidableEq I]

omit [DecidableEq W] in
theorem union_test {S : X → Finset I} {A : Finset X}
    (good : ∀ x ∈ A, Wins trial x → Contradiction F (S x))
    (m : Display desk V) (s : Stocks W Y)
    (r : Report trial m F (A.biUnion S) s) (sep : r.labels ⊆ A) :
    Contradiction F (A.biUnion S) ↔ ∃ x ∈ A, Wins trial x := by
  constructor
  · intro bad
    obtain ⟨x,h,k⟩ := r.hit bad
    exact ⟨x,sep h,k⟩
  rintro ⟨x,h,k⟩ v ok
  exact good x h k v (fun i hi => ok _ (mem_biUnion.mpr ⟨x,h,hi⟩))

end Knowing.ProofCut
