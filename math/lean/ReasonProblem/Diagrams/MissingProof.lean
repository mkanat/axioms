import ReasonProblem.Diagrams.ProofReading

/-! A concrete question which the full two-sorted calculus cannot prove. The
check is constructive, including the consistency of the calculus with its own
classical rule. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

def twice (U : Sign → Prop) (s : Sign) := ¬¬U s

theorem doubled (U : Sign → Prop) : answers (twice U) :=
  fun _ => Firm.imp Firm.no

variable {V : Type}

theorem stableTest (U : Sign → Prop) (h : answers U) (r : Rules V) (ρ : V → Sign) :
    Firm (r.test signs U ρ) := by
  induction r with
  | mark _ => exact h _
  | given _ _ ih => exact Firm.imp (ih _)
  | both _ _ l k => exact (l _).and (k _)
  | every _ ih => exact Firm.forallOver fun _ => ih _

theorem strengthen (U : Sign → Prop) (r : Rules V) (ρ : V → Sign) :
    r.test signs U ρ → r.test signs (twice U) ρ := by
  induction r with
  | mark p => exact fun h n => n h
  | given p q ih =>
    intro f x
    apply stableTest _ (doubled U) q ρ
    exact fun n => x fun k => n (ih _ (f k))
  | both _ _ l k => exact fun h => ⟨l _ h.1,k _ h.2⟩
  | every _ ih => exact fun h x => ih _ (h x)

theorem inspection : Inspection signs answers calculus := by
  refine ⟨twice verifies,doubled _,strengthen _ _ _ closed,?_⟩
  intro p t h
  rw [self_read] at h
  rw [self_read]
  apply (input p t (fun _ => tip) (fun _ => noneAt)).mp
  apply (truth _ _ _).property
  exact fun n => h fun u => n (u (fun _ => tip) (fun _ => noneAt))

def diagonalInput := text (question calculus)

theorem gap : Says signs answers (question calculus) diagonalInput := by
  have h := (fixed signs answers calculus).mpr inspection.missing
  rw [self_read] at h
  exact h

theorem no_proof : ¬Written calculus (atSelf calculus) := unmarked inspection

def assertion (t p : Sign) := arrow (eqn (letter tip) (quote t)) p

theorem record {t p : Sign} (h : Written calculus (proved (assertion t p))) :
    Written calculus (goal t p) := by
  have k : Closed signs principles (Written calculus) :=
    (written_closed calculus).2.2.2.2
  exact k.2.2 t p h

theorem unavailable : ¬Written calculus (proved (assertion diagonalInput diagonalInput)) :=
  fun h => no_proof (record h)

theorem cannotDeny {p : Unary} {s : Sign} (g : Says signs answers p s) :
    ¬Written calculus (proved (assertion s (no (text p)))) := by
  intro h
  have k := correct h (add (fun _ => tip) s) (fun _ => noneAt)
  exact k rfl ((input p s (fun _ => tip) (fun _ => noneAt)).mpr g)

theorem no_denial :
    ¬Written calculus (proved (assertion diagonalInput (no diagonalInput))) :=
  cannotDeny gap

end Raw

end ReasonProblem.Diagrams.Reflection
