import ReasonProblem.Diagrams.ADeadlineForEachQuestion

/-! A finite selection of the numeral labels records exactly the yes
positions in a prescribed initial part. Its existence follows by adjoining
at most one index per step. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

namespace Calculated
open Quantity CollectionOrderSyntax

open Selection

def Follows (r : Row) (n k : Count) :=
  ∀ i, i <ₙ n → Signals (r (writing i)) (member i k)

variable {r : Row} {n m k : Count}

theorem Follows.earlier (h : Follows r n k) (e : m ≤ₙ n) : Follows r m k :=
  fun i g => h i (g.then_le e)

theorem finite (g : Splits r) : ∀ n, ∃ k, Follows r n k := by
  apply Attach.every
  · exact ⟨zero,fun i u => (not_lt_zero i u).elim⟩
  rintro n ⟨k,t⟩
  rcases g (writing n) with v|v
  · refine ⟨insert n k,fun i e => ?_⟩
    apply (inserted n k i).trans
    rcases (lt_next.mp e).cases with rfl|p
    · exact ⟨fun _ => v,fun _ => .inl rfl⟩
    have d : i ≠ n := fun a => no_loop i (a.symm ▸ p)
    exact ⟨fun x => (t i p).mp (x.resolve_left d),fun x => .inr ((t i p).mpr x)⟩
  refine ⟨restrict k (fun i => less i n),fun i e => ?_⟩
  apply (restricted k _ i).trans
  rcases (lt_next.mp e).cases with rfl|p
  · exact ⟨fun a => (no_loop _ ((less_iff _ _).mp a.2)).elim,fun a => (v a).elim⟩
  exact ⟨fun a => (t i p).mp a.1,fun a => ⟨(t i p).mpr a,(less_iff _ _).mpr p⟩⟩

end Calculated

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
