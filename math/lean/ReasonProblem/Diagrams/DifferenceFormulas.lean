import ReasonProblem.Diagrams.AnonymousIndividuals

/-! Arbitrary quantifiers, connectives, equality and the Observer as sole
parameter do not break the symmetry of two individuals. A membership atom here
can only stand for the constant false proposition, so it gives no extra
relation. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Observer
open FiniteProof SetLanguage

open Space Coding

variable {D V : Type}

def noneAt (_ _ : D) := False

theorem invariant (f : D → D) (twice : ∀ x, f (f x) = x)
    (p : Formula V) (ρ σ : V → D) (e : ∀ i, σ i = f (ρ i)) :
    Holds Eq noneAt p ρ ↔ Holds Eq noneAt p σ := by
  have more {W : Type} {u v : W → D} (g : ∀ i, v i = f (u i)) {a b : D} (t : b = f a) :
      ∀ i, place v b i = f (place u a i) := by
    rintro (_|i)
    · exact t
    exact g i
  induction p with
  | equal i j =>
    change ρ i = ρ j ↔ σ i = σ j
    rw [e,e]
    exact ⟨congrArg f,fun h => (twice _).symm.trans ((congrArg f h).trans (twice _))⟩
  | member | bot => exact Iff.rfl
  | and _ _ l r => exact and_congr (l _ _ e) (r _ _ e)
  | or _ _ l r => exact or_congr (l _ _ e) (r _ _ e)
  | imp _ _ l r => exact imp_congr (l _ _ e) (r _ _ e)
  | all _ ih =>
    exact ⟨fun k x => (ih _ _ (more e (twice x).symm)).mp (k _),
      fun k x => (ih _ _ (more e (a := x) rfl)).mpr (k _)⟩
  | ex _ ih =>
    exact ⟨fun ⟨x,t⟩ => ⟨_,(ih _ _ (more e (a := x) rfl)).mp t⟩,
      fun ⟨x,t⟩ => ⟨_,(ih _ _ (more e (twice x).symm)).mpr t⟩⟩

variable {s : Sign} {i j : Label s}

theorem twice (h : i.val ≠ j.val) (x : Stage s) :
    exchange i j (exchange i j x) = x := by
  rcases unaffected i j x with rfl|rfl|t
  · exact (congrArg (exchange i j) (swaps i j)).trans (swapsBack h)
  · exact (congrArg (exchange i j) (swapsBack h)).trans (swaps i j)
  exact (congrArg (exchange i j) t).trans t

def fromDifference (p : Formula (Triple Empty)) (x y : Stage s) :=
  Holds Eq noneAt p (put3 Empty.elim y x (observer s))

theorem fromDifferenceInvariant (h : i.val ≠ j.val) (p : Formula (Triple Empty)) (x y : Stage s) :
    fromDifference p (exchange i j x) (exchange i j y) ↔ fromDifference p x y := by
  symm
  apply invariant _ (twice h) p
  rintro (_|_|_|u)
  · exact rfl
  · exact rfl
  · exact rfl
  exact u.elim

theorem differentIsNotMembership (h : i.val ≠ j.val) (p : Formula (Triple Empty))
    (free : NoShortLoop (fromDifference (s := s) p)) :
    ¬Ext (fromDifference (s := s) p) :=
  cannotTell h (fromDifferenceInvariant h p) free

end Observer

end ReasonProblem.Diagrams.Reflection
