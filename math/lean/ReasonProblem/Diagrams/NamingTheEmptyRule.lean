import ReasonProblem.Diagrams.WhenPowerFits

/-! Removing the empty pattern can depend on the naming convention. We prove an
exact criterion and give two complete decoders with different results. Removing
all rules containing a fixed address fails for both. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

namespace Power

variable {read : Sign → Rule}

theorem emptyOrYes (r : Rule) : r.Same Rule.never ∨ AtLeastOne r := by
  obtain ⟨b,s⟩ := r
  cases b with
  | true => exact .inr ⟨s,fresh s⟩
  | false =>
    cases s with
    | tip => exact .inl (Rule.self _)
    | fork => exact .inr ⟨_,.here _ _⟩

theorem positive (r : Rule) : AtLeastOne r ↔ ¬r.Same Rule.never :=
  ⟨fun ⟨x,k⟩ g => Rule.absent _ ((g x).mp k),fun h => (emptyOrYes r).resolve_left h⟩

def EmptyCodes (read : Sign → Rule) (s : Sign) :=
  ∀ u, Listed s u ↔ (read u).Same Rule.never

theorem fromFinite {s : Sign} (h : Complete read) (k : EmptyCodes read s) :
    Presents read ⟨true,s⟩ AtLeastOne := by
  intro r
  refine ⟨fun m => ?_,?_⟩
  · obtain ⟨u,e⟩ := h r
    exact ⟨u,fun v => (positive _).mp m (e.link ((k u).mp v)),e⟩
  rintro ⟨u,e,f⟩
  exact (positive _).mpr fun g => e ((k u).mpr (f.flip.link g))

def empties (read : Sign → Rule) := selected (fun u => (read u).compareAll Rule.never)

theorem filter (read : Sign → Rule) (s u : Sign) :
    Listed (empties read s) u ↔ Listed s u ∧ (read u).Same Rule.never :=
  selectedIff (fun v => (read v).compareAll Rule.never) _ _

theorem emptyCriterion (h : Complete read) :
    (∃ m, Presents read m AtLeastOne) ↔ ∃ s, EmptyCodes read s := by
  refine ⟨?_,fun ⟨s,k⟩ => ⟨_,fromFinite h k⟩⟩
  rintro ⟨⟨b,s⟩,g⟩
  cases b with
  | false =>
    let x := support read s
    have k : AtLeastOne (Rule.just x) := ⟨x,Rule.only.mpr rfl⟩
    exact (fresh x (inside g _ k x (.here _ _))).elim
  | true =>
    refine ⟨empties read s,fun u => (filter read s u).trans ⟨And.right,fun k => ⟨?_,k⟩⟩⟩
    cases contains s u with
    | isTrue d => exact d
    | isFalse d => exact ((positive _).mp ((g _).mpr ⟨u,d,Rule.self _⟩) k).elim

end Power

end Patterns

end ReasonProblem.Diagrams.Reflection
