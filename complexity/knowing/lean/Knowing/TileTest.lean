import Knowing.CliquePad
import Knowing.CubeCount

/-! # Addressing independent positive input tests by pairs of opposite corners -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

variable {I Y J Z U X : Type} {t : ℕ}

/-- One symbol per row. The side constraints on symbols have a verifier
with one choice of type Z for each check in J and only pairwise tests. -/
structure Verifier (I Y J Z : Type) where
  between : J → Z → J → Z → Prop
  output : J → Z → I → Y → Prop

def Verifier.accept (h : Verifier I Y J Z) (a : I → Y) :=
  ∃ z : J → Z, (∀ j k, j ≠ k → h.between j (z j) k (z k)) ∧
    ∀ j i, h.output j (z j) i (a i)

def Verifier.test (h : Verifier I Y J Z) (ask : I → Y → Signal X) : Signal X :=
  fun x => ∃ a, h.accept a ∧ ∀ i, ask i (a i) x

structure Slots (t : ℕ) (I Y : Type) where
  row : Color t → I
  slot : I × Y ↪ Color t
  perm : Tile t → Equiv.Perm I
  left : ∀ i a, row (slot (i,a)) = i
  right : ∀ (p : Tile t) i a, row (slot (i,a) + tone p.1.val) = perm p i

abbrev Blocks (t : ℕ) (U : Type) := U × U × Tile t
abbrev Side (t : ℕ) (U : Type) := U × Point t

variable (d : Slots t I Y) (ask : I → Y → Signal X)

def readPair (l r : Side t U) : Signal (Blocks t U → X) :=
  fun x => ∀ (p : Tile t) i a, l.2 = firstEnd p (d.slot (i,a)) →
    r.2 = otherEnd p (d.slot (i,a)) → ask i a (x (l.1,r.1,p))

theorem read_exact (u v : U) (p : Tile t) (i : I) (a : Y) (x : Blocks t U → X) :
    readPair d ask (u,firstEnd p (d.slot (i,a))) (v,otherEnd p (d.slot (i,a))) x ↔
      ask i a (x (u,v,p)) := by
  refine ⟨fun h => h p i a rfl rfl,?_⟩
  intro h q j b l r
  obtain ⟨rfl,eq⟩ := recover_edge l r
  obtain ⟨rfl,rfl⟩ := Prod.mk.inj (d.slot.injective eq)
  exact h

theorem read_ok (u v : U) (p : Tile t) (a : I → Y) (x : Blocks t U → X)
    (ok : ∀ i, ask i (a i) (x (u,v,p))) (i j : I) :
    readPair d ask (u,firstEnd p (d.slot (i,a i))) (v,otherEnd p (d.slot (j,a j))) x := by
  intro q k b l r
  obtain ⟨_,rfl,eq⟩ := isolated l r
  obtain ⟨rfl,rfl⟩ := Prod.mk.inj (d.slot.injective eq)
  exact ok i

theorem read_input {B : Set (Signal X)} (bits : ∀ i a, ask i a ∈ B) (l r : Side t U) :
    readPair d ask l r ∈ bundle (Blocks t U) B := by
  by_cases e : ∃ p : Tile t, ∃ i a, l.2 = firstEnd p (d.slot (i,a)) ∧
      r.2 = otherEnd p (d.slot (i,a))
  · obtain ⟨p,i,a,h,g⟩ := e
    rcases l with ⟨u,l⟩
    rcases r with ⟨v,r⟩
    dsimp only at h g
    subst l r
    exact .inr ⟨(u,v,p),_,bits i a,funext fun x => propext (read_exact ..)⟩
  refine .inl ⟨True,funext fun x => propext ⟨fun _ => trivial,?_⟩⟩
  exact fun _ p i a h g => False.elim (e ⟨p,i,a,h,g⟩)

end Knowing.Packing
