import Knowing.ParityCorrection

/-! # Every setting of the profile edges has equally many completions -/

noncomputable section
namespace Knowing.GraphCode
open Finset
open scoped Classical

namespace Parity

variable {V I : Type} [Fintype V] {U : V → I → F} {b : V → Fin 5}

abbrev Active (b : V → Fin 5) := { p : V × V // flow b p.1 p.2 }
abbrev Setting (b : V → Fin 5) := Active b → F

def read (b : V → Fin 5) (A : V → V → F) : Setting b :=
  fun p => A p.val.1 p.val.2

theorem pad_all (h : Rich b U) (p : Setting b) :
    ∃ D : V → V → F, Simple D ∧ (∀ x i, evaluate U (D x) i = 0) ∧ read b D = p := by
  choose corr simple null single using fun e : Active b => correction h e.property
  let D : V → V → F := fun x y => ∑ e, p e*corr e x y
  refine ⟨D,⟨?_,?_⟩,?_,?_⟩
  · exact fun x y => sum_congr rfl fun e _ => congrArg (p e * ·) ((simple e).symm x y)
  · intro x
    exact sum_eq_zero fun e _ => by rw [(simple e).diag,mul_zero]
  · intro x i
    unfold evaluate D
    simp_rw [sum_mul]
    rw [sum_comm]
    apply sum_eq_zero
    intro e _
    simp only [mul_assoc,← mul_sum]
    exact mul_eq_zero_of_right _ (null e x i)
  funext e
  change (∑ a, p a * corr a e.val.1 e.val.2) = p e
  rw [sum_eq_single e]
  · rw [single e _ _ e.property,ite_eq_left ⟨rfl,rfl⟩,mul_one]
  · intro a _ ne
    have diff : ¬(e.val.1 = a.val.1 ∧ e.val.2 = a.val.2) :=
      fun t => ne (Subtype.ext (Prod.ext t.1 t.2)).symm
    rw [single a _ _ e.property,ite_eq_right diff,mul_zero]
  simp

def Fiber (b : V → Fin 5) (U T : V → I → F) (p : Setting b) :=
  {A : V → V → F // Simple A ∧ (∀ x, evaluate U (A x) = T x) ∧ read b A = p}

theorem shifted {T : V → I → F} {p q : Setting b}
    {D : V → V → F} (s : Simple D) (n : ∀ x i, evaluate U (D x) i = 0)
    (e : read b D = p + q) (A : Fiber b U T p) :
    Simple (A.val+D) ∧ (∀ x, evaluate U ((A.val+D) x) = T x) ∧ read b (A.val+D) = q := by
  obtain ⟨a,t,r⟩ := A.property
  refine ⟨⟨?_,?_⟩,?_,?_⟩
  · intro x y
    exact congrArg₂ (·+·) (a.symm x y) (s.symm x y)
  · intro x
    change A.val x x + D x x = 0
    rw [a.diag,s.diag,add_zero]
  · intro x
    funext i
    have z := n x i
    have w := congrFun (t x) i
    unfold evaluate at *
    simp only [Pi.add_apply,add_mul,sum_add_distrib,w,z,add_zero]
  change read b A.val + read b D = q
  rw [r,e,← add_assoc]
  have z : p+p=0 := funext fun x => twice _
  rw [z,zero_add]

theorem same_size (h : Rich b U) (T : V → I → F) (p q : Setting b) :
    Nonempty (Fiber b U T p ≃ Fiber b U T q) := by
  obtain ⟨D,s,n,e⟩ := pad_all h (p+q)
  have invol (A : V → V → F) : A+D+D=A := by
    funext x y
    simp [add_assoc,twice]
  refine ⟨⟨fun A => ⟨_,shifted s n e A⟩,fun A => ⟨_,shifted s n (e.trans (add_comm p q)) A⟩,
    fun A => Subtype.ext (invol _),fun A => Subtype.ext (invol _)⟩⟩

end Parity

end Knowing.GraphCode
