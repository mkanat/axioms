import ReasonProblem.Diagrams.TestingTheClosedCondition

/-! Try every writing in a supplied finite file. The
candidate target is fixed, and each candidate proof must pass the
existing reader. Enlarging a file preserves every positive result. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Completion.Revision
open Sign Check Coding Space Approximation
open Henkin (Block)
open FiniteProof hiding no

def hit (q : Sign) : Sign → Bool
  | tip => false
  | fork w t => check classical q w || hit q t

theorem hitExactly (q b : Sign) : hit q b = true ↔
    ∃ w, Listed b w ∧ check classical q w = true := by
  induction b with
  | tip =>
    refine ⟨fun e => (Bool.false_ne_true e).elim,?_⟩
    rintro ⟨w,t,_⟩
    exact (initially w t).elim
  | fork i s _ ih =>
    rw [hit]
    apply (Quantity.one_iff _ _).trans
    constructor
    · rintro (h|h)
      · exact ⟨_,.here _ _,h⟩
      obtain ⟨w,t,k⟩ := ih.mp h
      exact ⟨w,.more _ t,k⟩
    rintro ⟨w,t,k⟩
    rcases Patterns.listed.mp t with rfl|g
    · exact .inl k
    exact .inr (ih.mpr ⟨w,g,k⟩)

def Found (p : Statement) := hit (closed p)

variable {p : Statement} {b d : Sign}

theorem found : Found p b = true ↔
    ∃ w, Listed b w ∧ check classical (closed p) w = true := hitExactly _ _

theorem foundProof (h : Found p b = true) : Confirms p :=
  let ⟨w,_,e⟩ := found.mp h
  ⟨w,e⟩

def Grows (b d : Sign) := ∀ i, Listed b i → Listed d i

theorem Grows.refl (b : Sign) : Grows b b := fun _ => id
theorem Grows.trans {s : Sign} (u : Grows b d) (v : Grows d s) : Grows b s :=
  fun i g => v i (u i g)

theorem Grows.keeps (g : Grows b d) (t : Found p b = true) : Found p d = true :=
  let ⟨w,m,k⟩ := found.mp t
  found.mpr ⟨w,g w m,k⟩

theorem Grows.both (b d : Sign) : Grows b (Patterns.join b d) ∧ Grows d (Patterns.join b d) :=
  ⟨fun _ h => Patterns.joined.mpr (.inl h),fun _ h => Patterns.joined.mpr (.inr h)⟩

theorem absent (k : ¬Confirms p) (b : Sign) : Found p b = false := by
  cases h : Found p b
  · rfl
  exact (k (foundProof h)).elim

end SetProof.Completion.Revision

end ReasonProblem.Diagrams.Reflection
