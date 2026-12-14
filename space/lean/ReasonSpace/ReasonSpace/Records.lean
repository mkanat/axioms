import ReasonSpace.Converse
import Mathlib.Analysis.InnerProductSpace.GramMatrix
import Mathlib.Analysis.Matrix.Order

noncomputable section
namespace ReasonSpace
open scoped Matrix MatrixOrder
universe u
variable {P : Type u} [Fintype P] {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- Use all label coordinates. Translating one label to the origin would
just make one row and column of this matrix zero. -/
def Q (M : Matrix P P ℝ) (a b : Term P) :=
  let x := weights a - weights b
  star x ⬝ᵥ M *ᵥ x

theorem gram_distance (p : P → V) (a b : Term P) :
    Q (Matrix.gram ℝ p) a b =
      dist (a.eval (midpoint ℝ) p) (b.eval (midpoint ℝ) p) ^ 2 := by
  unfold Q
  rw [Matrix.star_dotProduct_gram_mulVec,real_inner_self_eq_norm_sq,dist_eq_norm,
    weighted,weighted]
  simp only [Pi.sub_apply,sub_smul,Finset.sum_sub_distrib]

theorem vectors {M : Matrix P P ℝ} (h : M.PosSemidef) :
    ∃ p : P → EuclideanSpace ℝ P, M = Matrix.gram ℝ p := by
  classical
  obtain ⟨B,rfl⟩ := CStarAlgebra.nonneg_iff_eq_star_mul_self.mp h.nonneg
  refine ⟨fun i => WithLp.toLp 2 (fun j => B j i),?_⟩
  ext i j
  simp [Matrix.star_eq_conjTranspose,Matrix.mul_apply,EuclideanSpace.inner_eq_star_dotProduct,
    dotProduct,mul_comm]

/-- Predicates on comparison tables can impose ties, strict inequalities,
coincidences, and all legality guards. A finite record restricts finitely
many entries. Coincidence uses the bottom convention of the proof. -/
abbrev TableOf (P : Type*) := Term P → Term P → Term P → Term P → Prop

def GramTest (M : Matrix P P ℝ) (record : TableOf P → Prop) :=
  M.PosSemidef ∧ (∀ i j : P, i ≠ j → 0 < Q M (.point i) (.point j)) ∧
    record (fun a b c d => Q M a b ≤ Q M c d)

variable {E D : Type*} [LinearOrder D] [OrderBot D]

def Stage.answers (s : Stage P E D) : TableOf P := fun a b c d => s.size a b ≤ s.size c d

theorem Stage.certificate [Nontrivial P] (s : Stage P E D) {record : TableOf P → Prop}
    (h : record s.answers) : ∃ M, GramTest M record := by
  obtain ⟨V,grp,ip,_,_,⟨f⟩⟩ := s.representation
  let p := f.f ∘ s.p
  have t (a : Term P) : a.eval (midpoint ℝ) p = f.f (s.val a) := by
    induction a with
    | point => rfl
    | joint a b ha hb =>
      rw [Term.eval,ha,hb,← f.mean]
      rfl
  refine ⟨Matrix.gram ℝ p,Matrix.posSemidef_gram _ _,?_,?_⟩
  · intro i j ne
    rw [gram_distance]
    exact sq_pos_of_pos (dist_pos.mpr ((f.inj.comp s.distinct).ne ne))
  · have eq : (fun a b c d => Q (Matrix.gram ℝ p) a b ≤ Q (Matrix.gram ℝ p) c d) =
        s.answers := by
      funext a b c d
      apply propext
      rw [gram_distance,gram_distance,t,t,t,t,dist_sq_le]
      exact (f.order ..).symm
    rwa [eq]

theorem GramTest.complete {record : TableOf P → Prop} {M : Matrix P P ℝ}
    (h : GramTest M record) :
    ∃ (E : Type u) (s : Stage P E NNReal), record s.answers := by
  obtain ⟨pos,sep,ok⟩ := h
  obtain ⟨p,rfl⟩ := vectors pos
  have inj : Function.Injective p := by
    intro i j eq
    by_contra ne
    have k := sep i j ne
    rw [gram_distance,Term.eval,Term.eval,eq,dist_self] at k
    norm_num at k
  refine ⟨_,ofPoints p inj,?_⟩
  have eq : (fun a b c d => Q (Matrix.gram ℝ p) a b ≤ Q (Matrix.gram ℝ p) c d) =
      (ofPoints p inj).answers := by
    funext a b c d
    apply propext
    rw [gram_distance,gram_distance,dist_sq_le]
    rw [← underlying p a,← underlying p b,← underlying p c,← underlying p d]
    exact Iff.rfl
  rwa [eq] at ok

end ReasonSpace
