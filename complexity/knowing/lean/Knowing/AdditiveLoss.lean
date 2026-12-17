import Knowing.NegativeTables

/-! # Arbitrarily small positive increments over an additive exponent of five halves -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability ComplexityTheory

variable {f : Pack} {a n d : ℕ}

theorem room_power (ha : 1 ≤ a) (enough : (n+2)^a ≤ d) :
    (budget d n).choose 3 ≤ capacity d + 32*d*(n+2)*budget d n^2 := by
  have bd : n+2 ≤ d := by
    exact (show n+2 ≤ (n+2)^a by simpa using Nat.pow_le_pow_right (by omega : 0 < n+2) ha).trans enough
  let e := 6*(d+1) + 6*d + 12*d*(n+1)
  have eq : budget d n = d^2 + e := by unfold budget e; ring
  have bound : e ≤ 32*d*(n+2) := by unfold e; nlinarith
  rw [eq]
  exact (extra_triples _ _).trans (Nat.add_le_add_left (Nat.mul_le_mul_right _ bound) _)

theorem loss (ha : 1 ≤ a) (enough : (n+2)^a ≤ d) :
    ((budget d n).choose 3 - capacity d)^(2*a) ≤ 32^(2*a)*budget d n^(5*a+1) := by
  let m := budget d n
  have bound := room_power ha enough
  have le : d^2 ≤ m := by unfold m budget; omega
  have pay : m.choose 3 - capacity d ≤ 32*d*(n+2)*m^2 := by unfold m; omega
  calc
    _ ≤ (32*d*(n+2)*m^2)^(2*a) := Nat.pow_le_pow_left pay _
    _ = 32^(2*a)*(d^2)^a*((n+2)^a)^2*m^(4*a) := by
      rw [mul_pow,mul_pow,mul_pow,← pow_mul,← pow_mul,← pow_mul]
      rw [show a*2 = 2*a by ring,show 2*(2*a) = 4*a by ring]
    _ ≤ 32^(2*a)*m^a*d^2*m^(4*a) := by gcongr
    _ ≤ 32^(2*a)*m^a*m*m^(4*a) := by gcongr
    _ = _ := by
      rw [mul_assoc (32^(2*a)) (m^a) m,← pow_succ,mul_assoc,← pow_add]
      rw [show a+1+4*a = 5*a+1 by ring]

theorem rigid (ne : NP ≠ coNP) (fast : ComputableInPolyTime encodeThreeSAT raw f)
    (ok : agrees f) (a N : ℕ) (ha : 1 ≤ a) :
    ∃ d n, ∃ q : Questions d, N ≤ budget d n ∧ Hard f n q ∧
      ((budget d n).choose 3 - capacity d)^(2*a) ≤ 32^(2*a)*budget d n^(5*a+1) := by
  have h : E unary (fun n => n) := input unary
  have s := ((h.add (fixed N)).add (fixed (2:ℕ))).pow_const a
  obtain ⟨n,q,H⟩ := hard ne fast ok s.clog s.round
  let d := Alphabet (Nat.clog 2 ((n+N+2)^a))
  have le : (n+N+2)^a ≤ d := by unfold d; rw [alphabet]; exact Nat.le_pow_clog (by decide) _
  have large : n+N+2 ≤ d :=
    (show n+N+2 ≤ (n+N+2)^a by simpa using Nat.pow_le_pow_right (by omega : 0 < n+N+2) ha).trans le
  refine ⟨d,n,q,?_,H,loss ha ((Nat.pow_le_pow_left (by omega) _).trans le)⟩
  unfold budget
  nlinarith

theorem long_negative (ne : NP ≠ coNP) (fast : ComputableInPolyTime encodeThreeSAT raw f)
    (ok : agrees f) (a N : ℕ) (ha : 1 ≤ a) :
    ∃ F : ThreeSATInstance, N ≤ F.numVars ∧ ¬F.IsSatisfiable ∧
      (F.numVars.choose 3 - (f F).length)^(2*a) ≤ 32^(2*a)*F.numVars^(5*a+1) := by
  obtain ⟨d,n,q,big,h,small⟩ := rigid ne fast ok a N ha
  obtain ⟨x,large⟩ := h.long
  have eq : (result n q x).numVars = budget d n := count d n
  refine ⟨result n q x,eq.symm ▸ big,h.unsat x,?_⟩
  rw [eq]
  exact (Nat.pow_le_pow_left (Nat.sub_le_sub_left large _) _).trans small

end Knowing.SATBits
