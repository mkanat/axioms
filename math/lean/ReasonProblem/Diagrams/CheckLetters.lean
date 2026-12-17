import ReasonProblem.Diagrams.CheckMarks

/-! Every lookup and term substitution rule preserves the intended meaning of
the marks. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Raw
open Sign

theorem signRules : Closed signs readSign verifies := by
  refine ⟨?_,?_,?_,?_,?_,?_⟩
  · intro i
    change lookupN keep i (letter i)
    intro ρ σ h
    change ρ = σ at h
    cases h
    rfl
  · intro i
    change lookupN skip i (letter (after i))
    rintro ρ σ ⟨x,rfl⟩
    rfl
  · intro t
    change lookupN (give t) tip t
    intro ρ σ h
    change σ = add ρ (val ρ t) at h
    cases h
    rfl
  · intro t i
    change lookupN (give t) (after i) (letter i)
    intro ρ σ h
    change σ = add ρ (val ρ t) at h
    cases h
    rfl
  · intro s
    change lookupN (lift s) tip (letter tip)
    rintro ρ σ ⟨a,b,x,rfl,rfl,_⟩
    rfl
  intro s i t u
  change lookupN s i t → maps skip t u → lookupN (lift s) (after i) u
  rintro f g ρ σ ⟨a,b,x,rfl,rfl,h⟩
  exact (f a b h).trans (g (add a x) a ⟨x,rfl⟩)

theorem predicateRules : Closed signs readPredicate verifies := by
  refine ⟨?_,?_,?_,?_,?_,?_⟩
  · intro i
    change lookupP keep i i
    intro δ ε h
    change δ = ε at h
    cases h
    rfl
  · intro i
    change lookupP skip i (after i)
    rintro δ ε ⟨U,rfl⟩
    rfl
  · intro j
    change lookupP (give j) tip j
    intro δ ε h
    change ε = add δ (δ j) at h
    cases h
    rfl
  · intro j i
    change lookupP (give j) (after i) i
    intro δ ε h
    change ε = add δ (δ j) at h
    cases h
    rfl
  · intro s
    change lookupP (lift s) tip tip
    rintro δ ε ⟨a,b,U,rfl,rfl,_⟩
    rfl
  intro s i j
  change lookupP s i j → lookupP (lift s) (after i) (after j)
  rintro f δ ε ⟨a,b,U,rfl,rfl,h⟩
  exact f a b h

theorem termRules : Closed signs writeTerm verifies := by
  refine ⟨?_,?_,?_⟩
  · intro s i t
    exact fun h => h
  · intro s x
    change maps s (quote x) (quote x)
    exact fun _ _ _ => rfl
  intro s a b x y
  change maps s a x → maps s b y → maps s (combine a b) (combine x y)
  exact fun h k ρ σ e => congrArg₂ fork (h ρ σ e) (k ρ σ e)

end Raw

end ReasonProblem.Diagrams.Reflection
