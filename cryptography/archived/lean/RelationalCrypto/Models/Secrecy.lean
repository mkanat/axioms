import RelationalCrypto.Observer.Transcript
import RelationalCrypto.Observer.InspectionWork
import RelationalCrypto.Mask

/-! Observable transcripts and the quantifiers of Definition 2. An instance
is a law together with an admissible target tuple. The procedure type ranges
over the implementations allowed by the chosen protocol and access grade. -/

-- Form 0 and the transcript criterion use only the protocol and its observations.
assert_not_exists ObserverAxioms.Comparison.comparePairs RelationalSpace.Intersections.Frame
  RelationalTime.Clock.Phase

namespace RelationalCrypto.Transcript
open RelationalTime

theorem debit_complete (budget : List Unit) (steps : List I) (rest : List Unit) :
    debit (some budget) steps = some (some rest) ↔
      budget = steps.map (fun _ => ()) ++ rest := by
  induction steps generalizing budget with
  | nil => cases budget <;> simp [debit]
  | cons i steps ih =>
    cases budget with
    | nil => simp [debit]
    | cons mark budget => cases mark; simp [debit, ih]

theorem debit_insufficient (budget : List Unit) (steps : List I) :
    debit (some budget) steps = none ↔ budget.length < steps.length := by
  induction steps generalizing budget with
  | nil => cases budget <;> simp [debit]
  | cons i steps ih => cases budget <;> simp [debit, ih]

theorem completed_call (rest : List Unit) (steps : List I) (out : O) (changes : List Unit → F) :
    let spent := steps.map fun _ => ()
    observeCall (some (spent ++ rest)) steps out changes = (.completed out spent (changes spent), some rest) := by
  simp only [observeCall, (debit_complete _ _ _).mpr rfl]

theorem pending_call {budget : List Unit} {steps : List I} (over : budget.length < steps.length)
    (out : O) (changes : List Unit → F) :
    observeCall (some budget) steps out changes = (.pending budget (changes budget), some []) := by
  simp [observeCall, (debit_insufficient budget steps).mpr over]

/-- A candidate call matches a pending observation precisely when it is still
running at this budget and has produced the same public history through it. -/
theorem pending_iff (budget : List Unit) (steps : List I) (out : O)
    (changes : List Unit → F) (seen : F) :
    (observeCall (some budget) steps out changes).1 = .pending budget seen ↔
      budget.length < steps.length ∧ changes budget = seen := by
  cases spent : debit (some budget) steps with
  | none => simp [observeCall, spent, (debit_insufficient budget steps).mp spent]
  | some rest =>
    have finished : ¬ budget.length < steps.length := fun h => by
      have := (debit_insufficient budget steps).mpr h
      simp_all
    simp [observeCall, spent, finished]

/-- Observe the very same call twice. Before its next inspection the answer
is pending. At its final inspection the answer and full visible history appear. -/
theorem call_at_two_horizons (before : List I) (next : I) (after : List I)
    (out : O) (changes : List Unit → F) :
    let early := before.map fun _ => ()
    let steps := before ++ next :: after
    let full := steps.map fun _ => ()
    observeCall (some early) steps out changes = (.pending early (changes early), some []) ∧
      observeCall (some full) steps out changes = (.completed out full (changes full), some []) := by
  dsimp only
  constructor
  · apply pending_call
    simp only [List.length_map, List.length_append, List.length_cons]
    omega
  · simpa only [List.append_nil] using completed_call [] (before ++ next :: after) out changes

/-- At every finite horizon, prefixing a call by sufficiently many inspections
of the same pair of differences delays its answer past that horizon. The underlying
function and its unpadded evaluation may be held fixed. -/
theorem padded_first_call (budget : List Unit) (inspect : I) (original : List I)
    (out : O) (changes : List Unit → F) :
    observeCall (some budget) (inspect :: (budget.map (fun _ => inspect) ++ original)) out changes =
      (.pending budget (changes budget), some []) := by
  apply pending_call
  simp only [List.length_cons,List.length_append,List.length_map]
  omega

/-- A forward query still pending at the observed horizon must also
pass Task A's freshness rule. The oracle response never takes the hidden target
as an argument to this test. -/
theorem fresh_forward (pos : P → X) (targets : List X) (q : P) (reply : Reply O F)
    (history : List (Action P C Q × Reply O F)) :
    Fresh pos targets ((.forward q, reply) :: history) ↔ pos q ∉ targets ∧ Fresh pos targets history := by
  simp [Fresh]

abbrev Horizon := Option (List Unit)

structure Protocol (World Initial A R Procedure : Type) where
  initial : World → Initial
  respond : Horizon → World → View Initial (A × R) → A → R
  next : Procedure → Horizon → View Initial (A × R) → Next A
  eligible : World → View Initial (A × R) → Prop

