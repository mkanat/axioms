import Knowing.JointKey
import Knowing.ThinSets

/-! # Forcing every sampled tuple of edges with a single small set -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Cslib.Combinatorics.BernoulliSubset Patterns

abbrev Edge (n : ℕ) := Fin n × Fin n
abbrev Choice (n : ℕ) := Finset (Fin n) → Prop

/-- A fixed list of allowed vertex sets. The inputs include the diagonal. -/
def gate {Ω : Type} {n : ℕ} (F : Choice n) (f : Edge n → Ω → Prop) (x : Ω) :=
  ∃ U, F U ∧ ∀ e ∈ U ×ˢ U, f e x

variable {X I : Type} [DecidableEq X] [Fintype X] [Fintype I]
    {n r t d K h D q : ℕ} {P : I → Finset X} {f : Edge n → Test X}

theorem gate_mono {Ω : Type} {g f : Edge n → Ω → Prop} {F : Choice n}
    {x y : Ω} (le : ∀ e, f e x → g e y) : gate F f x → gate F g y := by
  rintro ⟨U,hu,ok⟩
  exact ⟨U,hu,fun e he => le e (ok e he)⟩

theorem edges_le (U : Finset (Fin n)) : (U ×ˢ U).card ≤ n^2 := by
  have le : U.card ≤ n := by simpa using card_le_univ U
  rw [card_product,sq]
  exact Nat.mul_le_mul le le

def localKeys (a : Noise D) (h d r : ℕ) (f : Edge n → Test X) (W : Finset X) :=
  ∀ U : Finset (Fin n), U.card ≤ 2*r → allTrue f (U ×ˢ U) W →
    hasKey a.p h ((3:ℝ)^h*a.eps) d (allTrue f (U ×ˢ U)) W

theorem all_local (a : Noise D) (flat : Flat P q D) (scale : K*a.R ≤ q) (pos : 0 < K)
    (good : ∀ i, narrow t (f i)) (le : t ≤ d) (twice : 2*d ≤ D)
    (r : ℕ) (cap : n^2 < 2^h) :
    ∃ A : Finset I, K^d * A.card ≤ (n+2*r).choose (2*r) * (3^h * loss I) ∧
      ∀ i, i ∉ A → localKeys a h d r f (P i) := by
  let S := small (univ : Finset (Fin n)) (2*r)
  have bound : S.card ≤ (n+2*r).choose (2*r) := by
    simpa using Probes.count_small (univ : Finset (Fin n)) (2*r)
  choose bad cost ok using fun U : Finset (Fin n) =>
    joint a flat scale pos good le twice (U ×ˢ U) h ((edges_le U).trans cap.le)
  refine ⟨S.biUnion bad,?_,?_⟩
  · apply (Nat.mul_le_mul_left _ card_biUnion_le).trans
    rw [mul_sum]
    exact (sum_le_sum fun U _ => cost U).trans
      (by rw [sum_const,smul_eq_mul]; exact Nat.mul_le_mul_right _ bound)
  intro i clean U hu yes
  exact ok U i (fun badU => clean (mem_biUnion.mpr
    ⟨U,mem_small.mpr ⟨subset_univ _,hu⟩,badU⟩)) yes

omit [Fintype I] in
theorem localKeys.tuples {a : Noise D} {W : Finset X} {U : Finset (Fin n)}
    (key : localKeys a h d r f W) (yes : allTrue f (U ×ˢ U) W) :
    handles (fun e => force a.p h ((3:ℝ)^h*a.eps) (f e)) (U ×ˢ U) (small W d) r := by
  intro z hz
  let S := (univ.image fun j => (z j).1) ∪ (univ.image fun j => (z j).2)
  have size : S.card ≤ 2*r := by
    unfold S
    apply (card_union_le ..).trans
    rw [two_mul]
    exact Nat.add_le_add (card_image_le.trans (by simp)) (card_image_le.trans (by simp))
  have sub : S ⊆ U := by
    intro x hx
    rcases mem_union.mp hx with b|b <;> obtain ⟨j,_,rfl⟩ := mem_image.mp b
    · exact (mem_product.mp (hz j)).1
    exact (mem_product.mp (hz j)).2
  obtain ⟨T,st,ct,ft⟩ := key S size (fun e he => yes e (product_subset_product sub sub he))
  refine ⟨T,mem_small.mpr ⟨st,ct⟩,fun j =>
    extend_force a.pos.le a.one ft (fun Y ok => ok (z j) ?_)⟩
  exact mem_product.mpr ⟨mem_union_left _ (mem_image_of_mem _ (mem_univ j)),
    mem_union_right _ (mem_image_of_mem _ (mem_univ j))⟩

end Knowing.Packing.Smaller
