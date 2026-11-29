import RelationalCrypto.Observer.Creation
import Mathlib.Data.Fin.Embedding

/-! Finite induction over a supplied comparison table. The natural number indexes its
labels for the proof. Each creation preserves the comparisons on the earlier labels. -/

namespace RelationalCrypto.Creation

/-- A creation history starts with one point. Each step introduces the last label
and preserves every strict comparison, in both directions, among the previous labels. -/
inductive ByCreation : {n : ℕ} → Comparison (Fin (n + 1)) → Prop where
  | first (table : Comparison (Fin 1)) : ByCreation table
  | add {n : ℕ} {before : Comparison (Fin (n + 1))} {after : Comparison (Fin (n + 2))}
      (history : ByCreation before)
      (preserved : ∀ a b c d, after.lt (a.castSucc, b.castSucc) (c.castSucc, d.castSucc) ↔
        before.lt (a, b) (c, d)) : ByCreation after

/-- Any nonempty finite coherent target table is realized one point at a time. -/
theorem realize_finite_table {n : ℕ} (target : Comparison (Fin (n + 1))) : ByCreation target := by
  induction n with
  | zero => exact .first target
  | succ n ih =>
    exact .add (ih (restrict target Fin.castSuccEmb)) (fun _ _ _ _ => Iff.rfl)

end RelationalCrypto.Creation
