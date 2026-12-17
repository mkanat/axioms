import ReasonProblem.Higher.TryTree
import ReasonProblem.Higher.OutputRule

/-! Run the trial trees in succession, retaining the numeral request
for precision throughout the search. -/
namespace ReasonProblem.Higher.Trial
open Current StabilitySearch Completions Possibility Loop Expand
open Continuum (Tree bit Request)
noncomputable section

inductive Stage where
  | done (q : Request)
  | tryNext (n z : Count)
  | part (n z : Count) (p : Question I) (f : Bool → Tree)

def after (n z : Count) : Tree → Stage
  | .done true => .done (proposal z)
  | .done false => .tryNext n (next z)
  | .test p f => .part n z p f

def issue (n z : Count) (p : Question I) (f : Bool → Tree) :
    Request ⊕ (Question I × (Prop × Prop → Stage)) :=
  .inr (p,fun a => after n z (f (bit a)))

def initialStep (n z : Count) : Tree → Request ⊕ (Question I × (Prop × Prop → Stage))
  | .test p f => issue n z p f
  | .done _ => .inl (proposal z)

def rule : Reporting Stage
  | .done q => .inl q
  | .tryNext n z => initialStep n z (candidate n z)
  | .part n z p f => issue n z p f

def begin (n : Count) : Stage := .tryNext n zero

variable {s : World} {n z : Count} {q : Request}

theorem advance (t : Tree) (h : Returns rule s (after n z (.done (result s t))) q) :
    Returns rule s (after n z t) q := by
  induction t with
  | done => exact h
  | test p f ih => exact .query rfl (ih (bit (answer s p)) h)

theorem trial (h : Returns rule s (after n z (.done (tryAt (look s) n z))) q) :
    Returns rule s (.tryNext n z) q := by
  rw [← checks] at h
  have g := advance _ h
  obtain ⟨p,f,e⟩ := asks n z
  rw [e] at g
  cases g with
  | done h => contradiction
  | query t h => exact .query (by rw [rule,e]; exact t) h

theorem first_hit (i : ℕ) (h : Hit s n i) (r : ∀ j < i, ¬Hit s n j) :
    Returns rule s (begin n) (proposal (standard.symm i)) := by
  suffices ∀ j k, j+k = i → Returns rule s (.tryNext n (standard.symm j))
      (proposal (standard.symm i)) from this 0 i (zero_add _)
  intro j k
  induction k generalizing j with
  | zero =>
    intro e
    obtain rfl : j = i := by omega
    apply trial
    unfold Hit at h
    rw [h]
    exact .done rfl
  | succ k ih =>
    intro e
    apply trial
    rw [show tryAt (look s) n (standard.symm j) = false from Bool.eq_false_iff.mpr
      (r j (by omega))]
    exact ih (j+1) (by omega)

theorem returns_unique {S : Type} {f : Reporting S} {a : S} {q u : Request}
    (h : Returns f s a q) (k : Returns f s a u) : q = u := by
  induction h with
  | done e =>
    cases k with
    | done t => exact Sum.inl.inj (e.symm.trans t)
    | query t _ => rw [e] at t; contradiction
  | query e _ ih =>
    cases k with
    | done t => rw [e] at t; contradiction
    | query t g =>
      rw [e] at t
      cases Sum.inr.inj t
      exact ih g

theorem returns_output (e : ∃ q, Output s n q) :
    (∃ q, Returns rule s (begin n) q) ∧ ∀ q, Returns rule s (begin n) q → Output s n q := by
  obtain ⟨i,h,r,k⟩ := stopped e
  have a := first_hit i h r
  exact ⟨⟨_,a⟩,fun _ t => returns_unique a t ▸ k⟩

end
end ReasonProblem.Higher.Trial
