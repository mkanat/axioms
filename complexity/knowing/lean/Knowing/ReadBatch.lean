import Knowing.LoadBatch

/-! # Reading a chosen set of cells, with blank rows represented by none -/

noncomputable section
namespace Knowing.SparseQueries
open Finset
open scoped Classical

variable {R C : Type} [Fintype R] [DecidableEq R] [DecidableEq C]

abbrev Word (R C : Type) := R → Option C
abbrev Box (R C : Type) := R → Finset (Option C)

def Inside (P : Box R C) (w : Word R C) := ∀ i, w i ∈ P i

def restrict (P : Box R C) (B : Finset (Word R C)) := B.filter (Inside P)

def Free (A : R → Finset C) (P : Box R C) :=
  ∀ i c, c ∉ A i → some c ∈ P i → ∀ c', c' ∉ A i → some c' ∈ P i

def Same (A : R → Finset C) (u v : Word R C) :=
  ∀ i, ∀ c ∈ A i, u i = some c ↔ v i = some c

def Fixed (A : R → Finset C) (P : Box R C) :=
  ∀ u v, Inside P u → Inside P v → Same A u v

def branch (P : Box R C) (i : R) (j : C) (b : Bool) :=
  Function.update P i ((P i).filter fun u => decide (u = some j) = b)

variable {P Q : Box R C} {v : Word R C} {i : R} {j : C} {b : Bool} {A : R → Finset C}

omit [Fintype R] in
theorem in_branch : Inside (branch P i j b) v ↔ Inside P v ∧ decide (v i = some j) = b := by
  have check : v i ∈ branch P i j b i ↔ v i ∈ P i ∧ decide (v i = some j) = b := by
    simp [branch]
  constructor
  · intro h
    refine ⟨fun r => ?_,(check.mp (h i)).2⟩
    by_cases e : r = i
    · subst r
      exact (check.mp (h i)).1
    simpa [branch,e] using h r
  rintro ⟨h,r⟩ t
  by_cases e : t = i
  · subst t
    exact check.mpr ⟨h i,r⟩
  simpa [branch,e] using h t

omit [Fintype R] in
theorem branch_sub (P : Box R C) (i : R) (j : C) (b : Bool) :
    branch P i j b ≤ P := by
  intro r
  by_cases e : r = i
  · subst r
    simpa only [branch,Function.update_self] using
      filter_subset (fun u => decide (u = some j) = b) (P i)
  simp [branch,e]

omit [Fintype R] in
theorem Free.read (h : Free A P) (hj : j ∈ A i) (b : Bool) : Free A (branch P i j b) := by
  intro r c out hc u diff
  have old := h r c out (branch_sub P i j b r hc) u diff
  by_cases e : r = i
  · subst r
    have ne : c ≠ j := by rintro rfl; contradiction
    have ne' : u ≠ j := by rintro rfl; contradiction
    simp [branch,ne] at hc
    simp [branch,ne',old,hc]
  simpa [branch,e] using old

variable {ρ D : ℝ} {k : ℕ} {y : R → Option C → ℝ} {B : Finset (Word R C)}

theorem branch_pair (i : R) (j : C)
    (pr : ∀ b, Plan ρ k (branch P i j b) y D (restrict (branch P i j b) B)) :
    Plan ρ k P y D (restrict P B) := by
  let f (b : Bool) := (P i).filter fun u => decide (u = some j) = b
  have split : P i = f true ∪ f false := by
    ext u
    by_cases e : u = some j <;> simp [f,e]
  have dis : Disjoint (f true) (f false) := by
    exact disjoint_left.mpr fun u l r => (by decide : true ≠ false)
      ((mem_filter.mp l).2.symm.trans (mem_filter.mp r).2)
  have eq : restrict P B = restrict (branch P i j true) B ∪ restrict (branch P i j false) B := by
    ext w
    by_cases e : w i = some j <;> simp [restrict,in_branch,e]
  rw [eq]
  exact .read i _ _ split dis (pr true) (pr false)

/-- Probe all cells in A. Repeated probes branch trivially and can
be implemented with the saved transcript. -/
theorem read_all [Fintype C] (free : Free A P)
    (next : ∀ Q, Q ≤ P → Free A Q → Fixed A Q → Plan ρ k Q y D (restrict Q B)) :
    Plan ρ k P y D (restrict P B) := by
  suffices aux : ∀ s : Finset (R × C), (∀ p ∈ s, p.2 ∈ A p.1) →
      ∀ P : Box R C, Free A P →
      (∀ Q, Q ≤ P → Free A Q →
        (∀ u v, Inside Q u → Inside Q v →
          ∀ p ∈ s, (u p.1 = some p.2 ↔ v p.1 = some p.2)) →
        Plan ρ k Q y D (restrict Q B)) → Plan ρ k P y D (restrict P B) by
    refine aux (univ.filter fun p => p.2 ∈ A p.1) (fun _ h => (mem_filter.mp h).2) P free ?_
    exact fun Q sub ok same => next Q sub ok fun u v hu hv i j hj =>
      same u v hu hv (i,j) (mem_filter.mpr ⟨mem_univ _,hj⟩)
  intro s
  induction s using Finset.induction_on with
  | empty =>
    intro _ P' ok cont
    exact cont P' le_rfl ok (by simp)
  | @insert p s _ ih =>
    obtain ⟨i,j⟩ := p
    intro inside P' ok cont
    apply branch_pair i j
    intro b
    refine ih (fun p h => inside p (mem_insert_of_mem h)) _
      (ok.read (inside (i,j) (mem_insert_self ..)) b) ?_
    intro Q sub keep same
    refine cont Q (sub.trans (branch_sub P' i j b)) keep ?_
    intro u v hu hv p hp
    rcases mem_insert.mp hp with rfl | h
    · have eu := (in_branch.mp (show Inside (branch P' i j b) u from fun r => sub r (hu r))).2
      have ev := (in_branch.mp (show Inside (branch P' i j b) v from fun r => sub r (hv r))).2
      simpa using (eu.trans ev.symm)
    exact same u v hu hv p h

end Knowing.SparseQueries
