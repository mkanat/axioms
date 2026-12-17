import ReasonProblem.Diagrams.WritingPaths

/-! Read a writing down its right branch as a finite list. Membership can be
decided using just the comparison of two finite words. A writing never occurs
among its own entries. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Patterns
open Sign Space Reflection.Interval

variable {x y z u v : Sign}

theorem listed : Listed (fork y u) x ↔ x = y ∨ Listed u x := by
  constructor
  · intro h
    cases h with
    | here => exact .inl rfl
    | more _ k => exact .inr k
  rintro (rfl|k)
  · exact .here _ _
  exact .more _ k

theorem alone : Listed (fork y tip) x ↔ x = y :=
  ⟨fun h => (listed.mp h).resolve_right (initially _),fun h => listed.mpr (.inl h)⟩

def contains (u x : Sign) : Decidable (Listed u x) :=
  match u with
  | tip => .isFalse (initially x)
  | fork y w =>
    match isEqual x y with
    | .isTrue h => .isTrue (listed.mpr (.inl h))
    | .isFalse h =>
      match contains w x with
      | .isTrue g => .isTrue (.more _ g)
      | .isFalse g => .isFalse (fun k => g ((listed.mp k).resolve_left h))

def join : Sign → Sign → Sign
  | tip, v => v
  | fork y w, v => fork y (join w v)

theorem joined : Listed (join u v) x ↔ Listed u x ∨ Listed v x := by
  induction u with
  | tip => exact ⟨.inr,fun h => h.resolve_left (initially _)⟩
  | fork y w _ k =>
    apply listed.trans
    exact (or_congr Iff.rfl k).trans
      (or_assoc.symm.trans (or_congr listed.symm Iff.rfl))

theorem outside (u v : Sign) :
    ¬Listed u (join u v) ∧ ¬Listed v (join u v) :=
  ⟨fun h => fresh _ (joined.mpr (.inl h)),fun h => fresh _ (joined.mpr (.inr h))⟩

def Covered (u v : Sign) := ∀ x, Listed u x → Listed v x

theorem coverage : Covered (fork x u) v ↔ Listed v x ∧ Covered u v :=
  ⟨fun h => ⟨h _ (.here _ _),fun _ k => h _ (.more _ k)⟩,by
    rintro ⟨m,h⟩ y g
    exact (listed.mp g).elim (fun k => k.symm ▸ m) (h _)⟩

def check (u v : Sign) : Decidable (Covered u v) :=
  match u with
  | tip => .isTrue fun _ k => (initially _ k).elim
  | fork x w =>
    match contains v x with
    | .isFalse g => .isFalse fun h => g (coverage.mp h).1
    | .isTrue g =>
      match check w v with
      | .isFalse k => .isFalse fun h => k (coverage.mp h).2
      | .isTrue k => .isTrue (coverage.mpr ⟨g,k⟩)

end Patterns

end ReasonProblem.Diagrams.Reflection
