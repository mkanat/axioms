import Knowing.SATBits

/-! # A fixed negative core that lets no independently variable clause disappear -/

noncomputable section
namespace Knowing.SATBits
open Finset
open scoped Classical

open Blocks Fast Computability ComplexityTheory Batch

variable {f : Pack} {n d : ℕ} {q : Questions d}

def result (n : ℕ) (q : Questions d) (x : Bits d) : ThreeSATInstance :=
  formula (board n q x)

def Recovers (f : Pack) (n : ℕ) (q : Questions d) :=
  ∀ x y : Bits d, f (result n q x) = f (result n q y) →
    ∀ c, (allowed x c ↔ allowed y c)

theorem recover {u : ℕ} {r : WalshBatch (Width u)}
    (h : ¬ ∃ w, pass f n r w) : Recovers f n (select r) := by
  intro x y eq c
  constructor
  · intro a
    by_contra b
    exact h ⟨(x,y,c),eq,a,b⟩
  intro b
  by_contra a
  exact h ⟨(y,x,c),eq.symm,b,a⟩

/-- A common core, all unsatisfiable, with an exponentially large image. -/
structure Hard (f : Pack) (n : ℕ) (q : Questions d) : Prop where
  small : ∀ a, (q a).length ≤ n
  negative : ∀ a, FormulaSAT.sat (q a) = false
  recovers : Recovers f n q

theorem Hard.unsat (h : Hard f n q) (x : Bits d) : ¬(result n q x).IsSatisfiable :=
  no h.small h.negative

theorem Hard.count (h : Hard f n q) :
    ((triples d).powerset.image (fun b => f (result n q (marking b)))).card =
      2^capacity d := by
  rw [card_image_of_injOn,card_powerset,size,capacity]
  intro B hB C hC eq
  have b := mem_powerset.mp hB
  have c := mem_powerset.mp hC
  ext s
  by_cases hs : s ∈ triples d
  · obtain ⟨a,ha⟩ := realizes (mem_powersetCard.mp hs).2
    have count : (picks a).card = 3 := ha ▸ (mem_powersetCard.mp hs).2
    have same := h.recovers (marking B) (marking C) eq a
    rw [free b count,free c count,ha] at same
    exact not_iff_not.mp same
  exact iff_of_false (mt (@b _) hs) (mt (@c _) hs)

theorem Hard.long (h : Hard f n q) :
    ∃ x, capacity d ≤ (f (result n q x)).length := by
  by_contra! short
  obtain ⟨x,y,c,e,a,b⟩ := different _ short
  exact b ((h.recovers _ _ e c).mp a)

/-- The level can be chosen in advance as any polynomial-time schedule
with polynomially bounded alphabet. -/
theorem hard (ne : NP ≠ coNP) (fast : ComputableInPolyTime encodeThreeSAT raw f)
    (ok : agrees f) {u : ℕ → ℕ} (levelTime : E unary u)
    (sizeTime : E unary (fun i => 2^u i)) :
    ∃ n, ∃ q : Questions (Alphabet (u n)), Hard f n q := by
  by_contra none
  apply ne
  have h : RefutePattern true FormulaSAT.sat includes := by
    apply refute levelTime sizeTime fast ok
    intro n r len neg
    by_contra bad
    exact none ⟨n,select r,fun _ => len _,fun _ => neg _,recover bad⟩
  exact (Compression.pull h (Tape.formula.complete.2 _ Book.complete.1)).target includes_time

end Knowing.SATBits