structure Call (Output Visible : Type) where
  inspections : List DifferenceTest
  output : Output
  changes : List Unit → Visible

/-- This oracle experiment exposes elapsed work. Its cost follows the questions
on the actual branch, including when different answers lead to unequal costs. -/
def Call.inspectionTree (tree : InspectionTree Q) (read : Q → Bool)
    (kind : Q → DifferenceTest) (changes : List Unit → F) : Call Bool F :=
  let (answer, questions) := tree.run read
  ⟨questions.map kind, answer, changes⟩

abbrev PublicView (P C Q K V O F : Type) :=
  View (InitialView C K V) (Action P C Q × Reply O F)

def Reply.elapsed : Reply O F → List Unit
  | .completed _ ticks _ | .pending ticks _ => ticks

/-- The newest event is stored first. Only ticks through the chosen horizon
are included in this view. -/
def remaining (budget : Horizon) : List (A × Reply O F) → Horizon
  | [] => budget
  | (_,r) :: events => (debit (remaining budget events) r.elapsed).getD (some [])

/-- Concrete form of the four grades. The world can be the subtype of admissible
law–tuple pairs. Presentations, structural facts and visible frame changes are
part of the public types. Only the law and public view enter oracle answers.
Freshness for a forward call is checked subsequently on its submitted position. -/
def queryProtocol [DecidableEq Y] (grade : Grade) (taskA : Bool) (law : W → L)
    (targetInputs : W → List X) (targetOutputs : W → List C) (known : W → List K) (context : W → V)
    (inputPos : P → X) (outputPos : C → Y)
    (localStep : PublicView P C Q K V O F → Q → Call O F)
    (forward : L → PublicView P C Q K V O F → P → Call O F)
    (inverse : L → PublicView P C Q K V O F → C → Call O F)
    (choose : Program → Horizon → PublicView P C Q K V O F → Next (Action P C Q))
    (atHorizon : Program → Horizon → PublicView P C Q K V O F → Option Bool) :
    Protocol W (InitialView C K V) (Action P C Q) (Reply O F) Program where
  initial w := initialView grade (targetOutputs w) (known w) (context w)
  next p h := permittedNext grade outputPos taskA (choose p h) (atHorizon p h)
  respond h w v a :=
    let call := match a with
      | .localStep q => localStep v q
      | .forward p => forward (law w) v p
      | .inverse c => inverse (law w) v c
    (observeCall (remaining h v.history) call.inspections call.output call.changes).1
  eligible w v := taskA = true → Fresh inputPos (targetInputs w) v.history

namespace Protocol
variable (E : Protocol W I A R P)
abbrev Terminal (p : P) (h : Horizon) (w : W) (v : View I (A × R)) (b : Option Bool) :=
  Reach E.initial (E.respond h) (E.next p h) w v ∧ E.next p h v = .halt b

def Total (p : P) (h : Horizon) := ∀ w, ∃ v b, E.Terminal p h w v b

def Sound (t : W → Bool) (p : P) (h : Horizon) :=
  ∀ w v b, E.Terminal p h w v (some b) → t w = b

def CannotCertify (p : P) (h : Horizon) (w : W) :=
  ∀ v b, E.Terminal p h w v (some b) → ¬ E.eligible w v

def Unrecoverable (t : W → Bool) :=
  ∀ p h w v verdict, E.Terminal p h w v verdict →
    ∀ b : Bool, ∃ candidate, Replay E.initial (E.respond h) candidate v ∧ t candidate = b

/-- No common bound is imposed on the witnessing finite executions. -/
def FiniteDecision (t : W → Bool) :=
  ∃ p, E.Sound t p none ∧ ∀ w, ∃ v b, E.Terminal p none w v (some b) ∧ E.eligible w v

inductive Strength where
  | uniform | worstCase

def Abstention (strength : Strength) (budget : List Unit) (t : W → Bool) :=
  ∀ p, E.Total p (some budget) → E.Sound t p (some budget) →
    match strength with
    | .uniform => ∀ w, E.CannotCertify p (some budget) w
    | .worstCase => ∃ w, E.CannotCertify p (some budget) w

def BoundedSecrecy (strength : Strength) (budget : List Unit) (t : W → Bool) :=
  E.FiniteDecision t ∧ E.Abstention strength budget t

theorem unrecoverable_abstains {t : W → Bool} (ambiguous : E.Unrecoverable t)
    {p h w v b} (sound : E.Sound t p h) (ran : E.Terminal p h w v (some b)) : False := by
  obtain ⟨candidate, agrees, opposite⟩ := ambiguous p h w v (some b) ran (!b)
  have correct := sound candidate v b ⟨ran.1.on_candidate agrees, ran.2⟩
  cases b <;> simp_all

