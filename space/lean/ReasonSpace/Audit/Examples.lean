import ReasonSpace.Consequences.Constructions.Thirds
import ReasonSpace.Consequences.Constructions.Fractions
import ReasonSpace.Consequences.Constructions.Dyadic
import ReasonSpace.Consequences.Decisions.RationalWitness
import Lean.Elab.Command

/-! Regression tests for the ruler, one-tie construction and rational checker. -/
open ReasonSpace ReasonSpace.Paper ReasonSpace.Paper.RationalWitness

example (x : ℝ) : Reach (fun _ : Unit => (1:ℝ)) x ↔
    ∃ (m : ℤ) (n : ℕ), x = m / (2:ℝ)^n := Reach.iff_dyadic x

example {I : Type} [Fintype I] (s : Laws I) (f : Fraction) {a b : I} (ab : a ≠ b) :
    (∃! t, a ≠ t ∧ t ≠ b ∧ f.test s a t b) ∨
    ∃ next : Laws (Option I), Extends s next ∧ f.test next (some a) none (some b) :=
  f.possible s ab

private def line (r : ℚ) : Fin 3 → Fin 1 → ℚ := ![![0],![r],![1]]

private def fractionTie (f : Fraction) : Decision (Fin 3) :=
  let q := f.question 0 1 2
  ⟨q.1,q.2,.joint q.1 q.2,.eq⟩

run_cmd do
  let third : Fraction := ⟨1,3,by decide,by decide,by decide⟩
  let twoFifths : Fraction := ⟨2,5,by decide,by decide,by decide⟩
  let closer : Decision (Fin 3) := ⟨.point 1,.point 0,.point 2,.lt⟩
  let farther : Decision (Fin 3) := ⟨.point 1,.point 2,.point 0,.gt⟩
  unless check (line (1/3)) [fractionTie third,closer,farther] do
    throwError "Rejected the third or one of the two strict comparisons"
  unless check (line (2/5)) [fractionTie twoFifths] do throwError "Rejected two fifths"
  unless check (line (-2/3)) [fractionTie ⟨-2,3,by decide,by decide,by decide⟩] do
    throwError "Rejected a negative fraction"
  unless check (line (7/4)) [fractionTie ⟨7,4,by decide,by decide,by decide⟩] do
    throwError "Rejected a fraction beyond the unit"
  if check (line (1/3)) [closer,fractionTie twoFifths] then throwError "Accepted a false tie"
  if check (line 0) [] then throwError "Accepted coincident labels"
  if check (line (1/2)) [⟨.point 0,.point 1,.joint (.point 0) (.point 1),.gt⟩] then
    throwError "Accepted a question without three representatives"
  let a : Term (Fin 3) := .point 0
  let b : Term (Fin 3) := .point 2
  if check (line (1/2)) [⟨.point 1,.joint a b,.joint b a,.eq⟩] then
    throwError "Accepted identical alternatives written in different orders"
  let scan (r : ℚ) := twoFifths.search (0 : Fin 3) 2 [0,1,2] fun z x y =>
    accepts (line r) ⟨z,x,y,.eq⟩
  unless scan (2/5) == some 1 && scan (1/3) == none do
    throwError "Wrong reuse or creation branch"
  let tree := FiniteSearch.scan .bisect (0 : Fin 4) 3 (by decide) [0,1,2,3]
  unless tree.bound == 4 && tree.run (fun q => (true, q.t == 2)) == some 2 &&
      tree.run (fun _ => (false,true)) == none do
    throwError "The two-question scan must skip endpoints and require both ties"
  let emptyScan := FiniteSearch.scan .bisect (0 : Fin 2) 1 (by decide) [1,0]
  unless emptyScan.bound == 0 && emptyScan.run (fun _ => (true,true)) == none do
    throwError "The endpoints alone must give a zero-question scan"
  let square : Fin 4 → Fin 2 → ℚ := ![![0,0],![1,0],![0,1],![1,1]]
  unless check square [⟨.point 0,.point 1,.point 2,.eq⟩,⟨.point 1,.point 0,.point 2,.lt⟩] do
    throwError "Rejected square comparisons"
  Lean.logInfo "Checked rational witnesses, forbidden questions and both branches of the one- and two-tie searches."
