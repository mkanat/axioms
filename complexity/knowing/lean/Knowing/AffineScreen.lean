import Knowing.PublicFilter
import Mathlib.Tactic.Abel
import Mathlib.Algebra.Group.Pi.Basic
import Mathlib.Data.Fintype.Prod

/-! # Generating public filters with affine functions of binary words -/

noncomputable section
namespace Knowing.PublicFilter
open Finset
open scoped Classical

variable {X Ω I G : Type}

section
variable [AddCommGroup Ω] [AddCommGroup G]

def centered (f : Ω → G) (hf : Function.Surjective f)
    (add : ∀ a b, f (a+b) = f a+f b) :
    Ω ≃ G × {w // f w = 0} := by
  choose g hg using hf
  have sub (a b : Ω) : f (a-b) = f a-f b := by
    rw [eq_sub_iff_add_eq,← add,sub_add_cancel]
  exact {
    toFun := fun w => (f w,⟨w-g (f w),by rw [sub,hg,sub_self]⟩)
    invFun := fun z => z.2.val+g z.1
    left_inv := fun w => sub_add_cancel _ _
    right_inv := by
      intro z
      have h : f (z.2.val+g z.1) = z.1 := by rw [add,z.2.property,hg,zero_add]
      exact Prod.ext h (Subtype.ext (by dsimp; rw [h,add_sub_cancel_right])) }

theorem uniform [Fintype Ω] [Fintype G] (f : Ω → G)
    (hf : Function.Surjective f) (add : ∀ a b, f (a+b) = f a+f b) :
    Fintype.card G * #(univ.filter (fun w => f w = 0)) = Fintype.card Ω := by
  rw [Fintype.card_congr (centered f hf add), Fintype.card_prod, Fintype.card_subtype]
end

abbrev Draw (I G : Type) := G × (I → G)

variable [AddCommGroup G]

def affine (x : Finset I) (w : Draw I G) := w.1 + ∑ i ∈ x, w.2 i

theorem affine_add (x : Finset I) (w v : Draw I G) :
    affine x (w+v) = affine x w+affine x v := by
  simp only [affine,Prod.fst_add, Prod.snd_add, Pi.add_apply,sum_add_distrib]
  abel

theorem onto (x : Finset I) : Function.Surjective (affine (G:=G) x) :=
  fun b => ⟨(b,0),by simp [affine]⟩

def joint (x y : Finset I) (w : Draw I G) := (affine x w,affine y w)

theorem separate {x y : Finset I} {i : I} (hx : i ∈ x) (hy : i ∉ y) (a b : G) :
    ∃ w : Draw I G, joint x y w = (a,b) := by
  refine ⟨(b,fun j => if i=j then a-b else 0), ?_⟩
  simp [joint,affine,hx,hy]

theorem onto_pair {x y : Finset I} (h : x ≠ y) :
    Function.Surjective (joint (G:=G) x y) := by
  rintro ⟨a,b⟩
  have diff : ∃ i, ¬(i ∈ x ↔ i ∈ y) := by
    by_contra! c
    exact h (Finset.ext c)
  obtain ⟨i,hi⟩ := diff
  by_cases hx : i ∈ x
  · exact separate hx (by tauto : i ∉ y) a b
  obtain ⟨w,e⟩ := separate (by tauto : i ∈ y) hx b a
  exact ⟨w,congrArg Prod.swap e⟩


/-- Keep the zero fiber, after any injective encoding in binary. With
G the bit vectors of length k, a draw uses (|I|+1)k public bits. -/
def linear [Fintype G] [Fintype I] (e : X → Finset I) (inj : Function.Injective e) :
    Screen X (Draw I G) (Fintype.card G) where
  pass x := univ.filter (fun w => affine (e x) w = 0)
  pos := Fintype.card_pos
  one x := uniform _ (onto _) (affine_add _)
  two x y h := by
    have pair : ∀ a b : Draw I G, joint (e x) (e y) (a+b) =
        joint (e x) (e y) a + joint (e x) (e y) b :=
      fun _ _ => Prod.ext (affine_add _ _ _) (affine_add _ _ _)
    have exact_two := uniform _ (onto_pair (inj.ne h)) pair
    rw [Fintype.card_prod G G, ← sq] at exact_two
    refine le_trans ?_ exact_two.le
    apply Nat.mul_le_mul_left
    apply card_le_card
    intro w hw
    simpa [joint,Prod.ext_iff] using hw

end Knowing.PublicFilter
