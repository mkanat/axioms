import ReasonSpace.Inner
import ReasonSpace.Uniqueness

noncomputable section
namespace ReasonSpace
universe u
namespace Stage
variable {P : Type u} {E D : Type*} [LinearOrder D] [OrderBot D] [Nonempty P]
variable (s : Stage P E D) (o : P)

def pointChange (i : P) := s.image (delta (.point i) (.point o))

theorem image_zero (a b : Term P) : s.image (delta a b) = 0 ↔ s.val a = s.val b := by
  rw [s.vanishes]
  exact s.check_zero (n := 0) (by simp [At,Represents,delta])

theorem joint_change (a b : Term P) :
    s.image (delta a (.point o)) + s.image (delta b (.point o)) =
      (2:ℕ) • s.image (delta (.joint a b) (.point o)) := by
  rw [two_nsmul,← map_add,← map_add]
  congr 1
  apply Subtype.ext
  change weights a - weights (.point o) + (weights b - weights (.point o)) =
    weights (.joint a b) - weights (.point o) + (weights (.joint a b) - weights (.point o))
  rw [fork]
  module

variable [Fintype P]

def Coded (t : Term P) (a : Code (weights t)) :=
  a.eval (s.pointChange o) = a.n • s.image (delta t (.point o))

theorem expand_coded {t : Term P} {a : Code (weights t)} (h : s.Coded o t a)
    {k : ℕ} (hk : 0 < k) : s.Coded o t (a.expand k hk) := by
  unfold Coded at *
  rw [Code.expand_eval,h,smul_smul]
  rfl

theorem term_code (t : Term P) : ∃ a : Code (weights t), s.Coded o t a := by
  classical
  induction t with
  | point i =>
    let a : Code (weights (.point i)) :=
      ⟨1,by decide,fun j => if i = j then 1 else 0, by
        intro j
        simp [weights,Term.eval]⟩
    refine ⟨a,?_⟩
    simp [Coded,a,Code.eval,pointChange]
  | joint i j hi hj =>
    obtain ⟨u,hu⟩ := hi
    obtain ⟨v,hv⟩ := hj
    let a := u.expand _ v.pos
    let b := v.expand _ u.pos
    have ha : s.Coded o i a := s.expand_coded o hu v.pos
    have hb : s.Coded o j b := s.expand_coded o hv u.pos
    have eq : a.n = b.n := Nat.mul_comm _ _
    let c := a.add b eq
    let d : Code (weights (.joint i j)) := ⟨a.n*2, Nat.mul_pos a.pos (by decide), c.z, by
      intro l
      rw [c.spec,fork]
      change (a.n:ℝ) * (weights i l + weights j l) = _ * ((2:ℝ)⁻¹ * (weights i l + weights j l))
      push_cast
      ring⟩
    refine ⟨d,?_⟩
    change c.eval (s.pointChange o) = (a.n*2) • s.image (delta (.joint i j) (.point o))
    unfold Coded at ha hb
    rw [Code.add_eval,ha,hb,← eq,← nsmul_add,s.joint_change,mul_smul]

variable {e : s.G}

theorem measure (f : s.orderModel.Ext e (s.pointChange o)) (t u : Term P) :
    f.F (weights t - weights u) = s.orderModel.N e (s.image (delta t u)) := by
  obtain ⟨a,ha⟩ := s.term_code o t
  obtain ⟨b,hb⟩ := s.term_code o u
  have k := s.expand_coded o ha b.pos
  have l := s.expand_coded o hb a.pos
  let i := a.expand _ b.pos
  let j := b.expand _ a.pos
  have eq : i.n = j.neg.n := Nat.mul_comm _ _
  have eq' : i.n = j.n := eq
  have d : delta t (.point o) - delta u (.point o) = delta t u := by
    apply Subtype.ext
    exact sub_sub_sub_cancel_right _ _ _
  rw [sub_eq_add_neg,f.read (i.add j.neg eq),Code.add_eval,Code.neg_eval]
  change i.eval (s.pointChange o) = i.n • _ at k
  change j.eval (s.pointChange o) = j.n • _ at l
  rw [k,l,← eq',← sub_eq_add_neg,← nsmul_sub,← map_sub,d,
    s.orderModel.homogeneous f.st f.he]
  exact mul_div_cancel_left₀ _ (show (i.n:ℝ) ≠ 0 from (Nat.cast_pos.mpr i.pos).ne')

/-- The forward direction of §§4–7. No geometric hypothesis on E or D.
The finite label type bounds the dimension, even when the set of effects
is infinite. -/
theorem representation [Nontrivial P] :
    ∃ (V : Type u) (_ : NormedAddCommGroup V) (_ : InnerProductSpace ℝ V),
      FiniteDimensional ℝ V ∧ Module.finrank ℝ V ≤ Fintype.card P - 1 ∧
      Nonempty (Realization s.toSystem V) := by
  classical
  obtain ⟨a,b,h⟩ := exists_pair_ne P
  let unit := s.pointChange b a
  have hu : unit ≠ 0 := mt (s.image_zero (.point a) (.point b)).mp (s.distinct.ne h)
  obtain ⟨F,cont,read⟩ := s.orderModel.extension s.stability hu (s.pointChange b)
  let f : s.orderModel.Ext unit (s.pointChange b) := ⟨s.stability,hu,F,cont,read⟩
  obtain ⟨V,group,inner,g,sur,norm⟩ :=
    inner_quotient f.F f.nonneg f.smul f.add f.parallelogram
  have kernel : g (weights (.point b)) = 0 := by
    obtain ⟨c,hc⟩ := s.term_code b (.point b)
    unfold Coded at hc
    rw [norm_eq_zero.symm,norm,f.read c,hc,(s.image_zero _ _).mpr rfl,smul_zero,
      s.orderModel.norm_zero s.stability hu,zero_div]
  have ne : weights (.point b) ≠ 0 := by
    intro z
    have e := congrFun z b
    simp [weights,Term.eval] at e
  obtain ⟨fd,bound⟩ := dimension g sur ne kernel
  have dist_eq (t u : Term P) :
      dist (g (weights t)) (g (weights u)) = s.orderModel.N unit (s.image (delta t u)) := by
    rw [dist_eq_norm,← map_sub,norm,s.measure]
  choose rep hr using s.generated_by
  let φ := fun x => g (weights (rep x))
  have φt (t : Term P) : φ (s.val t) = g (weights t) := by
    apply dist_eq_zero.mp
    unfold φ
    rw [dist_eq,(s.image_zero _ _).mpr (hr _),s.orderModel.norm_zero s.stability hu]
  refine ⟨V,group,inner,fd,bound,⟨⟨φ,?_,?_⟩⟩⟩
  · intro x y
    have k : s.val (.joint (rep x) (rep y)) = s.j x y := by simp [val,Term.eval,hr]
    rw [← k,φt,fork,map_smul,map_add,midpoint_eq_smul_add,invOf_eq_inv]
  · intro i j k l
    unfold φ
    rw [dist_eq,dist_eq,s.orderModel.compares s.stability hu]
    change _ ↔ s.L (delta (rep i) (rep j)) ≤ s.L (delta (rep k) (rep l))
    simpa only [size,val,hr] using (s.original (rep i) (rep j) (rep k) (rep l)).symm

end Stage
end ReasonSpace
