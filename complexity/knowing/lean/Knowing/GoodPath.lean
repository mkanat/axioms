import Knowing.Parity
import Mathlib.Data.Fintype.Powerset

/-! # Saving one negation and cutting paths on the Boolean cube

On 2^(b+1) - 1 coordinates a single-output circuit with b negations
exists precisely when no maximal chain agrees everywhere with even
parity. This statement places no size bound on the circuit.
-/

noncomputable section
namespace Knowing.OneLess
open Inversions Finset
open scoped Classical

variable {I : Type}

abbrev Cube (I : Type) := Finset I
def wires (I : Type) : Set (Signal (Cube I)) :=
  {g | (∃ p : Prop, g = fun _ => p) ∨ ∃ i, g = fun x => i ∈ x}

theorem positive (g : Signal (Cube I)) (hg : g ∈ wires I) : Monotone g := by
  rcases hg with ⟨p,rfl⟩ | ⟨i,rfl⟩
  · exact fun _ _ _ => le_rfl
  exact fun _ _ le h => le h

private theorem all (t : Finset I) : Free (wires I) (fun x => t ⊆ x) := by
  induction t using Finset.induction_on with
  | empty =>
    simp only [empty_subset]
    exact Free.wire (.inl ⟨True,rfl⟩)
  | @insert i t _ ih =>
    have h : Free (wires I) (fun x => i ∈ x) := Free.wire (.inr ⟨i,rfl⟩)
    simp only [insert_subset_iff]
    exact h.join ih true

private theorem any (d : Finset (Cube I)) :
    Free (wires I) (fun x => ∃ t ∈ d, t ⊆ x) := by
  induction d using Finset.induction_on with
  | empty =>
    simp only [notMem_empty, false_and, exists_false]
    exact Free.wire (.inl ⟨False,rfl⟩)
  | @insert t d _ ih =>
    simp only [mem_insert, or_and_right, exists_or, exists_eq_left]
    exact (all t).join ih false

variable [Fintype I] {f D : Signal (Cube I)} {b : ℕ} {p : Cube I → ℕ}

theorem monotone_free (h : Monotone f) : Free (wires I) f := by
  let d := univ.filter f
  have same : f = fun x => ∃ t ∈ d, t ⊆ x := by
    funext x
    exact propext ⟨fun a => ⟨x,mem_filter.mpr ⟨mem_univ _,a⟩,Subset.rfl⟩,
      fun ⟨_,t,e⟩ => h e (mem_filter.mp t).2⟩
  rw [same]
  exact any d

def Uses (b : ℕ) (f : Signal (Cube I)) := ∃ s A, Code (wires I) s b A ∧ f ∈ A

theorem counter_iff : Uses b f ↔ ∃ p, Counter b f p := by
  constructor
  · rintro ⟨_,_,c,out⟩
    exact outputCounter c out positive
  rintro ⟨p,mon,small,v⟩
  have same : f = fun x => p x % 2 = 1 := by
    funext x
    by_cases e : f x <;> simp [v,bit,e]
  rw [same]
  exact parity p small fun _ _ _ => monotone_free fun _ _ le h => le_trans h (mon le)

def good (f : Signal (Cube I)) (x : Cube I) := bit (f x) ≠ x.card % 2

structure Cut (f D : Signal (Cube I)) : Prop where
  start : good f ∅ → D ∅
  stop : good f univ → ¬D univ
  step : ∀ ⦃x y⦄, x ⊆ y → y.card = x.card+1 → good f x → good f y → D x → D y

theorem ofCounter (N : Fintype.card I + 1 = 2^(b+1)) (c : Counter b f p) :
    Cut f (fun x => x.card < p x) := by
  obtain ⟨mon,small,par⟩ := c
  constructor
  · intro a
    unfold good at a
    rw [← par] at a
    simp only [card_empty] at a ⊢
    omega
  · intro _
    have := small univ
    rw [card_univ]
    omega
  intro x y le diff a d h
  have := mon le
  unfold good at a d
  rw [← par] at a d
  omega

def label (f D : Signal (Cube I)) (x : Cube I) : ℕ :=
  if good f x then (if D x then x.card+1 else x.card-1) else x.card

theorem toCounter (N : Fintype.card I + 1 = 2^(b+1)) (h : Cut f D) :
    Counter b f (label f D) := by
  have nz (x : Cube I) (gx : good f x) (out : ¬D x) : x.card ≠ 0 := by
    intro eq
    rw [card_eq_zero.mp eq] at gx out
    exact out (h.start gx)
  constructor
  · intro x y xy
    rcases eq_or_ssubset_of_subset xy with e | s
    · exact le_of_eq (congrArg _ e)
    have lt := card_lt_card s
    have up := h.step xy
    unfold label
    split_ifs <;> try omega
    by_contra! ne
    exact absurd (up (by omega) (by assumption) (by assumption) (by assumption)) (by assumption)
  constructor
  · intro x
    have le := card_le_univ x
    have last : good f x → D x → x.card < Fintype.card I := by
      intro a v
      by_contra! e
      have eq := eq_univ_of_card x (le_antisymm le e)
      rw [eq] at a v
      exact h.stop a v
    unfold label
    split_ifs <;> first | omega | have := last (by assumption) (by assumption); omega
  intro x
  have := bit_le (f x)
  unfold label
  split_ifs with a d
  · unfold good at a
    omega
  · have := nz x a d
    unfold good at a
    omega
  · unfold good at a
    omega

/-- A path that visits a good vertex in every layer up to its endpoint. -/
inductive Reached (f : Signal (Cube I)) : Cube I → Prop
  | start (h : good f ∅) : Reached f ∅
  | step {x y} (r : Reached f x) (h : x ⊆ y) (w : y.card = x.card+1)
      (g : good f y) : Reached f y

omit [Fintype I] in
theorem Reached.ok {x} (r : Reached f x) : good f x := by cases r <;> assumption

theorem Cut.contains (h : Cut f D) {x} (r : Reached f x) : D x := by
  induction r with
  | start a => exact h.start a
  | step r xy w g ih => exact h.step xy w r.ok g ih

theorem no_path_iff (N : Fintype.card I + 1 = 2^(b+1)) :
    Uses b f ↔ ¬ Reached f univ := by
  rw [counter_iff]
  constructor
  · rintro ⟨p,c⟩ path
    have cut := ofCounter N c
    exact cut.stop path.ok (cut.contains path)
  intro no
  have h : Cut f (Reached f) :=
    ⟨.start, fun _ => no, fun _ _ le w _ g path => .step path le w g⟩
  exact ⟨_,toCounter N h⟩

end Knowing.OneLess
