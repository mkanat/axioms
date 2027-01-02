import Inference
import Reverse
import Lean.Util.CollectAxioms
import Lean.Elab.Command

open Lean

-- Check the public statements independently of the internal models.
section
open ReasonSpace ReasonSpace.Paper ReasonSpace.Term Inference.Heights

example {I : Type} (q : Question I) : Permitted q.judge q.left q.right := q.legal

-- Only two labels occur, even if other labels exist elsewhere.
example : ¬ Permitted (point (0 : Fin 3)) (point 1) (joint (point 0) (point 1)) := by
  rintro ⟨_,_,_,i,j,k,hi,hj,hk,ij,ik,jk⟩
  simp only [occurs] at hi hj hk
  grind

example {I : Type} [Fintype I] (K : Inference.Consequences.Answers I) :
    Inference.Consequences.Consistent K ↔ ∃ r : Paper.Answers I, Rules r ∧ ∀ c ∈ K,
      (c.2 ≠ 1 ↔ r c.1.judge c.1.left c.1.right) ∧
      (c.2 ≠ -1 ↔ r c.1.judge c.1.right c.1.left) :=
  Inference.Consequences.consistent_iff_rules K

example : {x | ∃ s : Laws (Fin 4), Inference.Four.answers s = x}.ncard = 3147 := by
  simpa [Inference.Four.sheets,Inference.Four.accepts] using Inference.Four.valid_sheets

example {n k : ℕ} (hk : 2 ≤ k) :
    (∃ (T K : Finset Reverse.Q) (s : Laws ↥(Finset.range n)),
      T ⊆ Reverse.questions (Reverse.diffs n) ∧ T.card = k ∧ Reverse.UniqueShortest n s T K) ↔
      k ≤ (n-3) * n.choose 2 + 1 := Reverse.possible_iff hk
end

-- Include private helper declarations as well as the exported theorems.
run_cmd do
  let env ← getEnv
  for ns in [`Inference, `Reverse] do
    let mut count : Nat := 0
    for (name, info) in env.constants do
      unless ns.isPrefixOf (privateToUserName name) do continue
      if info.isUnsafe then continue
      match info with
      | .axiomInfo _ => throwError "Unexpected axiom {name}"
      | .thmInfo _ | .defnInfo _ | .opaqueInfo _ =>
        for dep in ← Lean.collectAxioms name do
          unless [``propext, ``Classical.choice, ``Quot.sound].contains dep do
            throwError "{name} depends on unexpected axiom {dep}"
        count := count + 1
      | _ => pure ()
    if count == 0 then throwError "No declarations found in {ns}"
    logInfo m!"Checked {count} declarations in {ns}."
