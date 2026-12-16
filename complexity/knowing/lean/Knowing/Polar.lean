import Knowing.RowCode

/-! # Mixed differences of a grid of deformed disjunctions -/

noncomputable section
namespace Knowing.Deform
open Finset Polynomial
open scoped Classical

variable {V F : Type} [Fintype V] [DecidableEq V] [Field F]

abbrev Family (V F : Type) [Field F] := Finset V → Finset V → V × V → F[X]

def StartsOr (P : Family V F) : Prop :=
  ∀ x y e, (P x y e).eval 0 = if e.1 ∈ x ∨ e.2 ∈ y then 1 else 0

def mixed (P : Family V F) (t : F) (x y : Finset V) (e : V × V) :=
  (P x ∅ e).eval t + (P ∅ y e).eval t - (P x y e).eval t - (P ∅ ∅ e).eval t

def pairs (P : Family V F) : Matrix (V × V) (V × V) F[X] :=
  Matrix.of fun ij e => P {ij.1} ∅ e + P ∅ {ij.2} e - P {ij.1} {ij.2} e - P ∅ ∅ e

/-- Pure terms on one side can be arbitrary. We only require the mixed
difference to add over the rectangle of present pairs. -/
def BilinearAt (P : Family V F) (t : F) :=
  ∀ x y e, mixed P t x y e = ∑ i ∈ x, ∑ j ∈ y, ((pairs P) (i,j) e).eval t

theorem pairDegree {P : Family V F} {R : ℕ} (d : ∀ x y e, (P x y e).natDegree ≤ R) :
    (pairs P).det.natDegree ≤ Fintype.card V ^ 2 * R := by
  rw [sq,← Fintype.card_prod]
  apply degree_det
  intro ij e
  refine (natDegree_sub_le _ _).trans (max_le ?_ (d ∅ ∅ e))
  refine (natDegree_sub_le _ _).trans (max_le ?_ (d {ij.1} {ij.2} e))
  exact (natDegree_add_le _ _).trans (max_le (d _ _ e) (d _ _ e))

theorem pairStart {P : Family V F} (h : StartsOr P) : (pairs P).det ≠ 0 := by
  unfold StartsOr at h
  have id : (evalRingHom 0).mapMatrix (pairs P) = 1 := by
    apply Matrix.ext
    rintro ⟨i,j⟩ ⟨a,b⟩
    rw [Matrix.one_apply]
    change (pairs P (i,j) (a,b)).eval 0 = _
    by_cases p : a = i <;> by_cases q : b = j <;>
      simp [pairs,eval_sub,eval_add,h,p,q] <;> grind
  intro e
  have one := (evalRingHom 0).map_det (pairs P)
  rw [id,e,map_zero,Matrix.det_one] at one
  exact zero_ne_one one

def rowSet (s : Finset (V × V)) (i : V) := univ.filter fun j => (i,j) ∈ s
def colSet (s : Finset (V × V)) (j : V) := univ.filter fun i => (i,j) ∈ s

theorem byRow {P : Family V F} {t : F} (bil : BilinearAt P t) (s : Finset (V × V)) (e) :
    (∑ k ∈ s, ((pairs P) k e).eval t) = ∑ i, mixed P t {i} (rowSet s i) e := by
  unfold BilinearAt at bil
  have a : s = univ.filter (fun k => k ∈ s) := by simp
  conv_lhs => rw [a,sum_filter,Fintype.sum_prod_type]
  simp only [bil, rowSet, sum_singleton, sum_filter]

theorem byCol {P : Family V F} {t : F} (bil : BilinearAt P t) (s : Finset (V × V)) (e) :
    (∑ k ∈ s, ((pairs P) k e).eval t) = ∑ j, mixed P t (colSet s j) {j} e := by
  unfold BilinearAt at bil
  have a : s = univ.filter (fun k => k ∈ s) := by simp
  conv_lhs => rw [a,sum_filter,Fintype.sum_prod_type_right]
  simp only [bil, colSet, sum_singleton, sum_filter]


omit [Fintype V] [DecidableEq V] in
/-- In particular the polynomial a+b-ab of two affine inputs works, even
if each of those inputs uses coordinates on both sides. -/
theorem ofAffine (P : Family V F) (t : F)
    (form : ∀ e, ∃ (a b : F) (u v w z : V → F), ∀ x y,
      let p := a + (∑ i ∈ x, u i) + ∑ j ∈ y, v j
      let q := b + (∑ i ∈ x, w i) + ∑ j ∈ y, z j
      (P x y e).eval t = p+q-p*q) : BilinearAt P t := by
  intro x y e
  obtain ⟨a,b,u,v,w,z,h⟩ := form e
  have val (x y : Finset V) : mixed P t x y e =
      (∑ i ∈ x, u i)*(∑ j ∈ y, z j) + (∑ i ∈ x, w i)*(∑ j ∈ y, v j) := by
    simp [mixed,h]
    ring
  have one (i j) : ((pairs P) (i,j) e).eval t = u i*z j + w i*v j := by
    simpa [mixed,pairs,eval_sub,eval_add] using val {i} {j}
  simp only [val,one,sum_mul,mul_sum,sum_add_distrib]
  exact congrArg₂ (· + ·) (sum_comm) (sum_comm)

end Knowing.Deform
