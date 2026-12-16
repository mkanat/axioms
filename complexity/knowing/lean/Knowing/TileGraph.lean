import Knowing.TileTest

/-! # A multipartite graph for an array of independent copies -/

noncomputable section
namespace Knowing.Packing
open Finset Inversions
open scoped Classical

open Matching

abbrev Four (A B C D : Type) := A ⊕ B ⊕ C ⊕ D
variable {A B C D : Type}
@[match_pattern] abbrev west (a : A) : Four A B C D := .inl a
@[match_pattern] abbrev east (b : B) : Four A B C D := .inr (.inl b)
@[match_pattern] abbrev guardV (c : C) : Four A B C D := .inr (.inr (.inl c))
@[match_pattern] abbrev checkV (d : D) : Four A B C D := .inr (.inr (.inr d))

abbrev Roles (I J : Type) := Four I I I J
abbrev Vertices (t : ℕ) (U I Y J Z : Type) :=
  Four (Side t U) (Side t U) (I × Tile t × Y) (J × Z)

variable {I Y J Z U X : Type} {t : ℕ}
  (d : Slots t I Y) (h : Verifier I Y J Z) (ask : I → Y → Signal X)

def role : Vertices t U I Y J Z → Roles I J
  | west l => west (d.row (tone l.2))
  | east r => east (d.row (tone r.2))
  | guardV g => guardV g.1
  | checkV z => checkV z.1

def allow : Graph (Vertices t U I Y J Z)
  | west l, west r => l.1 = r.1
  | east l, east r => l.1 = r.1
  | guardV g, guardV f => g.2.1 = f.2.1
  | guardV (i,p,a), west l =>
    d.row (tone l.2) = i → l.2 = firstEnd p (d.slot (i,a))
  | guardV (i,p,a), east r =>
    d.row (tone r.2) = d.perm p i → r.2 = otherEnd p (d.slot (i,a))
  | checkV (j,z), checkV (k,w) => h.between j z k w
  | checkV (j,z), guardV (i,_,a) => h.output j z i a
  | _, _ => True

def inspect : Vertices t U I Y J Z → Vertices t U I Y J Z → Signal (Blocks t U → X)
  | west l, east r => readPair d ask l r
  | east r, west l => readPair d ask l r
  | _, _ => fun _ => True

def board (x : Blocks t U → X) : Graph (Vertices t U I Y J Z) :=
  fun v w => role d v ≠ role d w ∧ allow d h v w ∧ allow d h w v ∧ inspect d ask v w x

theorem regular (x : Blocks t U → X) : simple (board d h ask x) := by
  refine ⟨fun v e => e.1 rfl,?_⟩
  rintro v w ⟨diff,u,a,m⟩
  refine ⟨diff.symm,a,u,?_⟩
  rcases v with v|v|v|v <;> rcases w with w|w|w|w <;> exact m

theorem legal {B : Set (Signal X)} (bits : ∀ i a, ask i a ∈ B)
    (v w : Vertices t U I Y J Z) :
    (fun x => board d h ask x v w) ∈ bundle (Blocks t U) B := by
  by_cases yes : role d v ≠ role d w ∧ allow d h v w ∧ allow d h w v
  · obtain ⟨diff,u,a⟩ := yes
    rw [show (fun x => board d h ask x v w) = inspect d ask v w from
      funext fun _ => propext ⟨fun e => e.2.2.2,fun m => ⟨diff,u,a,m⟩⟩]
    rcases v with v|v|v|v <;> rcases w with w|w|w|w <;>
      first | exact read_input d ask bits _ _ | exact .inl ⟨True,rfl⟩
  exact .inl ⟨False,funext fun _ => propext ⟨fun e => yes ⟨e.1,e.2.1,e.2.2.1⟩,False.elim⟩⟩

end Knowing.Packing
