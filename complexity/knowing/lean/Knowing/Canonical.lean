import Knowing.PrefixCount
import Knowing.Numbering

/-!
# Which strings must be listed?

Each proposed output has a*k bits, one row per different projection
and one column per input bit. Bits outside the prefix are zero.
Witnesses for the different rows may be completely nonunique.
-/

noncomputable section
namespace Knowing.Shrink
open Hash Finset
open scoped Classical

variable {k a : ℕ}

abbrev Coordinates (a k : ℕ) := Fin a × Fin k
abbrev StringOf (a k : ℕ) := Finset (Coordinates a k)

def row (x : StringOf a k) (i : Fin a) : Bits k :=
  univ.filter (fun j => (i,j) ∈ x)

def decode (x : StringOf a k) : Prefixes k := univ.image (row x)

/-- Rows in the lexicographic order of their codes. This order is
independent of the chosen extensions. -/
def canonical (s : Prefixes k) (h : s.card = a) : StringOf a k :=
  univ.filter (fun p => p.2 ∈ (Fast.numbering s h p.1).val)

theorem decoded (s : Prefixes k) (h : s.card = a) : decode (canonical s h) = s := by
  let e := (Fast.numbering s h).symm
  have eq (i : Fin a) : row (canonical s h) i = (e.symm i).val := by
    ext j
    simp [row,canonical,e]
  ext p
  constructor
  · intro hp
    obtain ⟨i,_,rfl⟩ := mem_image.mp hp
    rw [eq]
    exact (e.symm i).property
  intro hp
  exact mem_image.mpr ⟨e ⟨p,hp⟩,mem_univ _,(eq _).trans (congrArg Subtype.val
    (e.symm_apply_apply _))⟩

variable (S : Prefixes k) (t : Bits k)

/-- Existential relation. A set of a distinct rows is supplied by its
explicit list, with a satisfying completion for each row. -/
def Project (a : ℕ) (x : StringOf a k) :=
  ∃ s : Prefixes k, ∃ h : s.card = a, x = canonical s h ∧
    ∀ p ∈ s, ∃ y ∈ S, y ∩ t = p

theorem project_iff {x : StringOf a k} :
    Project S t a x ↔ ∃ s ⊆ active S t, ∃ h : s.card = a, x = canonical s h := by
  unfold Project
  constructor
  · rintro ⟨s,h,e,v⟩
    exact ⟨s,fun p hp => mem_image.mpr (v p hp),h,e⟩
  rintro ⟨s,sub,h,e⟩
  exact ⟨s,h,e,fun _ hp => mem_image.mp (sub hp)⟩

theorem unique (h : (active S t).card = a) (x : StringOf a k) :
    Project S t a x ↔ x = canonical (active S t) h := by
  rw [project_iff]
  constructor
  · rintro ⟨s,sub,h',e⟩
    obtain rfl := eq_of_subset_of_card_le sub (h.trans h'.symm).le
    exact e
  exact fun e => ⟨active S t,Subset.rfl,h,e⟩

abbrev Propose (k : ℕ) := Bits k → (a : ℕ) → Finset (StringOf a k)

def ListsUnique (P : Propose k) :=
  ∀ t a y, (∀ x, Project S t a x ↔ x = y) → y ∈ P t a

def parse (P : Propose k) : Lists k := fun t a => (P t a).image decode

theorem parse_ok {P : Propose k} (h : ListsUnique S P) : Correct S (parse P) :=
  fun t => mem_image.mpr ⟨_,h t _ _ (unique S t rfl),decoded _ _⟩

theorem parse_width {P : Propose k} {w : ℕ} (h : ∀ t a, (P t a).card ≤ w) :
    Width (parse P) w := fun t a => card_image_le.trans (h t a)

variable {m : ℕ}

abbrev Oracle (k m : ℕ) :=
  Bits k → (a : ℕ) → Reply (Coordinates a k) (Batch.Masks m)

/-- These are m SAT questions, even though a string has a*k bits. -/
def truth (a : ℕ) (c : Coordinates a k → Batch.Masks m) (i : Fin m) : Bool :=
  decide (∃ x, Project S t a x ∧ Batch.parity x (fun j => c j i) = true)

def Compares (o : Oracle k m) : Prop := ∀ t a c, o t a c ≠ truth S t a c

def predict (o : Oracle k m) : Propose k := fun t a => outputs (o t a)

theorem predicts {o : Oracle k m} (ok : Compares S o) : ListsUnique S (predict o) := by
  intro t a y single
  apply (shortlist _).2
  intro c eq
  apply ok t a c
  rw [eq]
  funext i
  rw [queries]
  exact Bool.eq_iff_iff.mpr (by simp [truth,single])

theorem limit_width (o : Oracle k m) : Width (parse (predict o)) ((2^m)^2) := by
  apply parse_width
  intro t a
  rw [← labels]
  exact (shortlist _).1

end Knowing.Shrink
