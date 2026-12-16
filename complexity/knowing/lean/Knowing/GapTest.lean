import Knowing.GapMasks

/-! # How a promise verifier supplies a partial matching -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {I N : Type} [Fintype N]

abbrev Test (N : Type) := (N → Bool) → (N → Bool) → Prop

def diagonal (V : Test N) (σ : Equiv.Perm N) :=
  univ.filter fun x => V x (move σ x)

def Sound (V : Test N) (σ : Equiv.Perm N) (k : ℕ) :=
  ∀ x y, V x y → mismatch (move σ x) y ≤ k

def Separates (C : Finset (I → Bool)) (E : (I → Bool) → N → Bool) (k : ℕ) :=
  ∀ x ∈ C, ∀ y ∈ C, mismatch (E x) (E y) ≤ k → x = y

def Preserves (C : Finset (I → Bool)) (ρ : Equiv.Perm I) :=
  ∀ u, move ρ u ∈ C ↔ u ∈ C

def checked (V : Test N) (σ : Equiv.Perm N) (C : Finset (I → Bool))
    (E : (I → Bool) → N → Bool) (ρ : Equiv.Perm I) (a : N → Bool) : Test I :=
  fun u v => u ∈ C ∧ v ∈ C ∧
    V (toggle a (E u)) (move σ (toggle a (E (move ρ.symm v))))

/-- This expression contains only support data. It imposes no relation
between the number of completions at two different inputs. -/
def PartialMatch (F : Test I) (ρ : Equiv.Perm I) (A : Finset (I → Bool)) :=
  ∀ u v, F u v ↔ u ∈ A ∧ v = move ρ u

theorem undo (ρ : Equiv.Perm I) (u : I → Bool) : move ρ.symm (move ρ u) = u := by
  funext i
  simp [move]

variable {V : Test N} {σ : Equiv.Perm N} {C : Finset (I → Bool)}
  {E : (I → Bool) → N → Bool} {ρ : Equiv.Perm I} {k : ℕ}

theorem extract_matching (sound : Sound V σ k) (sep : Separates C E k)
    (stable : Preserves C ρ) (a : N → Bool) :
    PartialMatch (checked V σ C E ρ a) ρ (accepted C E (diagonal V σ) a) := by
  have back (v) : move ρ (move ρ.symm v) = v := by simpa using undo ρ.symm v
  intro u v
  constructor
  · rintro ⟨hu,hv,ok⟩
    have close := sound _ _ ok
    rw [same_distance] at close
    have diff := sep u hu _ ((stable _).mp (by rwa [back])) close
    have eq : v = move ρ u := by rw [diff,back]
    rw [← diff] at ok
    exact ⟨mem_filter.mpr ⟨hu,mem_filter.mpr ⟨mem_univ _,ok⟩⟩,eq⟩
  · rintro ⟨ha,rfl⟩
    obtain ⟨hu,hg⟩ := mem_filter.mp ha
    refine ⟨hu,(stable _).mpr hu,?_⟩
    rw [undo]
    exact (mem_filter.mp hg).2

theorem large_match (sound : Sound V σ k) (sep : Separates C E k)
    (stable : Preserves C ρ) {L : ℕ}
    (plenty : Fintype.card (N → Bool) * L ≤ C.card * (diagonal V σ).card) :
    ∃ a A, L ≤ A.card ∧ PartialMatch (checked V σ C E ρ a) ρ A := by
  obtain ⟨a,h⟩ := retain E plenty
  exact ⟨a,_,h,extract_matching sound sep stable a⟩

end Knowing.Routing
