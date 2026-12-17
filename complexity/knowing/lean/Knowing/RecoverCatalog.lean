import Knowing.RouteJoin

/-! # All heavily obstructed requests lie on short lists of roots -/

noncomputable section
namespace Knowing.CoreGap
open Finset
open scoped Classical

open Polynomial
variable {L V W I : Type} [DecidableEq I] [Fintype I]
  [DecidableEq L] [DecidableEq V] {S : Finset L}

theorem busy_layer {m : ℕ} {tags : I → W → L → L → V} {x : W}
    {T : Finset (Position I L V)}
    (hits : Fintype.card I * m < (catalog S tags x ∩ T).card) :
    ∃ i, m < (locations S (tags i) x ∩ T.image Prod.snd).card := by
  by_contra! thin
  let U (i : I) := locations S (tags i) x ∩ T.image Prod.snd
  have bound := card_le_card (show catalog S tags x ∩ T ⊆
      univ.biUnion (fun i => (U i).image (Prod.mk i)) by
    intro y hy
    obtain ⟨inRow,inT⟩ := mem_inter.mp hy
    obtain ⟨i,_,e⟩ := mem_biUnion.mp inRow
    obtain ⟨z,hz,rfl⟩ := mem_image.mp e
    exact mem_biUnion.mpr ⟨i,mem_univ _,mem_image.mpr
      ⟨z,mem_inter.mpr ⟨hz,mem_image.mpr ⟨_,inT,rfl⟩⟩,rfl⟩⟩)
  rw [pile U] at bound
  have cost := sum_le_sum (s := univ) (fun i _ => thin i)
  rw [sum_const,card_univ,smul_eq_mul] at cost
  exact hits.not_ge (bound.trans cost)

variable [Field L] [Fintype L] {h d r K J : ℕ} {u : L}

/-- The polynomials are chosen from T before the obstructed word x
is known. Enumerating all their roots gives at most |I| (K−1) names. -/
theorem recover (part : I → Fin r → Bool) (entry : W → Fin r → L → L) (key : W → L)
    (outside : u ∉ S) (base : 0 < h) (size : K ≤ h^r)
    (low : ∀ x i, Low d (entry x i)) (root : ∀ x i, entry x i u = key x ^ (h^i.val))
    (T : Finset (Position I L (Fin r → L))) (small : T.card < J*(J*K)) :
    ∃ f : I → L[X], (∀ i, f i ≠ 0 ∧ (f i).natDegree < K) ∧
      ∀ x, Fintype.card I * (2*(J+r*(h*d))*S.card) <
          (catalog S (layer part entry) x ∩ T).card → ∃ i, (f i).eval (key x) = 0 := by
  have fine : (T.image Prod.snd).card < J*(J*K) := card_image_le.trans_lt small
  have each (i : I) := (hybrid_powers (part i) base size low root).decode outside _ fine
  choose f valid using each
  refine ⟨f,fun i => ⟨(valid i).1,(valid i).2.1⟩,?_⟩
  intro x hx
  obtain ⟨i,hi⟩ := busy_layer hx
  exact ⟨i,(valid i).2.2 x (frequent _ _ hi)⟩

end Knowing.CoreGap
