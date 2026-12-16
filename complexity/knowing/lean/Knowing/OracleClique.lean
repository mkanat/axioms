import Knowing.OracleTable

/-! # The finite hierarchy theorem for deterministic and randomized circuits -/

noncomputable section
namespace Knowing.Packing.Smaller
open Finset
open scoped Classical

open Matching Inversions Split Cslib.Circuits.Monotone.RealWPluck
variable {N n k l s Z t : ℕ} {p q : ℝ}

/-- A finite distribution over circuits of at most s gates. Each gate can
have its own family of allowed subsets of the n vertices. -/
def solvesWith (N k n s : ℕ) (p q : ℝ) :=
  ∃ R : Strategy N,
    (∀ z, ∃ u ≤ s, runs n (inputs _) u (R.val z)) ∧
    ∀ G, simple G → (clique k G → p ≤ acceptance R G) ∧
      (¬clique k G → acceptance R G ≤ q)

def exactWith (N k n s : ℕ) :=
  ∃ f, runs n (inputs (Fin N)) s f ∧ ∀ G, simple G → (f G ↔ clique k G)

theorem exactWith.random (ok : exactWith N k n s) : solvesWith N k n s 1 0 := by
  obtain ⟨f,test,eq⟩ := ok
  let R : Strategy N := ⟨Unit,univ,fun _ => 1,by simp,by simp,fun _ => f⟩
  refine ⟨R,fun _ => ⟨s,le_rfl,test⟩,fun G simple => ?_⟩
  have e : acceptance R G = ind (f G) := by simp [acceptance,R,Draw.ev]
  rw [e,eq _ simple]
  exact ⟨fun h => (ind_true h).symm.le,fun h => (ind_false h).le⟩

set_option maxHeartbeats 800000 in
theorem hierarchy (c : TableBudget l n t Z) (b : TableFinish l) (big : 10 ≤ l)
    (one : 1 ≤ t) (pos : 0 < Z) (role : needed l ≤ k)
    (room : space l 1 ≤ N-k) (fit : k ≤ N) (gap : 1/4 < p-q)
    (solve : solvesWith N k n s p q) : Z < 32*s := by
  by_contra! few
  obtain ⟨r,w,g,ok⟩ := single_graph big role room fit
  obtain ⟨R,test,win⟩ := solve
  let v := fun x => acceptance R (r x)
  have yes : p ≤ (positive l).ev v :=
    Draw.lower _ fun z => (win _ (g ((positive l).val z))).1 ((ok _).mpr (yes_table (l:=l) big z))
  have no : (negative l).ev v ≤ q :=
    Draw.upper _ fun z => (win _ (g ((negative l).val z))).2 (mt (ok _).mp (no_table (l:=l) z))
  apply gap.not_ge
  apply (sub_le_sub yes no).trans
  let funs := fun x (f : Signal (Graph (Fin N))) => ind (f (r x))
  change (positive l).ev (fun x => R.ev (funs x)) - (negative l).ev (fun x => R.ev (funs x)) ≤ _
  rw [Draw.commute (positive l) R funs,Draw.commute (negative l) R funs,← Draw.sub]
  apply Draw.upper
  intro z
  obtain ⟨u,le,h⟩ := test z
  exact table_advantage c b big one pos ((Nat.mul_le_mul_left _ le).trans few) w h

end Knowing.Packing.Smaller
