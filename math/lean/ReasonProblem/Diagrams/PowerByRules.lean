import ReasonProblem.Diagrams.SublistsOfRules

/-! A rule marks names for members of a family. A member needs at least one
marked name and may have many. A finite list of names suffices for every subset
of a finite rule. The rule that always says yes suffices for all rules at once.
-/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

namespace Power

def Sub (r t : Rule) := ∀ x, r.Yes x → t.Yes x
def subsets (t : Rule) : Family := fun r => Sub r t

def Presents (read : Sign → Rule) (m : Rule) (F : Family) :=
  ∀ r, F r ↔ ∃ u, m.Yes u ∧ r.Same (read u)

def Complete (read : Sign → Rule) := ∀ r : Rule, ∃ u, r.Same (read u)

theorem texts : Complete Rule.fromText :=
  fun r => ⟨r.text,by rw [Rule.retrieve]; exact r.self⟩

def parts (s : Sign) : Rule := ⟨false,prefixEach (fork tip tip) (allParts s)⟩

theorem finite (s : Sign) :
    Presents Rule.fromText (parts s) (subsets ⟨false,s⟩) := by
  intro r
  constructor
  · intro k
    refine ⟨fork (fork tip tip) (restrictTo r s),
      inPrefix.mpr ⟨_,restrictPart r s,rfl⟩,fun x => ?_⟩
    exact ⟨fun h => (restrictAt _ _ _).mpr ⟨k x h,h⟩,fun h => ((restrictAt _ _ _).mp h).2⟩
  rintro ⟨u,h,g⟩
  obtain ⟨v,m,rfl⟩ := inPrefix.mp h
  exact fun x k => partOf m _ ((g x).mp k)

theorem all {read : Sign → Rule} (h : Complete read) {r : Rule} (k : r.Same Rule.always) :
    Presents read Rule.always (subsets r) := by
  intro t
  constructor
  · intro _
    obtain ⟨u,e⟩ := h t
    exact ⟨u,Rule.present _,e⟩
  exact fun _ x _ => (k x).mpr (Rule.present _)

def support (read : Sign → Rule) : Sign → Sign
  | tip => tip
  | fork u t => join (read u).changes (support read t)

theorem bounded (read : Sign → Rule) {u t : Sign} (h : Listed t u) :
    Covered (read u).changes (support read t) := by
  induction h with
  | here => exact fun _ k => joined.mpr (.inl k)
  | more _ _ g => exact fun _ k => joined.mpr (.inr (g _ k))

def Limited (F : Family) (s : Sign) := ∀ r, F r → Covered r.changes s

theorem inside {read : Sign → Rule} {F : Family} {s : Sign}
    (k : Presents read ⟨false,s⟩ F) : Limited F (support read s) := by
  intro r t
  obtain ⟨u,h,g⟩ := (k r).mp t
  exact fun _ w => bounded read h _ (Rule.changeList g _ w)

theorem outsideSupport {read : Sign → Rule} {F : Family} {s : Sign}
    (h : Complete read) (k : Presents read ⟨true,s⟩ F) :
    Limited (fun r => ¬F r) (support read s) := by
  intro r t
  obtain ⟨u,g⟩ := h r
  cases contains s u with
  | isTrue l => exact fun _ w => bounded read l _ (Rule.changeList g _ w)
  | isFalse l => exact (t ((k r).mpr ⟨u,l,g⟩)).elim

end Power

end Patterns

end ReasonProblem.Diagrams.Reflection
