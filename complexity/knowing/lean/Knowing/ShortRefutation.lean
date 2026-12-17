import Knowing.RowExpansion

/-! # A finite lower bound on the number of lines in a shared clause proof -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X V : Type} [Fintype V] {S : X → Finset V}
    {a q e h t d L : ℕ}

/-- Only rows used as inputs in the derivation have to survive. -/
theorem no_short (enough : expands S t a) (len : ∀ x, (S x).card ≤ q)
    (budget : q + e + h ≤ a + a) (pos : 0 < h) (many : 1 ≤ t)
    (cost : (L:ℝ) * (2^q * rate d ^ e + miss d ^ (t*h)) < 1)
    (b : X → Bool) : ¬refutes S b L := by
  rintro ⟨U,cap,line,proof,i,empty⟩
  let lose (x : X) (f : V → Choice d) := e ≤ (S x ∩ fixed f).card
  let keep (j : Fin L) (f : V → Choice d) := t*h ≤ (line j).vars.card ∧
    ¬killed (line j) (fixed f) (value f)
  have row := chance_bound U lose fun x _ => fix_row (S x) d e (len x)
  have step (j : Fin L) : chance (keep j) ≤ miss d ^ (t*h) := by
    by_cases w : t*h ≤ (line j).vars.card
    · exact (chance_mono fun _ a => a.2).trans (hit_clause (line j) d w)
    simp [keep,w,chance,Advice.count]
    unfold miss
    positivity
  have clauses := chance_bound univ keep fun j _ => step j
  rw [card_univ,Fintype.card_fin] at clauses
  have c : (U.card : ℝ) ≤ L := by exact_mod_cast cap
  have total := lt_of_le_of_lt (add_le_add (row.trans (mul_le_mul_of_nonneg_right c
    (by unfold rate; positivity))) clauses) (show _ < 1 by rwa [← mul_add])
  obtain ⟨f,live,narrow⟩ := avoid _ _ total
  have loss (x) (m : x ∈ U) : (S x ∩ fixed f).card ≤ e :=
    (lt_of_not_ge fun big => live ⟨x,m,big⟩).le
  have free := still_live enough len budget U loss
  have hits (j) (big : t*h ≤ (line j).vars.card) : killed (line j) (fixed f) (value f) := by
    by_contra failed
    exact narrow ⟨j,mem_univ _,big,failed⟩
  exact obstruction free pos many hits proof i empty

end Knowing.RowSearch
