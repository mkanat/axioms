import Knowing.PadBank
import Knowing.ClauseTicket

/-! # Linking each of the five symbol bits to its Boolean certificate -/

noncomputable section
namespace Knowing.CircuitBanks
open Finset Knowing.CliqueBits
open scoped Classical

open Blocks Fast Computability
abbrev Symbol := Fin 5 → Bool
abbrev Signals (I : Type) := I → Symbol × Symbol
abbrev Work (I : Type) (n m : ℕ) := Ticket (I × Fin 5) n ⊕ Fin m
abbrev Count (I : Type) [Fintype I] (n m : ℕ) :=
    Fintype.card (Row (I × Fin 5) n) + m

variable {I : Type} {n m : ℕ} {q : Jobs (I × Fin 5)}

def observe (s : Symbol × Symbol) (j : Fin 5) := (s.1 j,s.2 j)

def wired (q : Jobs (I × Fin 5)) (t : Ticket (I × Fin 5) n) (i : I)
    (s : Symbol × Symbol) :=
  valid q t ∧ (i = t.1.1.1 → t.2.1 = observe s t.1.1.2)

variable [Fintype I]

theorem bounded (q : Jobs (I × Fin 5)) (n m : ℕ) :
    Capped (pad (checks (n:=n) q) m) (Count I n m) :=
  pad_cap (ticket_cap q) m

theorem complete (len : ∀ a, (q a).length ≤ n) (m : ℕ) (p : Signals I) :
    verifies (pad (checks q) m) (relax (wired (n:=n) q) m) (Count I n m) p ↔
      ∀ i j, FormulaSAT.sat (q ((i,j),observe (p i) j)) = true := by
  let test := fun u : I × Fin 5 => fun v : CliqueBits.Reply => v = observe (p u.1) u.2
  rw [pad_iff (ticket_cap q)]
  have eq : verifies (checks q) (wired (n:=n) q) (Fintype.card (Row (I × Fin 5) n)) p ↔
      supplies n q test := by
    constructor
    · rintro ⟨W,cl,size,all⟩
      exact ⟨W,cl,size,fun t ht => ⟨(all t ht t.1.1.1).1,(all t ht t.1.1.1).2 rfl⟩⟩
    rintro ⟨W,cl,size,all⟩
    refine ⟨W,cl,size,fun t ht i => ⟨(all t ht).1,?_⟩⟩
    rintro rfl
    exact (all t ht).2
  rw [eq,supplies_iff len]
  simp [test]


theorem one_output (len : ∀ a, (q a).length ≤ n) (m : ℕ) (p : Signals I)
    (one : ∀ i j b, FormulaSAT.sat (q ((i,j),b)) = true ↔ b = observe (p i) j) :
    ∀ p', verifies (pad (checks q) m) (relax (wired (n:=n) q) m) (Count I n m) p' ↔
      p' = p := by
  intro p'
  rw [complete len]
  constructor
  · intro all
    funext i
    exact Prod.ext (funext fun j => congrArg Prod.fst ((one i j _).mp (all i j)))
      (funext fun j => congrArg Prod.snd ((one i j _).mp (all i j)))
  rintro rfl i j
  exact (one _ _ _).mpr rfl

theorem no_output [Nonempty I] (len : ∀ a, (q a).length ≤ n) (m : ℕ)
    (neg : ∀ a, FormulaSAT.sat (q a) = false) :
    ∀ p, ¬verifies (pad (checks q) m) (relax (wired (n:=n) q) m) (Count I n m) p := by
  intro p e
  obtain ⟨i⟩ := ‹Nonempty I›
  have bad := (complete len m p).mp e i 0
  rw [neg] at bad
  contradiction

end Knowing.CircuitBanks
