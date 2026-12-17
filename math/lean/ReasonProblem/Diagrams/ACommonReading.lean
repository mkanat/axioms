import ReasonProblem.Diagrams.RelativeSoundness

/-! Use the same signs, equivalence and membership for all sentences. The
relative truth of a formula agrees with the covered availability of a deduction
at some finite state. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion
open Sign Check Coding
open FiniteProof hiding no

open Approximation Space

namespace Task

variable (T : Task)

def model : Henkin.Candidate where
  D := Sign
  eq i j := T.Accept (.equal i j)
  mem i j := T.Accept (.member i j)

theorem equality : Deduction.Equality T.model := by
  constructor
  · exact fun _ => (Accept.starts T).pass .same
  · exact fun g => Accept.pass g (.symm .given)
  · exact fun h k => (Accept.pair h k).pass (.trans (.left .given) (.right .given))
  intro a b e c
  exact ⟨⟨fun h => (Accept.pair e h).pass (.changeLeft (.left .given) (.right .given)),
            fun h => (Accept.pair e h).pass (.changeLeft (.symm (.left .given)) (.right .given))⟩,
          ⟨fun h => (Accept.pair e h).pass (.changeRight (.left .given) (.right .given)),
            fun h => (Accept.pair e h).pass (.changeRight (.symm (.left .given)) (.right .given))⟩⟩

variable {T} {V : Type}

theorem reading (g : T.Ready) (p : Formula V) (f : V → Sign) :
    T.Accept (rename p f) ↔ Truth T.result T.model p f := by
  induction p with
  | equal | member => exact Cover.repeated.symm
  | bot => exact Accept.bottom g
  | and _ _ l r => exact Accept.conj.trans (and_congr (l f) (r f))
  | or _ _ l r => exact Accept.alternatives.trans (coverCongr (or_congr (l f) (r f)))
  | imp _ _ l r => exact Accept.implies.trans (imp_congr (l f) (r f))
  | all p k =>
    apply (Accept.every g).trans
    apply forall_congr'
    intro i
    rw [show plug (rename p (liftVar f)) i = rename p (place f i) from expand p f i]
    exact k _
  | ex p k =>
    apply (Accept.witness g).trans
    apply coverCongr
    apply exists_congr
    intro i
    rw [show plug (rename p (liftVar f)) i = rename p (place f i) from expand p f i]
    exact k _

theorem satisfies (h : T.Ready) (q : Statement) (a : T.premises q) :
    Reads T.result T.model q :=
  (reading h q Empty.elim).mp (Accept.includes h a)

theorem returns (h : T.Ready) : Reads T.result T.model T.target ↔ T.result :=
  ⟨fun k => Accept.fails h ((reading h T.target Empty.elim).mpr k),
    (stable _ _ _ _).result⟩

end Task

end SetProof.Completion

end ReasonProblem.Diagrams.Reflection
