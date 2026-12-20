import ReasonProblem.Prediction.Index

/-! A run of the search checks the indices in order. Only a
nonzero program answer calls for an observation of the participants.
An answer relation is used to state what counts as a truthful reply.
The program does not take this relation as data. -/
namespace ReasonProblem.Prediction
open Current Arithmetic Quantity CollectionOrderSyntax Selection Script Written Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Rewriting

abbrev Query := ReasonSpace.Paper.Answers Label

def May (n : Count) := Permitted (subject n) (firstChoice n) (secondChoice n)
def forecastAt (n : Count) :=
  forecast (info (subject n)) (info (firstChoice n)) (info (secondChoice n))
def Holds (r : Query) (n : Count) := r (subject n) (firstChoice n) (secondChoice n)
def Answers (r : Query) := ∀ p x y, Permitted p x y → ∃ b : Bool, b = true ↔ r p x y
def Witness (r : Query) (p x y : Word) :=
  Permitted p x y ∧ ¬(forecast (info p) (info x) (info y) = true ↔ r p x y)

def Produced (n z : Count) := Nonempty (Run trial.code (.num n) (.num z))

theorem produced (n z : Count) : Produced n z ↔ z = output n := by
  constructor
  · rintro ⟨u⟩
    exact (correct u).symm.trans (indexed n)
  rintro rfl
  let d := run trial.code (.num n)
  have e : d.1 = .num (content d.1) := (supplies d.1).down
  have f : d.1 = .num (output n) :=
    e.trans (congrArg Data.num ((answer trial.code (.num n)).trans (indexed n)))
  exact ⟨Eq.mp (congrArg (Run trial.code (.num n)) f) d.2⟩

theorem ok_iff (n : Count) :
    ask (subject n) (firstChoice n) (secondChoice n) = true ↔ May n := allowed_iff _ _ _

theorem rejected (n : Count) : Produced n zero ↔ ¬May n :=
  (produced _ _).trans (eq_comm.trans (denied _ _ _))

theorem on_question (n : Count) (h : May n) (b : Bool) :
    Produced n (codeFor true b) ↔ b = forecastAt n := by
  have e : output n = codeFor true (forecastAt n) := by
    unfold output resultOf
    rw [(ok_iff n).mpr h]
    rfl
  apply (produced _ _).trans
  rw [e]
  cases b <;> cases forecastAt n
  · exact ⟨fun _ => rfl,fun _ => rfl⟩
  · exact ⟨fun h => (no_zero zero (cancel h.symm)).elim,fun h => (Bool.false_ne_true h).elim⟩
  · exact ⟨fun h => (no_zero zero (cancel h)).elim,fun h => (Bool.false_ne_true h.symm).elim⟩
  exact ⟨fun _ => rfl,fun _ => rfl⟩

def differs (b a : Bool) := if b then !a else a
theorem unequal (b a : Bool) : differs b a = true ↔ ¬(b = true ↔ a = true) := by
  cases b <;> cases a
  · exact ⟨fun h => (Bool.false_ne_true h).elim,fun h => (h Iff.rfl).elim⟩
  · exact ⟨fun _ e => Bool.false_ne_true (e.mpr rfl),fun _ => rfl⟩
  · exact ⟨fun _ e => Bool.false_ne_true (e.mp rfl),fun _ => rfl⟩
  exact ⟨fun h => (Bool.false_ne_true h).elim,fun h => (h Iff.rfl).elim⟩

def Check (r : Query) (n : Count) (stop : Bool) :=
  (Produced n zero ∧ stop = false) ∨
  (May n ∧ ∃ b a : Bool, Produced n (codeFor true b) ∧
    (a = true ↔ Holds r n) ∧ differs b a = stop)

variable {r : Query}

theorem complete (h : Answers r) (n : Count) : ∃ b, Check r n b := by
  cases e : ask (subject n) (firstChoice n) (secondChoice n)
  · exact ⟨false,.inl ⟨(rejected n).mpr (fun f =>
      Bool.false_ne_true (e.symm.trans ((ok_iff n).mpr f))),rfl⟩⟩
  have g := (ok_iff n).mp e
  obtain ⟨a,f⟩ := h _ _ _ g
  exact ⟨_,.inr ⟨g,_,a,(on_question n g _).mpr rfl,f,rfl⟩⟩

theorem hit {n : Count} {b : Bool} (h : Check r n b) : b = true ↔
    Witness r (subject n) (firstChoice n) (secondChoice n) := by
  rcases h with ⟨u,rfl⟩|⟨e,t,a,k,h,rfl⟩
  · exact ⟨fun f => (Bool.false_ne_true f).elim,fun f => ((rejected _).mp u f.1).elim⟩
  cases (on_question _ e _).mp k
  exact (unequal _ _).trans ⟨fun f => ⟨e,fun g => f (g.trans h.symm)⟩,
    fun f g => f.2 (g.trans h)⟩

inductive Reaches (r : Query) : Count → Prop where
  | start : Reaches r zero
  | more : Reaches r n → Check r n false → Reaches r (next n)

def Found (r : Query) := ∃ n, Reaches r n ∧ Check r n true

theorem progress (h : Answers r) : ∀ n, Found r ∨ Reaches r n := by
  apply Attach.every (fun n => Found r ∨ Reaches r n)
  · exact .inr .start
  intro n ih
  rcases ih with f|g
  · exact .inl f
  obtain ⟨(_|_),e⟩ := complete h n
  · exact .inr (.more g e)
  exact .inl ⟨_,g,e⟩

theorem finds (h : Answers r) : Found r ↔ ∃ p x y, Witness r p x y := by
  constructor
  · rintro ⟨n,_,e⟩
    exact ⟨_,_,_,(hit e).mp rfl⟩
  rintro ⟨p,x,y,w⟩
  rcases progress h (stage p x y) with f|g
  · exact f
  obtain ⟨b,e⟩ := complete h (stage p x y)
  obtain ⟨a,c,d⟩ := includes p x y
  have s : b = true := (hit e).mpr (by rw [a,c,d]; exact w)
  exact ⟨_,g,s ▸ e⟩

theorem passed {n : Count} (h : Reaches r n) :
    ∀ i, i <ₙ n → ¬Witness r (subject i) (firstChoice i) (secondChoice i) := by
  induction h with
  | start => exact fun i k => (not_lt_zero i k).elim
  | @more n _ e ih =>
    intro i k
    rcases (lt_next.mp k).cases with rfl|f
    · exact fun u => Bool.false_ne_true ((hit e).mpr u)
    exact ih i f

theorem continues (h : Answers r) : (∀ n, Reaches r n) ↔ ¬Found r := by
  constructor
  · rintro a ⟨n,_,e⟩
    exact passed (a (next n)) n (before _) ((hit e).mp rfl)
  exact fun g n => (progress h n).resolve_left g

theorem first_hit {m n : Count} (u : Reaches r m) (a : Check r m true)
    (v : Reaches r n) (b : Check r n true) : m = n :=
  (Le.of_not_lt fun h => passed u _ h ((hit b).mp rfl)).same
    (Le.of_not_lt fun h => passed v _ h ((hit a).mp rfl))

end ReasonProblem.Prediction
