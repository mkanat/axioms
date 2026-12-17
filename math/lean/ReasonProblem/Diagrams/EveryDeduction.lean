import ReasonProblem.Diagrams.EqualityCertificates

/-! Every membership deduction has an accepted writing. The general statement
allows arbitrary renaming of the free variables, including two names receiving
the same slot. Completeness here concerns the rules of deduction. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open Coding
variable {V W : Type} {p h : Formula V} {a : V → Sign} {f : V → W} {s : Block W}

theorem pushed (e : ∀ i, notationAt s (f i) = a i) :
    ∀ i, notationAt (.more s) (liftVar f i) = Ink.push a i := by
  rintro (_|i)
  · rfl
  exact congrArg Ink.more (e i)

theorem renamedProof (d : Deduction h p) (e : ∀ i, notationAt s (f i) = a i) :
    Checked s (rename h f) (rename p f) (write d a) := by
  induction d generalizing W with
  | given => exact given _ _
  | pass _ _ l r => rw [write,← letterCode _ s f a e]; exact pass (l e) (r e)
  | absurd _ k => exact absurd _ (k e)
  | both _ _ l r => exact both (l e) (r e)
  | left _ k => rw [write,← letterCode _ s f a e]; exact left (k e)
  | right _ k => rw [write,← letterCode _ s f a e]; exact right (k e)
  | introL _ k => exact introL _ (k e)
  | introR _ k => exact introR _ (k e)
  | casesOf _ _ _ g l r =>
    rw [write,← letterCode _ s f a e,← letterCode _ s f a e]
    exact casesOf (g e) (l e) (r e)
  | assumeThat _ k => exact assumeThat (k e)
  | applyTo _ _ l r => rw [write,← letterCode _ s f a e]; exact applyTo (l e) (r e)
  | @more _ g q _ k =>
    rw [write]
    unfold older
    rw [sequential g some f (fun i => f (some i)) (fun _ => rfl),
      sequential q some f (fun i => f (some i)) (fun _ => rfl)]
    exact k (fun i => e (some i))
  | general _ k =>
    have l := k (pushed e)
    rw [olderRename] at l
    exact general l
  | @specialize _ _ x _ _ k =>
    rw [write,← letterCode _ (.more s) _ _ (pushed e),← e x,afterSupply]
    exact specialize _ (k e)
  | @exhibit _ _ x _ _ k =>
    have l := k e
    rw [afterSupply] at l
    rw [write,← e x]
    exact exhibit _ l
  | useOne _ _ l r =>
    have g := r (pushed e)
    rw [rename,olderRename,olderRename] at g
    rw [write,← letterCode _ (.more s) _ _ (pushed e)]
    exact useOne (l e) g
  | @same _ _ x =>
    rw [write,← e x]
    exact same _ _ _
  | symm _ k => exact symm (k e)
  | @trans _ _ _ y _ _ _ l r => rw [write,← e y]; exact trans (l e) (r e)
  | @changeLeft _ _ x _ _ _ _ l r => rw [write,← e x]; exact changeLeft (l e) (r e)
  | @changeRight _ _ x _ _ _ _ l r => rw [write,← e x]; exact changeRight (l e) (r e)

theorem written (s : Block V) (d : Deduction h p) :
    Checked s h p (write d (notationAt s)) := by
  have k := renamedProof d (s := s) (f := id) (a := notationAt s) (fun _ => rfl)
  rw [straight h id (fun _ => rfl),straight p id (fun _ => rfl)] at k
  exact k

theorem exactCheck (s : Block V) (h p : Formula V) :
    (∃ w, accepts s h p w = true) ↔ Nonempty (Deduction h p) :=
  ⟨fun ⟨_,k⟩ => let ⟨d,_⟩ := returns k; ⟨d⟩,fun ⟨d⟩ => ⟨_,written s d⟩⟩

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
