import Knowing.OrbitEstimate

/-! # The two information limits for unnamed simple graphs -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open Equiv MulAction
abbrev Bits (k : ℕ) := Fin k → Bool

def carries (V : Type) (k : ℕ) : Prop :=
  ∃ (send : Bits k → Graph V) (read : Graph V → Bits k),
    ∀ x (p : Perm V), read (p • send x) = x

def stores (V : Type) (k : ℕ) : Prop :=
  ∃ (save : Graph V → Bits k) (load : Bits k → Graph V),
    ∀ x, ∃ p : Perm V, load (save x) = p • x

variable {V : Type}

def shape (x : Graph V) : Shape V := Quotient.mk _ x

theorem equal_shape (x y : Graph V) :
    shape x = shape y ↔ ∃ p : Perm V, y = p • x := by
  rw [eq_comm]
  refine ⟨fun h => ?_,fun h => ?_⟩
  · have rel : orbitRel (Perm V) (Graph V) y x := Quotient.exact h
    simpa only [orbitRel_apply,mem_orbit_iff,eq_comm] using rel
  obtain ⟨p,rfl⟩ := h
  exact Quotient.sound (orbitRel_apply.mpr (mem_orbit_iff.mpr ⟨p,rfl⟩))

theorem shape_out (s : Shape V) : shape s.out = s := Quotient.out_eq s

variable [Fintype V]

theorem carries_iff (k : ℕ) : carries V k ↔ 2^k ≤ Fintype.card (Shape V) := by
  have count : Fintype.card (Bits k) = 2^k := by simp [Bits]
  rw [← count]
  constructor
  · rintro ⟨send,read,h⟩
    apply Fintype.card_le_of_injective (shape ∘ send)
    intro x y eq
    obtain ⟨p,hp⟩ := (equal_shape (send x) (send y)).mp eq
    have hy : read (send y) = y := by simpa using h y 1
    rw [hp,h] at hy
    exact hy
  intro le
  obtain ⟨f⟩ := Function.Embedding.nonempty_of_card_le le
  refine ⟨fun x => (f x).out,fun g => Function.invFun f (shape g),fun x p => ?_⟩
  have e := (equal_shape (f x).out (p • (f x).out)).mpr ⟨p,rfl⟩
  dsimp only
  rw [← e,shape_out]
  exact Function.leftInverse_invFun f.injective x

theorem stores_iff (k : ℕ) : stores V k ↔ Fintype.card (Shape V) ≤ 2^k := by
  have count : Fintype.card (Bits k) = 2^k := by simp [Bits]
  rw [← count]
  constructor
  · rintro ⟨save,load,h⟩
    apply Fintype.card_le_of_injective (fun s : Shape V => save s.out)
    have r (s : Shape V) : shape (load (save s.out)) = s :=
      ((equal_shape _ _).mpr (h _)).symm.trans (shape_out s)
    intro x y eq
    exact (r x).symm.trans ((congrArg (shape ∘ load) eq).trans (r y))
  intro le
  obtain ⟨f⟩ := Function.Embedding.nonempty_of_card_le le
  have : Nonempty (Shape V) := ⟨shape ⟨fun _ => false⟩⟩
  refine ⟨fun g => f (shape g),fun x => (Function.invFun f x).out,fun g => ?_⟩
  dsimp only
  rw [Function.leftInverse_invFun f.injective]
  exact (equal_shape _ _).mp (shape_out _).symm

end Knowing.Unnamed
