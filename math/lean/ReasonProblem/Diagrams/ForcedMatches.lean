import ReasonProblem.Diagrams.MiddleQuestions

/-! The same subject must report a tie for each reflected pair. A single lawful
system separates every mismatch, which proves the converse for ties forced by
the laws. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Axis

open Line CollectionRatioSyntax Formation
variable {s : Sign} (F : Axis s)

theorem symmetricPair (p : Path) : Space.Same s (bracket (F.firstAt p) (F.secondAt p)) F.fixed :=
  .chain (.swap (F.innerForm _) (F.innerForm _)) (Path.reflected F.formA F.formV (.right p))

theorem byBalance {x y z : Sign} {r : Row} (l : Lawful s r) (h : Ask s z x y)
    (e : Space.Same s (bracket x y) z) : answers r z x y .tie :=
  moveAnswer l e h.2.1 h.2.2.1
    (l.tie (h.transfer e.rev (.self h.2.1) (.self h.2.2.1)))

theorem forced (p : Path) {r : Row} (l : Lawful s r) :
    answers r F.fixed (F.firstAt p) (F.secondAt p) .tie :=
  byBalance l (F.permitted p p) (F.symmetricPair p)

theorem pairSum (p : Path) :
    atSign F.positions (F.firstAt p) +ᵣ atSign F.positions (F.secondAt p) ≃ᵣ
      atSign F.positions F.fixed +ᵣ atSign F.positions F.fixed :=
  let g := invariant F.positions (F.symmetricPair p)
  (doubled _ _).flip.link (g.add g)

theorem orderedSecond (p q : Path) :
    Ordered (atSign F.positions (F.secondAt p)) (atSign F.positions (F.secondAt q))
      (compare p q) := by
  unfold secondAt inner
  rw [location,location]
  exact pathOrder F.oriented (.right p) (.right q)

theorem distinguishes (p q : Path) :
    answers F.replies F.fixed (F.firstAt p) (F.secondAt q) (compare p q) := by
  have g := F.orderedSecond p q
  cases e : compare p q with
  | left =>
    rw [e] at g
    have h := displays (F.pairSum p) (F.afterFixed p) (F.afterFixed q) g
    exact (Line.strict _).mpr ⟨F.permitted p q,h⟩
  | right =>
    rw [e] at g
    have h := displays (F.pairSum p) (F.afterFixed p) (F.afterFixed q) g
    exact (Line.strict _).mpr ⟨(F.permitted p q).reverse,h⟩
  | tie =>
    cases equalPaths p q e
    exact F.forced p F.consistent.1

theorem forcedExactly (p q : Path) :
    (∀ r, Lawful s r → answers r F.fixed (F.firstAt p) (F.secondAt q) .tie) ↔ p = q :=
  ⟨fun k => equalPaths _ _ (singleAnswer (F.distinguishes p q) (k _ F.consistent.1)),
    fun e _ l => e ▸ F.forced p l⟩

theorem sameMiddle (p q : Path) :
    Space.Same s (bracket (F.firstAt p) (F.secondAt q)) F.fixed ↔ p = q :=
  ⟨fun h => (F.forcedExactly p q).mp (fun _ l => byBalance l (F.permitted p q) h),
    fun e => e ▸ F.symmetricPair p⟩

end Axis

end Interval

end ReasonProblem.Diagrams.Reflection
