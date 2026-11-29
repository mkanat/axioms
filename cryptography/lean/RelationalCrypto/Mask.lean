import Mathlib.Logic.Equiv.Basic

/-! Proposition 1. A message is one of two named creations. A possible world specifies the
message and the declared coupling. Each observer sees a projection of that same world. -/

namespace RelationalCrypto.Mask

variable {P : Type*} {a b : P}

def Message (a b : P) := {x : P // x = a ∨ x = b}

instance [DecidableEq P] : DecidableEq (Message a b) := Subtype.instDecidableEq

def first (a b : P) : Message a b := ⟨a, Or.inl rfl⟩
def second (a b : P) : Message a b := ⟨b, Or.inr rfl⟩

theorem cases_message (m : Message a b) : m = first a b ∨ m = second a b :=
  m.property.elim (fun h => Or.inl (Subtype.ext h)) (fun h => Or.inr (Subtype.ext h))

inductive Law | keep | swap deriving DecidableEq

variable [DecidableEq P]

def encrypt (t : Law) : Equiv.Perm (Message a b) :=
  match t with
  | .keep => Equiv.refl _
  | .swap => Equiv.swap (first a b) (second a b)

theorem decrypt (t : Law) (m : Message a b) : encrypt t (encrypt t m) = m := by
  cases t <;> simp [encrypt]

theorem compatible_law (distinct : a ≠ b) (m c : Message a b) :
    ∃! t : Law, encrypt t m = c := by
  have ne : first a b ≠ second a b := fun h => distinct (congrArg Subtype.val h)
  rcases cases_message m with rfl | rfl <;> rcases cases_message c with rfl | rfl
  · exact ⟨.keep, rfl, fun t h => by cases t <;> simp_all [encrypt]⟩
  · exact ⟨.swap, Equiv.swap_apply_left _ _, fun t h => by cases t <;> simp_all [encrypt]⟩
  · exact ⟨.swap, Equiv.swap_apply_right _ _, fun t h => by cases t <;> simp_all [encrypt]⟩
  · exact ⟨.keep, rfl, fun t h => by cases t <;> simp_all [encrypt]⟩

theorem reused_equality (t : Law) (m n : Message a b) :
    encrypt t m = encrypt t n ↔ m = n := (encrypt t).injective.eq_iff

/-- The four initially possible rows under the full-support clause of Postulate E. -/
abbrev World (a b : P) := Message a b × Law

def publicView (w : World a b) : Message a b := encrypt w.2 w.1
def insiderView (w : World a b) := (w.2, publicView w)

theorem public_ambiguity (distinct : a ≠ b) (w : World a b) (candidate : Message a b) :
    ∃ w' : World a b, w'.1 = candidate ∧ publicView w' = publicView w := by
  obtain ⟨t, h, _⟩ := compatible_law distinct candidate (publicView w)
  exact ⟨(candidate, t), rfl, h⟩

/-- This is also the outsider's view when the active law is public. -/
theorem insider_determines_world : Function.Injective (insiderView (a := a) (b := b)) := by
  rintro ⟨m,t⟩ ⟨n,s⟩ h
  obtain rfl : t = s := congrArg Prod.fst h
  have he : encrypt t m = encrypt t n := congrArg Prod.snd h
  exact Prod.ext ((encrypt t).injective he) rfl

end RelationalCrypto.Mask
