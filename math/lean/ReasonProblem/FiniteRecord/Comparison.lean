import ReasonProblem.FiniteRecord.Signs

/-! Convert the two directions of a permitted comparison to signs
of rational linear forms on the matrix. The weights come from the
existing expressions and do not describe coordinates in space. -/
namespace ReasonProblem.FiniteRecord
open ReasonSpace.Paper Classical
noncomputable section
variable {I : Type} [Fintype I] {a x y : W I}

def rational (r : ℝ) : ℚ := if h : ∃ q : ℚ, r = q then h.choose else 0

theorem recover {r : ℝ} (h : ∃ q : ℚ, r = q) : (rational r:ℝ) = r := by
  rw [rational,dite_eq_left h]
  exact h.choose_spec.symm

theorem shares (a : Valid x) (i : I) : ∃ q : ℚ, x i = q := by
  obtain ⟨n,h⟩ := a.count.exists
  obtain ⟨m,e⟩ := h i
  exact ⟨(m:ℚ)/2^n,by simp [e,mul_div_cancel_left₀]⟩

def coeff (a x : W I) (i : I × I) :=
  (rational (a i.1) - rational (x i.1)) * (rational (a i.2) - rational (x i.2))

def difference (a x y : W I) : Form I :=
  ⟨0,fun i => coeff a x i - coeff a y i⟩

theorem quad_sum (G : Sq I) (u v : W I) :
    quad G u v = ∑ i : I × I, (u i.1-v i.1)*(u i.2-v i.2)*G i.1 i.2 := by
  simp [quad,Matrix.mulVec,dotProduct,Finset.mul_sum,Fintype.sum_prod_type]
  apply Finset.sum_congr rfl
  intro i _
  apply Finset.sum_congr rfl
  intro j _
  ring

theorem coeff_val (G : Sq I) (ha : Valid a) (hx : Valid x) :
    (∑ i, (coeff a x i:ℝ)*G i.1 i.2) = quad G a x := by
  rw [quad_sum]
  simp [coeff,recover (shares ha _),recover (shares hx _)]

theorem difference_val (G : Sq I) (ha : Valid a) (hx : Valid x) (hy : Valid y) :
    (difference a x y).val G = quad G a x - quad G a y := by
  simp [Form.val,difference,sub_mul,Finset.sum_sub_distrib,coeff_val G ha hx,coeff_val G ha hy]

theorem bit_iff (G : Sq I) (ok : Ask a x y) :
    bits G a x y ↔ 0 ≤ (difference a y x).val G := by
  simp [bits,ok,difference_val G ok.subject ok.second ok.first]

variable {X : Type} [Primcodable X] {p u v : X → W I}

def Computed (p : X → W I) := ∀ i, Calc fun z => p z i

theorem Computed.fixed (h : Valid x) : Computed fun _ : X => x :=
  fun i => (Calc.rat (rational (x i))).change (fun _ => recover (shares h i))

omit [Fintype I] in
theorem Computed.coefficient (hp : Computed p) (hu : Computed u) (i : I × I) :
    Calc fun z => (coeff (p z) (u z) i:ℝ) := by
  apply (((hp i.1).sub (hu i.1)).mul ((hp i.2).sub (hu i.2))).change
  intro z
  simp [coeff,recover ((hp _).has_rational z),recover ((hu _).has_rational z)]

omit [Fintype I] in
theorem computed_difference (hp : Computed p) (hu : Computed u) (hv : Computed v) :
    Presented fun z => difference (p z) (u z) (v z) :=
  ⟨Calc.rat _,fun i => ((hp.coefficient hu i).sub (hp.coefficient hv i)).change
    (by simp [difference])⟩

theorem Effective.compare {G : Sq I} (h : Effective G)
    (hp : Computed p) (hu : Computed u) (hv : Computed v)
    (ok : ∀ z, Ask (p z) (u z) (v z)) :
    ComputablePred fun z => bits G (p z) (u z) (v z) := by
  apply (h _ (computed_difference hp hu hv)).not.of_eq
  intro z
  simp [bits,ok z,difference_val G (ok z).subject (ok z).first (ok z).second]

end
end ReasonProblem.FiniteRecord
