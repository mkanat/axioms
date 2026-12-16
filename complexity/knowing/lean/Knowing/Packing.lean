import Knowing.Crossing
import Mathlib.Data.Fintype.Powerset

/-!
# A packing bound for an arbitrary relation of legal signs

Use a fixed legal sign pattern as the origin. A word is the set of positions
that differ from the origin. The difference family does not depend on that
choice. For a translate of a binary linear code it is the code itself.
-/

noncomputable section
namespace Knowing.Signs
open Finset
open scoped Classical

variable {V : Type} [Fintype V]

def word (x : V → ℝ) := univ.filter (fun j => x j < 0)
def changes (x y : Finset V) := univ.filter (fun j => ¬(j ∈ x ↔ j ∈ y))

def block (C : Set (V → ℝ)) (i : V) := univ.filter (together C i)

theorem changes_eq {C : Set (V → ℝ)} (mix : Mix C) (one : (fun _ => (1:ℝ)) ∈ C)
    {i : V} (neg : ∃ x ∈ C, x i < 0) :
    ∃ a ∈ C, ∃ b ∈ C, regular a ∧ regular b ∧ changes (word a) (word b) = block C i := by
  obtain ⟨a,ha,b,hb,ra,rb,h⟩ := crossing mix one neg
  refine ⟨a,ha,b,hb,ra,rb,?_⟩
  ext j
  have aux {u : ℝ} (n : u ≠ 0) : u < 0 ↔ ¬0 < u :=
    ⟨fun l => not_lt.mpr l.le,fun l => lt_of_le_of_ne (not_lt.mp l) n⟩
  simp only [changes,word,block,mem_filter,mem_univ,true_and,aux (ra j),aux (rb j),
    not_iff_not,h,not_not]

def blocks (C : Set (V → ℝ)) :=
  (univ.filter (fun i => ∃ x ∈ C, x i < 0)).image (block C)

theorem self_mem (C : Set (V → ℝ)) (i : V) : i ∈ block C i :=
  mem_filter.mpr ⟨mem_univ _,fun _ _ => rfl⟩

theorem same_block {C : Set (V → ℝ)} {i j k : V} (h : k ∈ block C i) (g : k ∈ block C j) :
    block C i = block C j := by
  have e : together C i j := fun x h₁ =>
    ((mem_filter.mp h).2 x h₁).trans ((mem_filter.mp g).2 x h₁).symm
  ext a
  simp only [block,mem_filter,mem_univ,true_and]
  exact ⟨fun d x hx => (e x hx).symm.trans (d x hx),fun d x hx => (e x hx).trans (d x hx)⟩

def Packing (D : Set (Finset V)) (p : ℕ) :=
  ∀ F : Finset (Finset V), (∀ b ∈ F, b.Nonempty ∧ b ∈ D) →
    (∀ b ∈ F, ∀ c ∈ F, ∀ i ∈ b, i ∈ c → b = c) → F.card ≤ p

def code (C : Set (V → ℝ)) (w : Finset V) := w.image (block C)

theorem decode {C : Set (V → ℝ)} {x : V → ℝ} (hx : x ∈ C) (i : V) :
    i ∈ word x ↔ block C i ∈ code C (word x) := by
  constructor
  · exact fun hi => mem_image_of_mem _ hi
  intro h
  obtain ⟨j,hj,eq⟩ := mem_image.mp h
  have e : together C j i := (mem_filter.mp (eq.symm ▸ self_mem C i : i ∈ block C j)).2
  exact mem_filter.mpr ⟨mem_univ _,e x hx ▸ (mem_filter.mp hj).2⟩

def covered (C : Set (V → ℝ)) :=
  univ.filter (fun w => ∃ x ∈ C, regular x ∧ word x = w)

theorem packing_bound {D : Set (Finset V)} {p : ℕ} (pack : Packing D p)
    {C : Set (V → ℝ)} (mix : Mix C) (one : (fun _ => (1:ℝ)) ∈ C)
    (diff : ∀ a ∈ C, ∀ b ∈ C, regular a → regular b → changes (word a) (word b) ∈ D) :
    (covered C).card ≤ 2^p := by
  have le : (blocks C).card ≤ p := by
    apply pack
    · intro b hb
      obtain ⟨i,hi,rfl⟩ := mem_image.mp hb
      obtain ⟨x,hx,y,hy,rx,ry,e⟩ := changes_eq mix one (mem_filter.mp hi).2
      exact ⟨⟨i,self_mem C i⟩,e ▸ diff x hx y hy rx ry⟩
    · intro b hb c hc i h₁ h₂
      obtain ⟨j,_,rfl⟩ := mem_image.mp hb
      obtain ⟨k,_,rfl⟩ := mem_image.mp hc
      exact same_block h₁ h₂
  have size : ((blocks C).powerset).card ≤ 2^p := by
    rw [card_powerset]
    exact Nat.pow_le_pow_right (by decide) le
  refine le_trans (card_le_card_of_injOn (code C) ?_ ?_) size
  · intro w hw
    obtain ⟨x,hx,_,rfl⟩ := (mem_filter.mp hw).2
    apply mem_powerset.mpr
    intro b hb
    obtain ⟨i,hi,rfl⟩ := mem_image.mp hb
    exact mem_image_of_mem _ (mem_filter.mpr ⟨mem_univ _,x,hx,(mem_filter.mp hi).2⟩)
  · intro w hw v hv e
    obtain ⟨x,hx,_,rfl⟩ := (mem_filter.mp hw).2
    obtain ⟨y,hy,_,rfl⟩ := (mem_filter.mp hv).2
    ext i
    rw [decode hx,decode hy,e]

end Knowing.Signs
