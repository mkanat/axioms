import ReasonProblem.Series.Omission

/-! Allow unbounded search for a certificate. Only the check of one
candidate must be a program of the arithmetic language. -/
namespace ReasonProblem.Thirds.Search
open Current Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

structure Replies (s : Search) where
  accept : Count → Count → Bool
  answerAt : Count → Count → Bool
  check : CheckedAt .num accept
  read : CheckedAt .num answerAt
  total : ∀ i, ∃ k, accept i k = true
  correct : ∀ i k, accept i k = true → s.Correct i (answerAt i k)

structure Estimates (s : Search) where
  accept : Count → Count → Bool
  reply : Count → Count → Ratio
  check : CheckedAt .num accept
  read : Writes Two (fun x => reply x.1 x.2)
  total : ∀ i, ∃ k, accept i k = true
  bound : ∀ i k, accept i k = true → Bounds s.items (reply i k)
  near : ∀ i k, accept i k = true → ∀ a, Bounds s.items a → reply i k ≤ᵣ a +ᵣ Ratio.eps i

variable {s : Search}

def Decision.allow (d : Decision s) : Replies s :=
  ⟨fun _ _ => true,fun i _ => d.answer i,givenAnswer _ true,
    d.program.extend .num,fun _ => ⟨zero,rfl⟩,fun i _ _ => ⟨d.yes i,d.no i⟩⟩

def ofName {x : Name} (h : Least s.items x) : Estimates s :=
  ⟨fun _ _ => true,fun i _ => x.hi i,givenAnswer _ true,x.upper.extend .num,
    fun _ => ⟨zero,rfl⟩,fun i _ _ j => (h.1 j).chain (x.high_bound i),
    fun i _ _ _ k => (x.narrow i).chain ((h.2 _ k i zero).add (Ratio.refl _))⟩

def Negative (s : Search) (f : Count → Count → Bool) :=
  ∀ i, (∃ k, f i k = true) ↔ ¬s.Appears i

def Replies.reject (d : Replies s) (i k : Count) := d.accept i k && !(d.answerAt i k)
def Replies.rejects (d : Replies s) : CheckedAt .num d.reject :=
  and d.check (negate d.read)

theorem Replies.negative (d : Replies s) : s.Negative d.reject := by
  intro i
  constructor
  · rintro ⟨k,r⟩ h
    obtain ⟨a,b⟩ := (both_iff _ _).mp r
    exact (negate_iff _).mp b ((d.correct i k a).1 h)
  intro h
  obtain ⟨k,a⟩ := d.total i
  exact ⟨k,(both_iff _ _).mpr ⟨a,(negate_iff _).mpr ((d.correct i k a).2 h)⟩⟩

end ReasonProblem.Thirds.Search

namespace ReasonProblem.Thirds
open Current Selection Quantity CollectionOrderSyntax CollectionRatioSyntax
  Measure MeasureNotation Script Instructions Arity Simulate

def attempt (i m : Count) :=
  agrees (trial (firstPart m) i (key i (secondPart m))) (next zero)

def inspect : CheckedAt .num attempt :=
  let i := previous .num .num
  let m := last .num .num
  eq (evaluate (firstProgram.after m) i (couple i (secondProgram.after m)))
    (value Two (next zero))

def full : Search := ⟨attempt,inspect⟩

theorem full_at (p : Code .num .num) :
    full.Appears (Simulate.write p) ↔
      ∃ k, eval p (key (Simulate.write p) k) = zero := by
  let i := Simulate.write p
  constructor
  · rintro ⟨m,h⟩
    refine ⟨secondPart m,?_⟩
    have t : trial (firstPart m) i (key i (secondPart m)) = next zero :=
      (agrees_iff _ _).mp h
    rcases Returns.safe (all_runs p (key i (secondPart m))) (firstPart m) with e|e
    · exact (Arithmetic.no_zero _ (t.symm.trans e)).elim
    exact Arithmetic.cancel (e.symm.trans t)
  rintro ⟨k,h⟩
  obtain ⟨m,e⟩ := Returns.ready (all_runs p (key i k))
  refine ⟨key m k,?_⟩
  change attempt i (key m k) = true
  rw [attempt,firstPart_key,secondPart_key]
  exact (agrees_iff _ _).mpr ((e _ (le_self _)).trans (congrArg next h))

def negateResult {b : Count → Count → Bool} (a : CheckedAt .num b) :
    Makes .num (fun n => if b (firstPart n) (secondPart n) then zero else next zero) :=
  conditional (a.after (firstProgram.withOther secondProgram)) (value _ zero) (value _ (next zero))

theorem no_negative {b : Count → Count → Bool} (a : CheckedAt .num b)
    (e : full.Negative b) : False := by
  let p := negateResult a
  let i := Simulate.write p.code
  have test (k : Count) : eval p.code (key i k) = zero ↔ b i k = true := by
    rw [p.ok (key i k),firstPart_key,secondPart_key]
    cases b i k
    · exact ⟨fun h => (Arithmetic.no_zero _ h).elim,fun h => (Bool.false_ne_true h).elim⟩
    exact ⟨fun _ => rfl,fun _ => rfl⟩
  have h : full.Appears i ↔ ¬full.Appears i :=
    (full_at p.code).trans ((exists_congr test).trans (e _))
  exact (fun t => t (h.mpr t)) (fun u => h.mp u u)

theorem no_replies : ¬Nonempty full.Replies :=
  fun ⟨d⟩ => no_negative d.rejects d.negative

theorem missing : ¬∃ x, Least full.items x :=
  fun ⟨_,h⟩ => no_replies ⟨(Search.recover h.locator).allow⟩

end ReasonProblem.Thirds
