import Mathlib.Logic.Equiv.Basic

/-! Proposition 4. A symbol denotes its canonical representative. Each permitted
observation belongs to that symbol's decoding neighborhood, and snapping anywhere
in that neighborhood returns the symbol. The same statement applies to inverse rounds. -/

namespace RelationalCrypto.Recovery

variable {S X : Type*}

def run : List (Equiv.Perm S) → S → S
  | [], p => p
  | r :: rs, p => run rs (r p)

/-- Record exactly one noisy observation and one snap at each scheduled round. -/
inductive Execution (allowed : S → X → Prop) (snap : X → S) :
    List (Equiv.Perm S) → S → S → Prop where
  | done (p : S) : Execution allowed snap [] p p
  | step {r : Equiv.Perm S} {rs : List (Equiv.Perm S)} {p q : S} {x : X}
      (withinBudget : allowed (r p) x) (rest : Execution allowed snap rs (snap x) q) :
      Execution allowed snap (r :: rs) p q

theorem exact_run {allowed neighborhood : S → X → Prop} {snap : X → S}
    (margin : ∀ s x, allowed s x → neighborhood s x)
    (snaps : ∀ s x, neighborhood s x → snap x = s)
    {rs : List (Equiv.Perm S)} {p q : S} (h : Execution allowed snap rs p q) :
    q = run rs p := by
  induction h with
  | done => rfl
  | step valid _ ih => simpa [run, snaps _ _ (margin _ _ valid)] using ih

theorem run_append (rs ss : List (Equiv.Perm S)) (p : S) :
    run (rs ++ ss) p = run ss (run rs p) := by
  induction rs generalizing p with
  | nil => rfl
  | cons r rs ih => exact ih (r p)

def inverse (rs : List (Equiv.Perm S)) := rs.reverse.map Equiv.symm

theorem inverse_run (rs : List (Equiv.Perm S)) (p : S) :
    run (inverse rs) (run rs p) = p := by
  induction rs generalizing p with
  | nil => rfl
  | cons r rs ih =>
    simp only [inverse, List.reverse_cons, List.map_append, List.map_cons, List.map_nil,
      run_append, run]
    change r.symm (run (inverse rs) (run rs (r p))) = p
    rw [ih, r.symm_apply_apply]

theorem reliable_recovery {allowed neighborhood : S → X → Prop} {snap : X → S}
    (margin : ∀ s x, allowed s x → neighborhood s x)
    (snaps : ∀ s x, neighborhood s x → snap x = s)
    {rs : List (Equiv.Perm S)} {p c q : S} (enc : Execution allowed snap rs p c)
    (dec : Execution allowed snap (inverse rs) c q) : q = p := by
  rw [exact_run margin snaps dec, exact_run margin snaps enc, inverse_run]

end RelationalCrypto.Recovery
