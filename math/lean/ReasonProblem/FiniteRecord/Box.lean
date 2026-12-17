import ReasonSpace.Consequences.Decisions.Certificates

/-! A bounded box of ordinary drawings for the proof of a finite
certificate theorem. The entries of the Gram matrix are quadratic,
so we can give a rational error allowance on each cell. -/
namespace ReasonProblem.FiniteRecord
open ReasonSpace
noncomputable section

structure Form (I : Type) where
  c : ℚ
  w : I × I → ℚ

abbrev Frame (I : Type) := I × I → ℝ
abbrev Sq (I : Type) := Matrix I I ℝ

variable {I : Type} [Fintype I]

def draw (x : Frame I) (i : I) : EuclideanSpace ℝ I :=
  WithLp.toLp 2 (fun j => x (i,j))

def mat (x : Frame I) := Matrix.gram ℝ (draw x)

theorem entry (x : Frame I) (i j : I) :
    mat x i j = ∑ k, x (i,k)*x (j,k) := by
  simp [mat,Matrix.gram_apply,EuclideanSpace.inner_eq_star_dotProduct,draw,dotProduct,mul_comm]

theorem positive (x : Frame I) : (mat x).PosSemidef :=
  Matrix.posSemidef_gram ℝ _

theorem drawn {G : Sq I} (p : G.PosSemidef) : ∃ x, mat x = G := by
  obtain ⟨u,rfl⟩ := vectors p
  exact ⟨fun a => u a.1 a.2,rfl⟩

def box (I : Type) (K : ℕ) : Set (Frame I) := Set.Icc (fun _ => -(K:ℝ)) (fun _ => K)
theorem large (x : Frame I) : ∃ K : ℕ, x ∈ box I K := by
  obtain ⟨k,g⟩ := exists_nat_gt (∑ i, |x i|)
  have b (i) : |x i| ≤ (k:ℝ) :=
    (Finset.single_le_sum (f := fun j => |x j|) (fun j _ => abs_nonneg _) (Finset.mem_univ i)).trans g.le
  exact ⟨k,fun i => (abs_le.mp (b i)).1,fun i => (abs_le.mp (b i)).2⟩

def Form.val (f : Form I) (G : Sq I) :=
  (f.c:ℝ) + ∑ a, (f.w a:ℝ) * G a.1 a.2

def Form.neg (f : Form I) : Form I := ⟨-f.c,fun i => -f.w i⟩

@[simp] theorem Form.val_neg (f : Form I) (G : Sq I) : f.neg.val G = -f.val G := by
  simp [Form.val,Form.neg,Finset.sum_neg_distrib,add_comm]

theorem Form.continuous (f : Form I) :
    Continuous fun x => f.val (mat x) := by
  simp only [Form.val,entry]
  fun_prop

def Form.bound (f : Form I) (K : ℕ) :=
  (∑ a, |(f.w a:ℝ)|) * (Fintype.card I * (2*(K:ℝ)))

theorem Form.nonneg (f : Form I) (K : ℕ) : 0 ≤ f.bound K := by unfold bound; positivity

variable {x y : Frame I} {K : ℕ} {d : ℝ}

omit [Fintype I] in
private theorem product_error (hx : x ∈ box I K) (hy : y ∈ box I K)
    (hd : ∀ i, |x i-y i| ≤ d) (a b : I × I) :
    |x a*x b - y a*y b| ≤ 2 * (K:ℝ) * d := by
  rw [show x a*x b - y a*y b = (x a-y a)*x b + y a*(x b-y b) by ring]
  apply (abs_add_le _ _).trans
  rw [abs_mul,abs_mul]
  have bx : |x b| ≤ (K:ℝ) := abs_le.mpr ⟨hx.1 _,hx.2 _⟩
  have ay : |y a| ≤ (K:ℝ) := abs_le.mpr ⟨hy.1 _,hy.2 _⟩
  calc
    _ ≤ d*K + K*d := add_le_add
      (mul_le_mul (hd a) bx (abs_nonneg _) ((abs_nonneg _).trans (hd a)))
      (mul_le_mul ay (hd b) (abs_nonneg _) (by positivity))
    _ = _ := by ring

theorem Form.error (f : Form I) (hx : x ∈ box I K) (hy : y ∈ box I K)
    (hd : ∀ i, |x i-y i| ≤ d) :
    |f.val (mat x) - f.val (mat y)| ≤ f.bound K * d := by
  have a (i j : I) : |mat x i j - mat y i j| ≤ Fintype.card I * (2*(K:ℝ)) * d := by
    rw [entry,entry,← Finset.sum_sub_distrib]
    apply (Finset.abs_sum_le_sum_abs _ _).trans
    exact (Finset.sum_le_sum (fun k _ => product_error hx hy hd (i,k) (j,k))).trans
      (by simp [mul_assoc])
  rw [Form.val,Form.val,add_sub_add_left_eq_sub,← Finset.sum_sub_distrib]
  apply (Finset.abs_sum_le_sum_abs _ _).trans
  rw [bound,mul_assoc,Finset.sum_mul]
  refine Finset.sum_le_sum fun i _ => ?_
  rw [← mul_sub,abs_mul]
  exact mul_le_mul_of_nonneg_left (a _ _) (abs_nonneg _)

end
end ReasonProblem.FiniteRecord
