import ReasonProblem.Continuum.Strategy

/-! Replace each access to a numerical address by the actual legal
questions of the reader. Every successful run is preserved and reflected. -/
namespace ReasonProblem.Higher.Expand
open ReasonSpace Current StabilitySearch Completions Possibility Reader
open Continuum (Tree plan bit)
open Decision
noncomputable section

def result (s : World) : Tree → Bool
  | .done b => b
  | .test q f => result s (f (bit (answer s q)))

def tree (n : Count) : Tree := plan (useAt 0 1 n) start_ok

theorem unfolds (n : Count) : ∃ q f, tree n = .test q f := by
  unfold tree
  cases useAt (0:I) 1 n <;> exact ⟨_,_,rfl⟩

theorem evaluated (s : World) (n : Term I) {w : PairOf I} {u : Band} (h : Describes w u) :
    result s (plan n h) = (walk (turn s) n w).1 := by
  induction n generalizing w u with
  | point => rfl
  | joint _ n _ ih =>
    let b := turn s (middle w)
    let c := turn s (middle (side w b))
    exact ih (h.block b c)

theorem reads (s : World) (n : Count) : result s (tree n) = look s n :=
  evaluated s _ start_ok

inductive Box (S : Type) where
  | base (a : S)
  | query (q : Question I) (f : Bool → Tree) (k : Bool → S)

variable {S : Type}

def pending (k : Bool → S) : Tree → Box S
  | .done b => .base (k b)
  | .test q f => .query q f k

abbrev Command (S : Type) := Bool ⊕ (Question I × (Prop × Prop → Box S))

def issue (q : Question I) (f : Bool → Tree) (k : Bool → S) : Command S :=
  .inr (q,fun a => pending k (f (bit a)))

def begin (k : Bool → S) : Tree → Command S
  | .test q f => issue q f k
  | .done b => .inl b

def start : Bool ⊕ (Count × (Bool → S)) → Command S
  | .inl b => .inl b
  | .inr (n,k) => begin k (tree n)

def expand (rule : Strategy S Count Bool) : Rule I (Box S)
  | .base a => start (rule a)
  | .query q f k => issue q f k

def nextState (s : World) : Box S → S
  | .base a => a
  | .query q f k => k (result s (.test q f))

theorem next_pending (s : World) (k : Bool → S) (t : Tree) :
    nextState s (pending k t) = k (result s t) := by cases t <;> rfl

variable {rule : Strategy S Count Bool} {s : World} {a : S} {b : Bool}

theorem proceed (k : Bool → S) (t : Tree)
    (h : Returns answer (expand rule) s (.base (k (result s t))) b) :
    Returns answer (expand rule) s (pending k t) b := by
  induction t with
  | done => exact h
  | test q f ih => exact .query rfl (ih (bit (answer s q)) h)

theorem run (h : Returns look rule s a b) :
    Returns answer (expand rule) s (.base a) b := by
  induction h with
  | done e => exact .done (by rw [expand,e]; rfl)
  | @query a n k b e _ ih =>
    obtain ⟨q,f,t⟩ := unfolds n
    rw [← reads,t] at ih
    have r := proceed k (.test q f) ih
    cases r with
    | done t' => contradiction
    | query u h =>
      exact .query (by rw [expand,e,start,t]; exact u) h

theorem reflect {p : Box S} (h : Returns answer (expand rule) s p b) :
    Returns look rule s (nextState s p) b := by
  induction h with
  | @done p b e =>
    cases p with
    | query => contradiction
    | base a =>
      rw [expand] at e
      cases u : rule a with
      | inl t =>
        rw [u,start] at e
        cases Sum.inl.inj e
        exact .done u
      | inr x =>
        obtain ⟨n,k⟩ := x
        obtain ⟨_,_,t⟩ := unfolds n
        rw [u,start,t] at e
        contradiction
  | @query p q k b e _ ih =>
    cases p with
    | query r f g =>
      change Sum.inr (r,fun a => pending g (f (bit a))) = _ at e
      cases Sum.inr.inj e
      rw [next_pending] at ih
      exact ih
    | base a =>
      rw [expand] at e
      cases u : rule a with
      | inl t => rw [u,start] at e; contradiction
      | inr x =>
        obtain ⟨n,g⟩ := x
        obtain ⟨r,f,t⟩ := unfolds n
        rw [u,start,t,begin,issue] at e
        cases Sum.inr.inj e
        rw [next_pending] at ih
        refine .query u ?_
        rw [← reads,t]
        exact ih

theorem exact_run :
    Returns answer (expand rule) s (.base a) b ↔ Returns look rule s a b :=
  ⟨fun h => reflect h,run⟩

end
end ReasonProblem.Higher.Expand
