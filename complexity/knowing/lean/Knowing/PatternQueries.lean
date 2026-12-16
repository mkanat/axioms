import Knowing.PatternSize
import Knowing.PatternBase

/-!
# Testing one bit of an arbitrary succinct answer pattern

The pattern machine receives a width, a position and a label. It has
time polynomial in the width. It has no access to the batch. The label
is the hash of the output of an accepted witness.
-/

noncomputable section
namespace Knowing
open Blocks Fast Batch Hash Finset
open scoped Classical

namespace Fast

variable {I : Type} {e : I → Word} {r : I → ℕ}
  {T U : I → Type} [∀ i, Code (T i)] [∀ i, Fintype (T i)]
  [∀ i, Code (U i)] [∀ i, Fintype (U i)]
  {v : ∀ i, Finset (U i) → Bool} {f : ∀ i, Finset (U i) → Finset (T i)} {H : Patterns}

theorem Small.patternQuery (s : Small e U) (valid : Point e v) (read : Point e f)
    (fast : Point unary H) (clk : E e r)
    {a : ∀ i, PatternInput (T i) (r i)} (data : E e a) :
    NPTest e (fun i => ∃ w, v i w = true ∧
      H (r i) ((a i).2,value (a i).1 (f i w)) = true) := by
  let Y := fun i => Finset (U i)
  have w := inner e Y
  have good := (valid.up Y).eval w
  have label := (clk.up Y).label (data.fst.up Y) ((read.up Y).eval w)
  have pred := ((fast.pull r clk.write).up Y).eval ((data.snd.up Y).pair label)
  exact s.guess (f:=fun i w => v i w = true ∧
    H (r i) ((a i).2,value (a i).1 (f i w)) = true) (good.test.and pred.test)

abbrev allInputs (T : I → Type) (x : widthArg I) := PatternInput (T x.1) x.2

abbrev queryInput (e : I → Word) (T : I → Type) [∀ i, Code (T i)] [∀ i, Fintype (T i)] :=
  extra (widthInput e) (allInputs T)

theorem Small.compilePatterns (d : Small e T) (s : Small e U)
    (valid : Point e v) (read : Point e f) (fast : Point unary H) :
    ∃ q : Sigma (allInputs T) → Word, E (queryInput e T) q ∧
      (∀ i k c z, Book.counter (q ⟨⟨i,k⟩,c,z⟩) = true ↔
        ∃ w, v i w = true ∧ H k (z,value c (f i w)) = true) ∧
      ∃ b, Sized (widthInput e) b ∧ ∀ i k c z,
        (q ⟨⟨i,k⟩,c,z⟩).length ≤ b ⟨i,k⟩ := by
  let R := fun _ : I => ℕ
  let A := allInputs T
  have h := inner e R
  have dom : Small (queryInput e T) (fun x => U x.1.1) := (s.sets.up R).up A
  obtain ⟨q,cost,eq⟩ := (dom.patternQuery ((valid.up R).up A) ((read.up R).up A)
    fast (h.up A) (inner _ _)).compile
  have dt : Small (widthInput e) (fun x => T x.1) := d.sets.up R
  obtain ⟨_,size,le⟩ := dt.patternBound h
  obtain ⟨b,clk,all⟩ := cost.length_bound.uniform size le
  exact ⟨q,cost,fun i k c z => eq ⟨⟨i,k⟩,c,z⟩,b,clk.bound,
    fun i k c z => all ⟨i,k⟩ (c,z)⟩

theorem Small.patternBatch {q : Sigma (allInputs T) → Word}
    (u : E (queryInput e T) q) (a : E e r) (m : Small e (fun i => Masks (r i))) :
    Point e (fun i (c : T i → Masks (r i)) (z : Masks (r i)) => q ⟨⟨i,r i⟩,c,z⟩) := by
  let C := fun i => T i → Masks (r i)
  let G := fun x : Sigma C => Masks (r x.1)
  have base := ((input e).pair a).write
  have pair := ((inner e C).up G).pair (inner _ _)
  exact Small.tabulate (T:=G) (m.sets.up C)
    (u.pull (fun x : Sigma G => ⟨⟨x.1.1,r x.1.1⟩,x.1.2,x.2⟩) ((((base.up C).up G).pair pair).write))

end Fast
end Knowing
