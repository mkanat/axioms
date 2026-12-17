import ReasonProof.Search
import ReasonProof.Records
import ReasonSpace.Consequences.Decisions.Comparisons

namespace ReasonProof.Switch
open ReasonSpace.Paper ReasonProblem.Structural Reuse
abbrev State := Laws (Fin 3) × Bool

def first (s : Laws (Fin 3)) := s.favors (atom 0) (atom 1) (atom 2)
def second (s : Laws (Fin 3)) := s.favors (atom 1) (atom 0) (atom 2)

def goal (x : State) := if x.2 then second x.1 else first x.1
def swap (x : State) : State := (x.1, !x.2)
def start (x : State) := goal x ∧ goal (swap x)
def step (x y : State) := y = swap x

def two (c : Bool) (x : State) := if c then goal (swap x) else goal x
def one (_ : Unit) (x : State) := goal x

theorem twice (x : State) : swap (swap x) = x := by
  simp [swap]

theorem together : Stable start step two (all Bool) := by
  intro c _
  constructor
  · intro x h
    cases c
    · exact h.1
    · exact h.2
  · intro x y e k
    change y = swap x at e
    subst y
    cases c
    · exact k true True.intro
    change goal (swap (swap x))
    rw [twice]
    exact k false True.intro

theorem safe : Below (Reached start step) goal :=
  fun x h => maintained start step two together x h false True.intro

theorem states : (∃ x, start x) ∧ (∃ x, goal x ∧ ¬ goal (swap x)) := by
  have a : Ask (atom (0 : Fin 3)) (atom 1) (atom 2) := ask_atoms (by decide) (by decide) (by decide)
  have b : Ask (atom (1 : Fin 3)) (atom 0) (atom 2) := ask_atoms (by decide) (by decide) (by decide)
  let p : Fin 3 → ℝ := ![0, 1, 3]
  let q : Fin 3 → ℝ := ![0, 2, 3]
  have pi : Function.Injective p := by
    intro i j h
    fin_cases i <;> fin_cases j <;> norm_num [p] at *
  have qi : Function.Injective q := by
    intro i j h
    fin_cases i <;> fin_cases j <;> norm_num [q] at *
  refine ⟨⟨(ofDrawing p pi, false), ?_, ?_⟩, ⟨(ofDrawing q qi, false), ?_, ?_⟩⟩
  · apply ((converse p pi).favors a).mpr
    norm_num [mark_atom, p, Real.dist_eq]
  · apply ((converse p pi).favors b).mpr
    norm_num [mark_atom, p, Real.dist_eq]
  · apply ((converse q qi).favors a).mpr
    norm_num [mark_atom, q, Real.dist_eq]
  · intro h
    have wrong := ((converse q qi).favors b).mp h
    norm_num [mark_atom, q, Real.dist_eq] at wrong

theorem cannot_keep_one :
    ¬ ∃ K, Stable start step one K ∧ Below (Satisfies one K) goal := by
  obtain ⟨x, h, b⟩ := states.2
  have gone : Accounts start step one (fun _ => False) := by
    intro c
    exact .inr (excluded start step one (K := all Unit) (fun _ => .inl True.intro)
      (.inr ⟨x, swap x, rfl, fun _ _ => h, b⟩))
  exact no_proof start step one gone (swap x) (fun _ h => h.elim) b

/-- Even arbitrary reasoning about the current answer alone cannot make
an inductive assertion sufficient to prove the goal. -/
theorem single_record_fails : ¬ Records.ProofOf one step start goal := by
  obtain ⟨a, i⟩ := states.1
  obtain ⟨b, h, k⟩ := states.2
  rintro ⟨P, r, base, next, done⟩
  have same : Records.Same one a b := fun _ => iff_of_true i.1 h
  exact k (done _ (next b (swap b) (r a b same (base a i)) rfl))

theorem one_insufficient : ¬ Records.Enough one step :=
  fun enough => single_record_fails
    (enough start goal (fun _ _ e => (e ()).mp) safe)

/-- The pair of answers suffices for every goal about the pair, for any
starting cases. Agreement survives a role swap. -/
theorem both_sufficient : Records.Enough two step := by
  apply (Records.enough_iff two step).mpr
  intro x y z same e
  change z = swap y at e
  subst z
  refine ⟨swap x, continueAt _ _ (beginAt _ _ rfl) rfl, ?_⟩
  intro c
  cases c
  · exact same true
  change goal (swap (swap x)) ↔ goal (swap (swap y))
  rw [twice, twice]
  exact same false

theorem needs_both {K : Bool → Prop}
    (stable : Stable start step two K) (why : Below (Satisfies two K) goal) :
    K false ∧ K true := by
  obtain ⟨x, h, b⟩ := states.2
  have no : ¬ Satisfies two K (swap x) := fun g => b (why _ g)
  have left : K false := by
    by_contra missing
    apply no
    intro c hc
    cases c
    · exact (missing hc).elim
    change goal (swap (swap x))
    rwa [twice]
  refine ⟨left, ?_⟩
  by_contra missing
  apply b
  apply (stable false left).2 x (swap x) rfl
  intro c hc
  cases c
  · exact h
  exact (missing hc).elim

end ReasonProof.Switch
