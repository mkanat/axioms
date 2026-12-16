import Knowing.PatternCost
import Knowing.TruthTable

/-!
# Bounded approximability as one forbidden pattern per set of positions

The positions are distinct. The strings at them need not be distinct.
We order positions, submit the corresponding list, then put the bits of
the excluded answer sheet back at exactly those positions.
-/

noncomputable section
open Computability
namespace Knowing
open Blocks Hash Fast Finset
open scoped Classical

def Excludes (D : Word → Bool) (h : ℕ) (f : List Word → Word) :=
  ∀ l : List Word, l.length = h → (f l).length = h ∧ f l ≠ l.map D

def BoundedApprox (D : Word → Bool) :=
  ∃ h : ℕ, 0 < h ∧ ∃ f, E encodeBitChunks f ∧ Excludes D h f

namespace Patterns
variable {n h : ℕ} {D : Word → Bool} {f : List Word → Word}

def atPos (s : Bits n) (j : Fin s.card) := (numbering s rfl j).val

theorem atPos_inj (s : Bits n) : Function.Injective (atPos s) :=
  Subtype.val_injective.comp (numbering s rfl).injective

def project (l : List Word) (s : Bits l.length) :=
  List.ofFn (fun j => l.get (atPos s j))

def scatter (s : Bits n) (w : Word) :=
  (univ.filter (fun j : Fin s.card => w.getD j.val false)).image (atPos s)

theorem scatter_sub (s : Bits n) (w : Word) : scatter s w ⊆ s := by
  intro i hi
  obtain ⟨j,_,rfl⟩ := mem_image.mp hi
  exact (numbering s rfl j).property

theorem read_scatter (s : Bits n) (w : Word) (j : Fin s.card) :
    atPos s j ∈ scatter s w ↔ w.getD j.val false = true := by
  simp [scatter,(atPos_inj s).eq_iff]

def truth (D : Word → Bool) (l : List Word) : Bits l.length :=
  univ.filter (fun j => D (l.get j))

@[simp] theorem mem_truth (l : List Word) (j : Fin l.length) :
    j ∈ truth D l ↔ D (l.get j) = true := by simp [truth]

theorem truth_word (l : List Word) :
    assignment (truth D l) = l.map D := by
  apply List.ext_getElem
  · simp [assignment]
  intro i _ hi
  simp [assignment]

theorem excludes_truth (ok : Excludes D h f) (l : List Word) (s : Bits l.length)
    (sz : s.card = h) :
    s ∩ truth D l ≠ scatter s (f (project l s)) := by
  obtain ⟨len,wrong⟩ := ok (project l s) (by simp [project,sz])
  intro eq
  apply wrong
  apply List.ext_getElem
  · rw [len,List.length_map,project,List.length_ofFn,sz]
  intro j hj _
  let b : Fin s.card := ⟨j,by omega⟩
  have sub : atPos s b ∈ s := (numbering s rfl b).property
  have test := read_scatter s (f (project l s)) b
  rw [← eq,mem_inter,mem_truth,and_iff_right sub] at test
  have bit := Bool.eq_iff_iff.mpr test.symm
  change (f (project l s)).getD j false = _ at bit
  rw [List.getD_eq_getElem?_getD,List.getElem?_eq_getElem hj] at bit
  simpa [b,project] using bit

def subsets (l : List Word) (h : ℕ) :=
  (small (univ : Bits l.length) h).filter (fun s => s.card = h)

@[simp] theorem mem_subsets {l : List Word} {s : Bits l.length} :
    s ∈ subsets l h ↔ s.card = h := by simp [subsets,mem_small]; omega

def forbidden (f : List Word → Word) (l : List Word) (h : ℕ) : Rules (Fin l.length) :=
  (subsets l h).image (fun s => (s,scatter s (f (project l s))))

theorem complete (f : List Word → Word) (l : List Word) (h : ℕ) :
    Covers (forbidden f l h) h := by
  intro s sz
  exact ⟨_,scatter_sub _ _,mem_image_of_mem _ (mem_subsets.mpr sz)⟩

theorem safe (ok : Excludes D h f) (l : List Word) : truth D l ∈ answers (forbidden f l h) univ := by
  refine mem_filter.mpr ⟨mem_powerset.mpr (subset_univ _),?_⟩
  intro p hp _
  obtain ⟨s,hs,rfl⟩ := mem_image.mp hp
  intro bad
  apply excludes_truth ok _ _ (mem_subsets.mp hs)
  refine Eq.trans ?_ bad
  ext
  simp

end Patterns
end Knowing
