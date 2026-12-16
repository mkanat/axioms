import Knowing.TileGraph

/-! # Choosing a clique from a single accepted input -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

variable {I Y J Z U X : Type} {t : ℕ}
  (d : Slots t I Y) (h : Verifier I Y J Z) (ask : I → Y → Signal X)
  (u v : U) (p : Tile t) (a : I → Y) (z : J → Z)

def chooseV : Roles I J → Vertices t U I Y J Z
  | west i => west (u,firstEnd p (d.slot (i,a i)))
  | east i =>
    let j := (d.perm p).symm i
    east (v,otherEnd p (d.slot (j,a j)))
  | guardV i => guardV (i,p,a i)
  | checkV j => checkV (j,z j)

theorem all_roles (i : Roles I J) : role d (chooseV d u v p a z i) = i := by
  rcases i with i|i|i|i <;> simp [chooseV,role,d.left,tone_other,d.right]

theorem all_checks (ok : ∀ j k, j ≠ k → h.between j (z j) k (z k))
    (out : ∀ j i, h.output j (z j) i (a i)) (i j : Roles I J) (e : i ≠ j) :
    allow d h (chooseV d u v p a z i) (chooseV d u v p a z j) := by
  rcases i with i|i|i|i <;> rcases j with j|j|j|j <;>
    simp [chooseV,allow,d.left,tone_other,d.right,out] at e ⊢
  · rintro rfl
    rfl
  · rintro rfl
    simp
  exact ok i j e

theorem all_pairs (x : Blocks t U → X) (ok : ∀ i, ask i (a i) (x (u,v,p)))
    (i j : Roles I J) : inspect d ask (chooseV d u v p a z i) (chooseV d u v p a z j) x := by
  rcases i with i|i|i|i <;> rcases j with j|j|j|j <;>
    first | exact read_ok d ask u v p a x ok _ _ | trivial

theorem make_clique {x : Blocks t U → X}
    (yes : copies (Blocks t U) (h.test ask) x) : full (role d) (board d h ask x) := by
  obtain ⟨⟨u,v,p⟩,a,⟨z,ok,out⟩,hits⟩ := yes
  refine ⟨chooseV d u v p a z,all_roles d u v p a z,fun i j e => ?_⟩
  exact ⟨by rwa [all_roles,all_roles],all_checks d h u v p a z ok out i j e,
    all_checks d h u v p a z ok out j i e.symm,all_pairs d ask u v p a z x hits i j⟩

end Knowing.Packing
