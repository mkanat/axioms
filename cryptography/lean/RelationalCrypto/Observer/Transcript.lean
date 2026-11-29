import RelationalCrypto.Observer.Clock

/-! Public observations, query budgets and freshness in §§3 and 5.3.
A mark is one witnessed difference inspection. All point arguments denote
the positions presented in the shared frame. -/

namespace RelationalCrypto.Transcript

inductive Grade where
  | ciphertextOnly | knownPair | chosenQuery | chosenInverse
  deriving DecidableEq

inductive Action (P C Q : Type) where
  | localStep (operation : Q)
  | forward (position : P)
  | inverse (position : C)

def Grade.permits [DecidableEq Y] (grade : Grade) (position : C → Y) (targets : List Y)
    (taskA : Bool) : Action P C Q → Bool
  | .localStep _ => true
  | .forward _ => grade == .chosenQuery || grade == .chosenInverse
  | .inverse c => grade == .chosenInverse && !(taskA && targets.contains (position c))

/-- `none` is the unrestricted horizon. A finite horizon is the remaining
record of witness marks. Each entry of the schedule is one actual inspection. -/
def debit : Option (List Unit) → List I → Option (Option (List Unit))
  | none, _ => some none
  | some available, [] => some (some available)
  | some [], _ :: _ => none
  | some (_ :: available), _ :: rest => debit (some available) rest

/-- Charge a completed call or report exhaustion at the horizon. Its publicly
observable frame changes are supplied for the portion of the call actually run. -/
inductive Reply (Output Visible : Type) where
  | completed (output : Output) (elapsed : List Unit) (visible : Visible)
  | expired (elapsed : List Unit) (visible : Visible)

def observeCall (remaining : Option (List Unit)) (steps : List I) (output : Output)
    (publicChanges : List Unit → Visible) : Reply Output Visible × Option (List Unit) :=
  match debit remaining steps with
  | some leftover =>
    let elapsed := steps.map fun _ => ()
    (.completed output elapsed (publicChanges elapsed), leftover)
  | none =>
    let elapsed := remaining.getD []
    (.expired elapsed (publicChanges elapsed), some [])

/-- Includes attempted calls whose budget expired. Freshness is scored on the
submitted positions after the run, without revealing the hidden target to a caller. -/
def Fresh (position : P → X) (targets : List X) (history : List (Action P C Q × Reply Output Visible)) : Prop :=
  ∀ e ∈ history, ∀ p, e.1 = .forward p → position p ∉ targets

def score (fresh : Prop) [Decidable fresh] (verdict : Option Bool) : Option Bool :=
  if fresh then verdict else none

theorem score_certifies (fresh : Prop) [Decidable fresh] (verdict : Option Bool) (v : Bool) :
    score fresh verdict = some v ↔ fresh ∧ verdict = some v := by
  by_cases h : fresh <;> simp [score, h]

/-- The grade controls passive pairs. Presentations include the context the
recipient actually sees, including public nonces and any supplied facts. -/
structure InitialView (Cipher PresentedPair Context : Type) where
  targets : List Cipher
  known : List PresentedPair
  context : Context

def initialView (grade : Grade) (targets : List C) (pairs : List K) (context : V) :
    InitialView C K V :=
  ⟨targets, if grade = .ciphertextOnly then [] else pairs, context⟩

/-- A procedure decides from its public information. The history is stored in
reverse order so extension needs no search. -/
structure View (Initial Event : Type) where
  initial : Initial
  history : List Event

inductive Next (A : Type) where
  | halt (verdict : Option Bool)
  | issue (action : A)

/-- Compute a callable strategy from the access grade and its public history.
After expiry only an already certified verdict can be retained. -/
def permittedNext [DecidableEq Y] (grade : Grade) (position : C → Y) (taskA : Bool)
    (choose : View (InitialView C K V) (Action P C Q × Reply O F) → Next (Action P C Q))
    (priorVerdict : View (InitialView C K V) (Action P C Q × Reply O F) → Option Bool)
    (v : View (InitialView C K V) (Action P C Q × Reply O F)) : Next (Action P C Q) :=
  match v.history with
  | (_, .expired ..) :: _ => .halt (priorVerdict v)
  | _ =>
    match choose v with
    | .halt b => .halt b
    | .issue a =>
      if grade.permits position (v.initial.targets.map position) taskA a then .issue a else .halt none

/-- A trace can be replayed on a candidate law and target tuple by replaying
its public prefix and matching each response, including charges and expiry. -/
def Replay (initial : W → Initial) (respond : W → View Initial (A × R) → A → R)
    (w : W) : View Initial (A × R) → Prop
  | ⟨start, []⟩ => initial w = start
  | ⟨start, (a,r) :: past⟩ =>
    Replay initial respond w ⟨start, past⟩ ∧ respond w ⟨start, past⟩ a = r

/-- The execution rule sees only the public view. The protocol controls legal
actions and whether the last response ended execution by budget expiry. -/
inductive Reach (initial : W → Initial) (respond : W → View Initial (A × R) → A → R)
    (next : View Initial (A × R) → Next A) (w : W) : View Initial (A × R) → Prop where
  | start : Reach initial respond next w ⟨initial w, []⟩
  | step {v : View Initial (A × R)} (past : Reach initial respond next w v)
      (a : A) (issue : next v = .issue a) :
      Reach initial respond next w ⟨v.initial, (a, respond w v a) :: v.history⟩

theorem Reach.replays (h : Reach initial respond next w v) : Replay initial respond w v := by
  induction h with
  | start => simp [Replay]
  | step _ _ _ ih => rw [Replay]; exact ⟨ih, rfl⟩

/-- Matching every public observation reproduces this very adaptive run,
including its chosen actions. No reachability restriction is lost by replay. -/
theorem Reach.on_candidate (h : Reach initial respond next actual view)
    (agrees : Replay initial respond candidate view) : Reach initial respond next candidate view := by
  induction h with
  | start => rw [Replay] at agrees; rw [← agrees]; exact .start
  | step _ a choice ih =>
    rw [Replay] at agrees
    exact agrees.2 ▸ Reach.step (ih agrees.1) a choice

theorem sound_iff (initial : W → Initial) (respond : W → View Initial (A × R) → A → R)
    (next : View Initial (A × R) → Next A) (target : W → Bool) :
    (∀ w v b, Reach initial respond next w v → next v = .halt (some b) → target w = b) ↔
    ∀ w v b, Reach initial respond next w v → next v = .halt (some b) →
      ∀ candidate, Replay initial respond candidate v → target candidate = b := by
  constructor
  · intro sound w v b ran stopped candidate agrees
    exact sound _ _ _ (ran.on_candidate agrees) stopped
  · intro uniform w v b ran stopped
    exact uniform w v b ran stopped w ran.replays

end RelationalCrypto.Transcript
