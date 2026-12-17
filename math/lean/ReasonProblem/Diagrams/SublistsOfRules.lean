import ReasonProblem.Diagrams.MenusOfTests

/-! Construct a finite list of all sublists of a writing, allowing repetitions.
For every rule of either default the restriction to the original list appears
in this new list, up to agreement of all replies. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

namespace Power

def prefixEach (x : Sign) : Sign → Sign
  | tip => tip
  | fork a t => fork (fork x a) (prefixEach x t)

def allParts : Sign → Sign
  | tip => fork tip tip
  | fork x s => join (allParts s) (prefixEach x (allParts s))

variable {x y s t : Sign}

theorem inPrefix : Listed (prefixEach x s) t ↔ ∃ u, Listed s u ∧ t = fork x u := by
  induction s with
  | tip => exact ⟨fun k => (initially _ k).elim,fun ⟨_,k,_⟩ => (initially _ k).elim⟩
  | fork a s _ k =>
    apply listed.trans
    constructor
    · rintro (e|h)
      · exact ⟨a,.here _ _,e⟩
      obtain ⟨u,g,d⟩ := k.mp h
      exact ⟨u,.more _ g,d⟩
    rintro ⟨u,g,d⟩
    rcases listed.mp g with rfl|v
    · exact .inl d
    exact .inr (k.mpr ⟨u,v,d⟩)

theorem partOf (h : Listed (allParts s) t) : Covered t s := by
  induction s generalizing t with
  | tip =>
    have e : t = tip := alone.mp h
    cases e
    exact fun _ => id
  | fork a s _ k =>
    rcases joined.mp h with m|m
    · exact fun x p => .more _ (k m _ p)
    obtain ⟨u,g,rfl⟩ := inPrefix.mp m
    exact coverage.mpr ⟨.here _ _,fun _ p => .more _ (k g _ p)⟩

def selected {f : Sign → Prop} (dec : ∀ x, Decidable (f x)) : Sign → Sign
  | tip => tip
  | fork a s =>
    match dec a with
    | .isTrue _ => fork a (selected dec s)
    | .isFalse _ => selected dec s

theorem sublist {f : Sign → Prop} (dec : ∀ x, Decidable (f x)) (s : Sign) :
    Listed (allParts s) (selected dec s) := by
  induction s with
  | tip => exact .here _ _
  | fork a s _ k =>
    rw [selected]
    cases dec a with
    | isTrue => exact joined.mpr (.inr (inPrefix.mpr ⟨_,k,rfl⟩))
    | isFalse => exact joined.mpr (.inl k)

theorem selectedIff {f : Sign → Prop} (dec : ∀ x, Decidable (f x)) (s x : Sign) :
    Listed (selected dec s) x ↔ Listed s x ∧ f x := by
  induction s with
  | tip => exact ⟨fun h => (initially _ h).elim,And.left⟩
  | fork a s _ k =>
    rw [selected]
    cases dec a with
    | isTrue d =>
      apply listed.trans
      constructor
      · rintro (rfl|g)
        · exact ⟨.here _ _,d⟩
        exact ⟨.more _ (k.mp g).1,(k.mp g).2⟩
      rintro ⟨h,u⟩
      exact (listed.mp h).imp_right (fun e => k.mpr ⟨e,u⟩)
    | isFalse d =>
      apply k.trans
      refine ⟨fun m => ⟨.more _ m.1,m.2⟩,fun h => ⟨?_,h.2⟩⟩
      exact (listed.mp h.1).resolve_left fun e => d (e ▸ h.2)
def restrictTo (r : Rule) := selected r.reply

theorem restrictPart (r : Rule) (s : Sign) : Listed (allParts s) (restrictTo r s) :=
  sublist r.reply s

theorem restrictAt (r : Rule) (s x : Sign) :
    Listed (restrictTo r s) x ↔ Listed s x ∧ r.Yes x := selectedIff r.reply _ _

end Power

end Patterns

end ReasonProblem.Diagrams.Reflection
