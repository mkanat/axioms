import ReasonSpace.Representation.Drawing

/-! An n-parameter family of legal configurations. X_i is a basis point.
The two designated individuals are opposite unit vectors. -/
noncomputable section
namespace ReasonAlgorithm
open ReasonSpace ReasonSpace.Paper
open scoped RealInnerProductSpace

abbrev Labels (n : ℕ) := Option (Option (Fin n))
abbrev Space (n : ℕ) := EuclideanSpace ℝ (Option (Fin n))
variable {n : ℕ}
def axis (i : Option (Fin n)) : Space n := EuclideanSpace.single i 1
def draw (u : Space n) : Labels n → Space n
  | none => u
  | some none => -u
  | some (some i) => axis (some i)

theorem coord (i j : Option (Fin n)) :
    axis i j = if j = i then 1 else 0 := by
  simp [axis,EuclideanSpace.single]

theorem unit : ‖axis (n := n) none‖ = 1 := by
  simp [axis,EuclideanSpace.single]

theorem distinct {u : Space n} (hu : 0 < u none) : Function.Injective (draw u) := by
  intro i j e
  have k := congrArg (fun a : Space n => a none) e
  rcases i with _|(_|i) <;> rcases j with _|(_|j) <;>
    simp [draw,coord] at k e ⊢ <;> try linarith
  by_contra h
  have m := congrArg (fun a : Space n => a (some i)) e
  simp [coord,h] at m

def system (u : Space n) (hu : 0 < u none) : Laws (Labels n) :=
  ofDrawing (draw u) (distinct hu)

theorem represented (u : Space n) (hu : 0 < u none) :
    RepresentsAll (draw u) (system u hu) := converse _ _

def favors (u : Space n) (i : Fin n) :=
  dist (axis (some i)) u < dist (axis (some i)) (-u)

theorem favors_iff (u : Space n) (i : Fin n) : favors u i ↔ 0 < u (some i) := by
  rw [favors,← dist_sq_lt,dist_eq_norm,dist_eq_norm,norm_sub_sq_real,norm_sub_sq_real,
    norm_neg,inner_neg_right]
  simp only [axis,EuclideanSpace.inner_single_left,map_one,one_mul]
  constructor <;> intro h <;> linarith

def fixed (a : W (Labels n)) : Space n :=
  ∑ i : Fin n, a (some (some i)) • axis (some i)

def weight (a : W (Labels n)) := a none - a (some none)

theorem decompose (u : Space n) (a : W (Labels n)) :
    mark (draw u) a = fixed a + weight a • u := by
  simp only [mark,Fintype.sum_option,draw,fixed,weight,sub_smul,smul_neg]
  abel

theorem orthogonal (a : W (Labels n)) : ⟪fixed a,axis none⟫ = 0 := by
  simp [fixed,sum_inner,real_inner_smul_left,axis,EuclideanSpace.inner_single_left,
    EuclideanSpace.single]

def direction (a b : W (Labels n)) : Space n :=
  (2*(weight a - weight b)) • (fixed a - fixed b)

theorem distance (a b : W (Labels n)) (u : Space n) (one : ‖u‖ = 1) :
    dist (mark (draw u) a) (mark (draw u) b) ^ 2 =
    ‖fixed a - fixed b‖ ^ 2 + (weight a - weight b)^2 + ⟪direction a b,u⟫ := by
  rw [dist_eq_norm,decompose,decompose,add_sub_add_comm,← sub_smul,
    norm_add_sq_real,real_inner_smul_right,norm_smul,one,mul_one,Real.norm_eq_abs,
    sq_abs,direction,real_inner_smul_left]
  ring

structure Question (n : ℕ) where
  a : W (Labels n)
  b : W (Labels n)
  c : W (Labels n)
  legal : Ask a b c

def Question.vector (q : Question n) := direction q.a q.b - direction q.a q.c

def Question.gap (q : Question n) (u : Space n) :=
  dist (mark (draw u) q.a) (mark (draw u) q.b) ^ 2 -
    dist (mark (draw u) q.a) (mark (draw u) q.c) ^ 2

theorem Question.affine (q : Question n) (u : Space n) (one : ‖u‖ = 1) :
    q.gap u = q.gap (axis none) + ⟪q.vector,u⟫ := by
  simp only [gap,distance _ _ u one,distance _ _ (axis none) unit,vector,direction,
    inner_sub_left,real_inner_smul_left,orthogonal]
  ring

end ReasonAlgorithm
