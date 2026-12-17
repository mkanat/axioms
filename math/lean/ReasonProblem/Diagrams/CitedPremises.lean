import ReasonProblem.Diagrams.ThreeCitations

/-! Recover the actual citations in the submitted writing. Even with unlimited
scheme instances available, one of the three premises has to occur in that
finite writing. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Check
open Sign Henkin

open FiniteProof
variable {p : Statement} {i w : Sign} {r : Source} {F : Statement → Prop}

def cites (r : Source) : Sign → Statement → Prop
  | tip,_ => False
  | fork tip i,p => r i = some p
  | fork (fork x y) b,p => cites r (fork x y) p ∨ cites r b p

theorem allowed (a : Supplies r F) (i : Sign) (g : cites r i p) : F p := by
  induction i with
  | tip => exact False.elim g
  | fork x y l m =>
    cases x with
    | tip => exact (a _).mp ⟨y,g⟩
    | fork => exact Or.elim g l m

theorem enlarge {G : Statement → Prop} (f : ∀ {p}, F p → G p) (l : Part F p) : Part G p := by
  induction l with
  | one h => exact .one (f h)
  | together _ _ a b => exact .together a b

theorem sourceList (k : premises r i = some p) : Part (cites r i) p := by
  induction i generalizing p with
  | tip => exact (noValue k).elim
  | fork a b l m =>
    cases a with
    | tip => exact .one k
    | fork x y =>
      obtain ⟨p,q,e,f,rfl⟩ := bothRead
        (show two Formula.and (premises r (fork x y)) (premises r b) = some _ from k)
      exact .together (enlarge (fun h => Or.inl h) (l e)) (enlarge (fun h => Or.inr h) (m f))

def listed (r : Source) : Sign → Statement → Prop
  | tip,_ => False
  | fork a _,q => cites r a q

theorem actual (k : check r (closed p) w = true) : proofFrom (listed r w) p := by
  rw [reads] at k
  cases w with
  | tip => exact (Bool.false_ne_true k).elim
  | fork i t =>
    rw [acceptsFrom] at k
    cases e : premises r i with
    | none =>
      rw [e] at k
      exact (Bool.false_ne_true k).elim
    | some h =>
      rw [e] at k
      exact ⟨h,sourceList e,(exactCheck .nil _ _).mp ⟨t,k⟩⟩

theorem hasCitation (k : check classical (closed firstTwo) w = true) :
    grows (listed classical w) := by
  apply oneOfThree _ (actual k)
  cases w with
  | tip => exact fun a => False.elim a
  | fork i _ => exact fun a => allowed allClassical i a

theorem limited (h : Supplies r F) (a : ∀ {q}, F q → assumptions q)
    (z : F SetLanguage.emptySet) (e : F SetLanguage.extensionality) :
    (∃ w, check r (closed firstTwo) w = true) ↔ grows F :=
  (verifies h firstTwo).trans (exactlyThree a z e)

end SetProof.Check

end ReasonProblem.Diagrams.Reflection
