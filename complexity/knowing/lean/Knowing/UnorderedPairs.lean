import Mathlib.GroupTheory.GroupAction.Quotient
import Mathlib.Data.Fintype.Powerset
import Mathlib.Data.Fintype.Perm
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-! # Acting on all simple graphs by renumbering their vertices -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open Equiv MulAction
abbrev Pair (V : Type) := {s : Finset V // s.card = 2}

structure Graph (V : Type) where
  edge : Pair V → Bool

variable {V : Type}

def sendPair (p : Perm V) (e : Pair V) : Pair V :=
  ⟨e.val.map p.toEmbedding, by rw [card_map,e.property]⟩

theorem identity (e : Pair V) : sendPair 1 e = e := by
  apply Subtype.ext
  ext x
  simp [sendPair]
  rfl

theorem compose (p q : Perm V) (e : Pair V) :
    sendPair (p*q) e = sendPair p (sendPair q e) := by
  apply Subtype.ext
  simp only [sendPair,map_map]
  rfl

def onPairs (p : Perm V) : Perm (Pair V) where
  toFun := sendPair p
  invFun := sendPair p⁻¹
  left_inv e := by rw [← compose,inv_mul_cancel,identity]
  right_inv e := by rw [← compose,mul_inv_cancel,identity]

@[ext] theorem Graph.ext {x y : Graph V} (h : ∀ e, x.edge e = y.edge e) : x=y := by
  cases x
  cases y
  exact congrArg Graph.mk (funext h)

instance : MulAction (Perm V) (Graph V) where
  smul p x := ⟨fun e => x.edge (sendPair p⁻¹ e)⟩
  one_smul x := Graph.ext fun e => congrArg x.edge (by rw [inv_one, identity])
  mul_smul p q x := Graph.ext fun e => congrArg x.edge (by rw [mul_inv_rev,compose])

abbrev Shape (V : Type) := Quotient (orbitRel (Perm V) (Graph V))

variable [Fintype V]

def asFunction (V : Type) : Graph V ≃ (Pair V → Bool) where
  toFun := Graph.edge
  invFun := Graph.mk
  left_inv _ := rfl
  right_inv _ := rfl

instance : Fintype (Graph V) := Fintype.ofEquiv _ (asFunction V).symm

theorem total (V : Type) [Fintype V] :
    Fintype.card (Graph V) = 2^((Fintype.card V).choose 2) := by
  rw [Fintype.card_congr (asFunction V),Fintype.card_fun,Fintype.card_bool,
    Fintype.card_finset_len]

omit [Fintype V] in
theorem invariant (p : Perm V) (x : fixedBy (Graph V) p) (e : Pair V) :
    x.val.edge (onPairs p e) = x.val.edge e := by
  have h := congrArg (fun g : Graph V => g.edge (sendPair p e)) (mem_fixedBy.mp x.property)
  change x.val.edge (sendPair p⁻¹ (sendPair p e)) = x.val.edge (sendPair p e) at h
  rw [← compose,inv_mul_cancel,identity] at h
  exact h.symm

end Knowing.Unnamed
