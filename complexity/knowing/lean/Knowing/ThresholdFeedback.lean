import Knowing.ComparisonBounds

/-! # Witness search and the cost of receiving only an equality -/

noncomputable section
namespace Knowing.Comparison
open Finset
open scoped Classical

variable {A : Type} {P : ℕ → Program A} {T : Finset A} {ps : List ℕ}
    {h k n : ℕ} {V : ℕ → Prop}

def above (V : ℕ → Prop) (n j : ℕ) := ∃ x < n, V x ∧ j ≤ x

theorem failed {i : ℕ} (no : ¬V i) : above V n i ↔ above V n (i+1) := by
  constructor
  · rintro ⟨x,hx,yes,ge⟩
    have ne : i ≠ x := fun e => no (e.symm ▸ yes)
    exact ⟨x,hx,yes,by omega⟩
  exact fun ⟨x,hx,yes,ge⟩ => ⟨x,hx,yes,by omega⟩

theorem search (ok : ∀ j < 2^h, (P j).fits ps) (small : T.card ≤ k)
    (answers : ∀ j < 2^h, ((P j).out T = true ↔ above V (2^h) j)) :
    (∃ x < 2^h, V x) ↔ ∃ x ∈ locate ps k h P, V x := by
  constructor
  · rintro ⟨a,lt,yes⟩
    let S := (range (2^h)).filter V
    have non : S.Nonempty := ⟨a,mem_filter.mpr ⟨mem_range.mpr lt,yes⟩⟩
    let x := S.max' non
    have inS : x ∈ S := max'_mem _ _
    have valid := (mem_filter.mp inS).2
    have bound := mem_range.mp (mem_filter.mp inS).1
    refine ⟨x,locate_complete ok small bound ?_,valid⟩
    intro j hj
    rw [answers j hj]
    exact ⟨fun ⟨z,hz,v,le⟩ => le.trans (le_max' S z (mem_filter.mpr ⟨mem_range.mpr hz,v⟩)),
      fun le => ⟨x,bound,valid,le⟩⟩
  exact fun ⟨x,mem,yes⟩ => ⟨x,mem_range.mp (below _ _ _ _ mem),yes⟩

/-- Even if the program for *every* threshold is public, any list of fewer
than n proposed transitions can all be wrong for one fixed possible table. -/
def resists (P : ℕ → Program A) (k n : ℕ) :=
  ∀ E : Finset ℕ, E.card < n →
    ∃ x < n, ∃ T : Finset A, T.card ≤ k ∧ x ∉ E ∧
      (∀ j, (P j).out T = true ↔ j ≤ x) ∧
      (∀ i ∈ E, (P i).out T = (P (i+1)).out T)

theorem feedback {M : ℕ → Finset A} (c : catalog M ps (range n))
    (small : ∀ i < n, (M i).card ≤ k) :
    ∃ P : ℕ → Program A, (∀ j, (P j).fits ps) ∧ resists P k n := by
  obtain ⟨P,ok,spec⟩ := extend c
  refine ⟨P,ok,fun E few => ?_⟩
  have miss : ¬range n ⊆ E := fun sub => few.not_ge ((card_range n).symm.le.trans (card_le_card sub))
  obtain ⟨x,hx,out⟩ := not_subset.mp miss
  have lt := mem_range.mp hx
  refine ⟨x,lt,M x,small x lt,out,fun j => spec j x lt,fun i hi => ?_⟩
  have ne : i ≠ x := fun e => out (e ▸ hi)
  apply Bool.eq_iff_iff.mpr
  rw [spec i x lt,spec (i+1) x lt]
  omega

theorem digit_feedback (ps : List ℕ) (b : ℕ) (pos : 0 < b) :
    ∃ P : ℕ → Program (ℕ × ℕ), (∀ j, (P j).fits ps) ∧
      resists P (score ps*b) (b^score ps) :=
  feedback (compares ps pos) (fun _ _ => table_size ..)

theorem or_feedback (ps : List ℕ) (k : ℕ) :
    ∃ P : ℕ → Program (List Bool), (∀ j, (P j).fits ps) ∧
      resists P k ((ps.sum+k).choose ps.sum) := by
  obtain ⟨M,small,c⟩ := binomial ps k
  exact feedback c small


/-- At the same storage bound, each of two changes of schedule
strictly increases the number of possible transitions. -/
theorem four_queries :
    (∃ P : ℕ → Program (ℕ × ℕ), (∀ j, (P j).fits [1,1,1,1]) ∧ resists P 1920 (2^105)) ∧
    ((4*1920+1)^score [2,2] < 2^105) ∧
    (∃ P : ℕ → Program (ℕ × ℕ), (∀ j, (P j).fits [2,2]) ∧ resists P 1920 (2^56)) ∧
    ((4*1920+1)^score [4] < 2^56) := by
  obtain ⟨P,ok,h⟩ := digit_feedback [2,2] 128 (by decide)
  refine ⟨digit_feedback [1,1,1,1] 128 (by decide),by decide,⟨P,ok,?_⟩,by decide⟩
  intro E few
  obtain ⟨x,lt,T,small,rest⟩ := h E few
  exact ⟨x,lt,T,small.trans (by decide),rest⟩

end Knowing.Comparison
