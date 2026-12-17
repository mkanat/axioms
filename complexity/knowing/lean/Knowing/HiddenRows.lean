import Knowing.FewRows

/-! # Near the collision threshold, exposed equations almost never give a short clause proof -/

noncomputable section
namespace Knowing.RowSearch
open Finset
open scoped Classical

variable {X I A Y : Type} [Fintype X] [Fintype Y] [Fintype I] [Fintype A] [Nonempty A]
    {q n l : ℕ}

/-- There are 2^(q²) possible tuples. With q = 2l + 4n the limit on the number of
observations is 2^(q²/2 - 4qn). All lengths and targets are handled simultaneously. -/
theorem hidden_rows (read : (X × I → A) → (Y × I → A)) (ask : (Y × I → A) → Y → X)
    (fresh : ∀ u, Function.Injective (ask u))
    (trace : ∀ f y i, f (ask (read f) y,i) = read f (y,i))
    (width : Fintype.card I = q) (alphabet : Fintype.card A = 2^q)
    (large : 2 ≤ n) (room : q+2*n+2 ≤ n*n) (eq : 2*l + 4*n ≤ q) (le : 2*n ≤ l)
    (few : Fintype.card Y ≤ 2^(q*(l-2*n))) :
    chance (fun f => ∃ L ≤ 2^(n*n), ∃ b, refutes (blocks (read f)) b L) ≤ 1/2^(n*n) := by
  let index (u : Y × I → A) (p : Y × I) := (ask u p.1,p.2)
  have inj (u) : Function.Injective (index u) := fun _ _ e =>
    Prod.ext (fresh u (congrArg (Prod.fst : X × I → X) e)) (congrArg (Prod.snd : X × I → I) e)
  let bad (u : Y × I → A) := ∃ L ≤ 2^(n*n), ∃ b, refutes (blocks u) b L
  apply (transcript_bound read index inj (fun f p => trace f p.1 p.2) bad).trans
  have relation : (q-l)+l = Fintype.card I := by omega
  have prob := rare_failure (X:=Y) (A:=A) (t:=2^(2*n)) relation
  rw [width,alphabet] at prob
  apply le_trans _ (prob.trans (failure_cost large eq le few))
  apply chance_mono
  rintro u ⟨L,short,b,p⟩ exp
  have len (x) : (blocks u x).card ≤ q := (size_blocks u x).trans_le width.le
  have budget : q + 2*n + 2*n ≤ (q-l)+(q-l) := by omega
  exact no_short exp len budget (by omega) (one_le_pow₀ (by decide)) (within large room short) b p

end Knowing.RowSearch
