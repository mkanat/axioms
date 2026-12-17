import Knowing.SliceAtRoot

/-! # Two independent seeds and an outside point -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

variable {L I W : Type} [Field L] [Fintype I] {J b : ℕ} {S : Finset L} {u : L}

abbrev Array2 (J : ℕ) (I L : Type) := Fin J → Fin J → I → L

def score (u : L) (c : Array2 J I L) (s t : L) (v : I → L) :=
  ∑ j : Fin J, (s-u)^j.val *
    ∑ k : Fin J, (t-u)^k.val * ∑ i, c j k i * v i

def Leading (c : Array2 J I L) (a z : Fin J) :=
  (∀ j, j < a → ∀ k i, c j k i = 0) ∧
  (∀ k, k < z → ∀ i, c a k i = 0) ∧ (∃ i, c a z i ≠ 0)

omit [Fintype I] in
theorem leading {c : Array2 J I L} (h : c ≠ 0) : ∃ a z, Leading c a z := by
  let A := univ.filter (fun j => ∃ k i, c j k i ≠ 0)
  have someA : A.Nonempty := by
    by_contra no
    apply h
    funext j k i
    by_contra ne
    exact no ⟨j,mem_filter.mpr ⟨mem_univ _,k,i,ne⟩⟩
  let a := A.min' someA
  let Z := univ.filter (fun k => ∃ i, c a k i ≠ 0)
  have someZ : Z.Nonempty := by
    obtain ⟨k,hk⟩ := (mem_filter.mp (A.min'_mem someA)).2
    exact ⟨k,mem_filter.mpr ⟨mem_univ _,hk⟩⟩
  refine ⟨a,Z.min' someZ,?_,?_,(mem_filter.mp (Z.min'_mem someZ)).2⟩
  · intro j lt k i
    by_contra ne
    exact lt.not_ge (A.min'_le j (mem_filter.mpr ⟨mem_univ _,k,i,ne⟩))
  · intro k lt i
    by_contra ne
    exact lt.not_ge (Z.min'_le k (mem_filter.mpr ⟨mem_univ _,i,ne⟩))

def Enough (S : Finset L) (n : ℕ) (hits : L → L → Prop) :=
  n ≤ (S.filter (fun t => n ≤ (S.filter (fun s => hits s t)).card)).card

/-- Specialize one coordinate at a time. This keeps the first
nonzero coefficient even when all constant coefficients vanish. -/
theorem on_grid {c : Array2 J I L} {a z : Fin J} {v : L → L → I → L}
    (first : Leading c a z) (outside : u ∉ S)
    (left : ∀ i t, Low b (fun s => v s t i))
    (right : ∀ i s, Low b (fun t => v s t i))
    (many : Enough S (J+b) (fun s t => score u c s t (v s t) = 0)) :
    ∑ i, c a z i * v u u i = 0 := by
  let g (k : Fin J) (t : L) := ∑ i, c a k i * v u t i
  let T (t : L) := S.filter (fun s => score u c s t (v s t) = 0)
  let B := S.filter (fun t => J+b ≤ (T t).card)
  refine specialize (f := g) z (S := B)
    (fun hu => outside (mem_filter.mp hu).1) many ?_ ?_ ?_
  · intro k
    apply low_sum (f := fun i t => c a k i * v u t i)
    exact fun i => (right i u).scale _
  · intro k lt t
    simp [g,first.2.1 k lt]
  · intro t ht
    let f (j : Fin J) (s : L) :=
      ∑ k : Fin J, (t-u)^k.val * ∑ i, c j k i * v s t i
    refine specialize (f := f) a (S := T t)
      (fun hu => outside (mem_filter.mp hu).1) (mem_filter.mp ht).2 ?_ ?_ ?_
    · intro j
      apply low_sum (f := fun k s => (t-u)^k.val * ∑ i, c j k i * v s t i)
      intro k
      apply Low.scale
      apply low_sum (f := fun i s => c j k i * v s t i)
      exact fun i => (left i t).scale _
    · intro j lt s
      simp [f,first.1 j lt]
    · exact fun _ h => (mem_filter.mp h).2

end Knowing.CoreGap
