import ReasonProblem.Proofs.Initial

/-! Scope-sensitive initial lines, inference and global soundness. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

open Derivation ClassicalProof
namespace Sound
variable {n x y z : Count}

theorem induction (h : F (next n) x) :
    P n (give (both (replace x start) (all (give x (following x)))) (all x)) := by
  apply post
  rintro V v rfl
  obtain ⟨_,p,rfl⟩ := formulaAt v.more h
  rw [show start = term v .base from rfl,instanceAt,inductionAt]
  exact initial v (.induction p)

theorem passing (h : F (next n) x) (k : F n y) :
    P n (give (all (give (weaken y) x)) (give y (all x))) ∧
    P n (give (all (give x (weaken y))) (give (witness x) y)) := by
  refine ⟨post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨_,p,rfl⟩ := formulaAt v.more h
    obtain ⟨_,q,rfl⟩ := formulaAt v k
    rw [weakened]
  · exact initial v (.distributeAll (a := q) (p := p))
  exact initial v (.discharge (b := q) (p := p))

theorem atValue (h : F (next n) x) (k : E n y) :
    P n (give (all x) (replace x y)) ∧ P n (give (replace x y) (witness x)) := by
  refine ⟨post ?_,post ?_⟩
  all_goals
    rintro V v rfl
    obtain ⟨_,p,rfl⟩ := formulaAt v.more h
    obtain ⟨t,rfl⟩ := expressionAt v k
    rw [instanceAt]
  · exact initial v (.universal p t)
  exact initial v (.existential p t)

theorem equality (h : F (next n) x) (k : E n y) (l : E n z) :
    P n (give (equal y z) (give (replace x y) (replace x z))) := by
  apply post
  rintro V v rfl
  obtain ⟨_,p,rfl⟩ := formulaAt v.more h
  obtain ⟨u,rfl⟩ := expressionAt v k
  obtain ⟨w,rfl⟩ := expressionAt v l
  rw [instanceAt,instanceAt]
  exact initial v (.replace p u w)

set_option maxHeartbeats 1200000 in
theorem quantifiers (r : Typing.Row) : Table.quantifiers.closed r Valid := by
  intro h
  refine ⟨induction (n := r.a) (x := r.b) h,passing (n := r.a) (x := r.b) (y := r.c) h,?_⟩
  intro k
  obtain ⟨u,v⟩ := atValue (n := r.a) (x := r.b) (y := r.c) h k
  exact ⟨u,v,equality (n := r.a) (x := r.b) (y := r.c) (z := r.d) h k⟩

theorem generalize (h : P (next n) x) : P n (all x) := by
  apply post
  rintro V v rfl
  obtain ⟨_,p,rfl,⟨d⟩⟩ := theoremAt v.more h
  exact ⟨_,.all p,rfl,⟨.close d⟩⟩

theorem application (h : F n x) (k : F n y) (u : P n (give x y)) (v : P n x) : P n y := by
  apply post
  rintro V a rfl
  obtain ⟨_,p,rfl⟩ := formulaAt a h
  obtain ⟨_,q,rfl⟩ := formulaAt a k
  obtain ⟨f⟩ := provenAt a (.give p q) u
  obtain ⟨d⟩ := provenAt a p v
  exact ⟨_,q,rfl,⟨.apply f d⟩⟩

theorem infer (r : Typing.Row) : Table.infer.closed r Valid :=
  ⟨generalize,application⟩

theorem sound (r : Typing.Row) : Table.book.closed r Valid :=
  ⟨terms r,claims r,logic r,arithmetic r,quantifiers r,infer r⟩

theorem accepts {V : Type} (a : Scope V) {s : Kind} (p : Claim Closed V s)
    (h : Table.book.Derived (line .proved a.length (claim a p))) : Nonempty (PA p) :=
  provenAt a p (Table.book.least sound _ h)

end Sound
end ReasonProblem.Numbering