theorem unrecoverable_uniform {t : W → Bool} (ambiguous : E.Unrecoverable t) (budget : List Unit) :
    E.Abstention .uniform budget t :=
  fun _ _ sound _ _ _ ran => (E.unrecoverable_abstains ambiguous sound ran).elim

/-- An actual law and target tuple suffice for disjointness, even when there
is no uniform finite bound on the deciding procedure. -/
theorem regimes_disjoint (actual : W) {t : W → Bool} (ambiguous : E.Unrecoverable t)
    {s budget} (bounded : E.BoundedSecrecy s budget t) : False := by
  obtain ⟨p, sound, decides⟩ := bounded.1
  obtain ⟨v, b, ran, _⟩ := decides actual
  exact E.unrecoverable_abstains ambiguous sound ran

/-- One admitted procedure with a fresh sound certificate refutes uniform
abstention. Refuting worst-case abstention requires covering every instance. -/
theorem refute_uniform {t : W → Bool} {budget p w v b} (total : E.Total p (some budget))
    (sound : E.Sound t p (some budget)) (ran : E.Terminal p (some budget) w v (some b))
    (fresh : E.eligible w v) : ¬ E.Abstention .uniform budget t :=
  fun all => all p total sound w v b ran fresh

theorem refute_worstCase {t : W → Bool} {budget p} (total : E.Total p (some budget))
    (sound : E.Sound t p (some budget))
    (decides : ∀ w, ∃ v b, E.Terminal p (some budget) w v (some b) ∧ E.eligible w v) :
    ¬ E.Abstention .worstCase budget t := by
  intro lower
  obtain ⟨w, abstains⟩ := lower p total sound
  obtain ⟨v,b,ran,fresh⟩ := decides w
  exact abstains v b ran fresh

/-- Principle 1 requires the chosen strength of abstention for each nontrivial
relational predicate in the stated class. -/
def Hides (relation : (W → Bool) → Prop) (strength : Strength) (budget : List Unit) :=
  ∀ t, relation t → (∃ u v, t u ≠ t v) → E.Abstention strength budget t

/-- A transcript invariant shared by a whole family rules out membership on
an observed violation, regardless of the hidden choice of family member. -/
theorem violation_excludes {family : W → Prop} {test : View I (A × R) → Bool}
    {p h w v result} (invariant : ∀ candidate view b, family candidate →
      E.Terminal p h candidate view b → test view = true)
    (ran : E.Terminal p h w v result) (failure : test v = false) : ¬ family w :=
  fun member => Bool.noConfusion ((invariant w v result member ran).symm.trans failure)

/-- With a ciphertext-only view, all subsequent computations use public
inputs. The initial presentation includes any visible context and costs. -/
def ciphertextOnly (present : W → I) (publicReply : Horizon → View I (A × R) → A → R)
    (choose : P → Horizon → View I (A × R) → Next A) : Protocol W I A R P where
  initial := present
  respond h _ := publicReply h
  next := choose
  eligible _ _ := True

theorem ciphertextOnly_unrecoverable (present : W → I) (publicReply : Horizon → View I (A × R) → A → R)
    (choose : P → Horizon → View I (A × R) → Next A) (t : W → Bool)
    (both : ∀ w b, ∃ other, present other = present w ∧ t other = b) :
    (ciphertextOnly present publicReply choose).Unrecoverable t := by
  intro p h w v verdict ran b
  obtain ⟨candidate, same, target⟩ := both w b
  refine ⟨candidate, ?_, target⟩
  obtain ⟨reached,stopped⟩ := ran
  clear stopped
  induction reached with
  | start => simpa only [Replay, ciphertextOnly] using same
  | step _ _ _ ih => rw [Replay]; exact ⟨ih, rfl⟩

theorem formZero_regimeOne {Point : Type} [DecidableEq Point] {a b : Point} (distinct : a ≠ b)
    (publicReply : Horizon → View (Mask.Message a b) (A × R) → A → R)
    (choose : P → Horizon → View (Mask.Message a b) (A × R) → Next A)
    (t : Mask.Message a b → Bool) (nontrivial : ∀ value, ∃ m, t m = value) :
    (ciphertextOnly Mask.publicView publicReply choose).Unrecoverable (fun w => t w.1) := by
  apply ciphertextOnly_unrecoverable
  intro w value
  obtain ⟨m, hm⟩ := nontrivial value
  obtain ⟨candidate, msg, seen⟩ := Mask.public_ambiguity distinct w m
  exact ⟨candidate, seen, msg ▸ hm⟩

end Protocol
end RelationalCrypto.Transcript
