import ReasonProblem.Interpreter.Certificates
import ReasonProblem.Rules.Least

/-! Resolve competing answers by taking the first successful candidate.
There is no requirement that some candidate succeed. -/
namespace ReasonProblem.Simulate.Certificate
open Current Arithmetic Quantity CollectionOrderSyntax Script Instructions Selection BinaryRule
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def Single (d : Certificate) :=
  ∀ x y z, d.Reports x y → d.Reports x z → y = z

def earliestOnly (d : Certificate) : Certificate :=
  ⟨fun x k => if d.sees x k then zero else d.tryAt x k,
    conditional d.scan (value Test zero) d.program⟩

variable {d : Certificate} {x y z : Count}

theorem first_success : d.earliestOnly.Reports x y ↔
    ∃ k, d.tryAt x k = next y ∧ ∀ i, i <ₙ k → d.accepts x i ≠ true := by
  constructor
  · rintro ⟨k,h⟩
    change (if d.sees x k then zero else d.tryAt x k) = next y at h
    split at h
    · exact (no_zero _ h.symm).elim
    rename_i g
    exact ⟨k,h,fun i l e => g ((some_iff _ _).mpr ⟨i,l,e⟩)⟩
  rintro ⟨k,h,g⟩
  have e : d.sees x k ≠ true := fun u =>
    let ⟨i,l,w⟩ := (some_iff k (d.accepts x)).mp u
    g i l w
  exact ⟨k,(ite_eq_right (t := zero) (e := d.tryAt x k) e).trans h⟩

theorem unique_first (d : Certificate) : d.earliestOnly.Single := by
  intro x y z a b
  obtain ⟨i,r,h⟩ := first_success.mp a
  obtain ⟨j,t,g⟩ := first_success.mp b
  have e := ((split_order j i).resolve_left fun l => h j l (d.gets t).1).same
    ((split_order i j).resolve_left fun l => g i l (d.gets r).1)
  cases e
  exact cancel (r.symm.trans t)

theorem subset (a : d.earliestOnly.Reports x y) : d.Reports x y :=
  let ⟨k,h,_⟩ := first_success.mp a
  ⟨k,h⟩

theorem domain (a : d.Reports x y) : ∃ z, d.earliestOnly.Reports x z := by
  obtain ⟨k,r⟩ := a
  let i := earliest (d.accepts x) k
  have f := first_ok (d.accepts x) k
  have h : d.accepts x i = true := (f.2 k (d.gets r).1).2 (le_self k)
  exact ⟨_,first_success.mpr ⟨i,d.retrieves h,fun j l g => l.not_le (f.2 j g).1⟩⟩

theorem same_when (h : ∀ u v, d.Reports x u → d.Reports x v → u = v) :
    d.earliestOnly.Reports x y ↔ d.Reports x y := by
  refine ⟨subset,fun g => ?_⟩
  obtain ⟨z,b⟩ := domain g
  exact h _ _ (subset b) g ▸ b

end ReasonProblem.Simulate.Certificate
