import ReasonProblem.Diagrams.TwoInputsAndEquality

/-! For a formula p and parameters z and a, take the elements of a equal to z
or satisfying p. A single instance of Separation with z free, subsequently
bound, supplies both subsets. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

variable {V W : Type} {h p : Formula V} {u a z x : V}

def side (p : Formula V) (u a z : V) :=
  Formula.all (equiv (.member none (some u))
    (.and (.member none (some a)) (.or (.equal none (some z)) (older p))))

def cut (p : Formula V) (a z : V) := Formula.ex (side (older p) none (some a) (some z))
def over (p : Formula V) (z : V) := Formula.all (cut (older p) none (some z))
def demand (p : Formula V) := Formula.all (over (older p) none)

def condition (p : Formula V) :=
  Formula.or (.equal none (some none)) (older (older p))

theorem under (p : Formula V) (x : W) (f : V → W) :
    rename (older p) (place f x) = rename p f :=
  sequential p _ _ _ (fun _ => rfl)

theorem oneScheme (p : Formula V) : demand p = .all (SetLanguage.separation (condition p)) := by
  have e : atOne (condition p) (none : Option (Option (Option (Option V))))
      (fun i => some (some (some i))) =
      .or (.equal none (some (some (some none)))) (older (older (older (older p)))) := by
    unfold condition atOne
    rw [rename,under]
    unfold older
    rw [sequential p some _ (fun i => some (some (some (some i)))) (fun _ => rfl)]
    rw [sequential (rename (rename p some) some) some some _ (fun _ => rfl)]
    rw [sequential (rename p some) some _ _ (fun _ => rfl)]
    rw [sequential p some _ _ (fun _ => rfl)]
    rfl
  unfold SetLanguage.separation
  rw [e]
  rfl

theorem instanceAt (p : Formula V) : Closure (@Sep) (demand p) := by
  rw [oneScheme]
  exact .bind (.start ⟨_,rfl⟩)

theorem sideRename (p : Formula V) (u a z : V) (f : V → W) :
    rename (side p u a z) f = side (rename p f) (f u) (f a) (f z) := by
  change Formula.all (equiv (.member none (some (f u)))
    (.and (.member none (some (f a))) (.or (.equal none (some (f z)))
      (rename (older p) (liftVar f))))) = _
  rw [olderRename]
  rfl

theorem cutRename (p : Formula V) (a z : V) (f : V → W) :
    rename (cut p a z) f = cut (rename p f) (f a) (f z) := by
  unfold cut
  rw [rename,sideRename,olderRename]
  rfl

theorem overRename (p : Formula V) (z : V) (f : V → W) :
    rename (over p z) f = over (rename p f) (f z) := by
  unfold over
  rw [rename,cutRename,olderRename]
  rfl

theorem demandRename (p : Formula V) (f : V → W) :
    rename (demand p) f = demand (rename p f) := by
  unfold demand
  rw [rename,overRename,olderRename]
  rfl

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
