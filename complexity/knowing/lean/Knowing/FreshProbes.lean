import Knowing.TiePrice

/-! # Adjoining distinguished singleton columns while protecting unresolved pairs -/

noncomputable section
namespace Knowing.Unnamed
open Finset
open scoped Classical

open GraphCode.Parity

variable {V I J : Type} [Fintype V] [Fintype I] [Fintype J]

/-- Points in B are retained. Agreement on B forces agreement
on every selected point for any old linear combination. -/
structure Guard (U : V → I → F) (B : Finset V) (s : J → V) : Prop where
  separate : Function.Injective s
  outside : ∀ i, s i ∉ B
  enough : ∀ c, (∀ v ∈ B, predict U c v = 0) → ∀ i, predict U c (s i) = 0

def augmented (U : V → I → F) (s : J → V) (v : V) : I ⊕ J → F :=
  Sum.elim (U v) (fun i => if s i = v then 1 else 0)

variable {U : V → I → F} {B : Finset V} {s : J → V}

omit [Fintype V] in
theorem augmented_sum (U : V → I → F) (s : J → V) (v : V) (c : I ⊕ J → F) :
    predict (augmented U s) c v =
    predict U (c ∘ Sum.inl) v + ∑ i, (if s i = v then c (Sum.inr i) else 0) := by
  simp [predict,augmented,dot,Fintype.sum_sum_type]

omit [Fintype V] in
theorem Guard.restrict (g : Guard U B s) (c : I ⊕ J → F) (x : V → F)
    (old : ∀ v ∈ B, x v = 0) (off : ∀ i, x (s i) = 0)
    (eq : predict (augmented U s) c = x) :
    predict U (c ∘ Sum.inl) = x ∧ ∀ i, c (Sum.inr i) = 0 := by
  have z (v : V) (hv : v ∈ B) : predict U (c ∘ Sum.inl) v = 0 := by
    have sub (i : J) : s i ≠ v := fun h => g.outside i (h.symm ▸ hv)
    simpa [augmented_sum,sub,old v hv] using congrFun eq v
  have zero (i : J) : c (Sum.inr i) = 0 := by
    simpa [augmented_sum,g.enough _ z i,g.separate.eq_iff,off] using congrFun eq (s i)
  refine ⟨?_,zero⟩
  ext v
  simpa [augmented_sum,zero] using congrFun eq v

omit [Fintype V] in
theorem Guard.full (g : Guard U B s) (h : Clean U) (c : I ⊕ J → F)
    (eq : predict (augmented U s) c = 0) : c = 0 := by
  obtain ⟨p,z⟩ := g.restrict c _ (by simp) (by simp) eq
  ext i
  cases i with
  | inl a => exact congrFun (h.full _ p) a
  | inr a => exact z a

omit [Fintype V] in
theorem Guard.apart (g : Guard U B s) (h : Clean U) (e : Pair V)
    (old : Disjoint B e.val) (off : ∀ i, s i ∉ e.val)
    (c : I ⊕ J → F) : predict (augmented U s) c ≠ flip e := by
  intro eq
  apply h.apart (c ∘ Sum.inl) e
  refine (g.restrict c _ ?_ ?_ eq).1
  · exact fun v hv => by simp [flip,Finset.disjoint_left.mp old hv]
  exact fun i => by simp [flip,off i]

end Knowing.Unnamed
