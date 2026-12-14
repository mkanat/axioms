import ReasonSpace.Position

noncomputable section
namespace ReasonSpace.IrrationalDivision

/-- Endpoints 0 and 1, with the new mark at parameter t. -/
def marks (t : ℝ) : Option Bool → ℝ
  | none => t
  | some false => 0
  | some true => 1

def intercept (a : Term (Option Bool)) := a.eval (fun x y : ℚ => (x+y)/2)
  (fun i => if i = some true then 1 else 0)

def slope (a : Term (Option Bool)) := a.eval (fun x y : ℚ => (x+y)/2)
  (fun i => if i = none then 1 else 0)

theorem affine (t : ℝ) (a : Term (Option Bool)) :
    value (marks t) a = (intercept a:ℝ) + (slope a:ℝ)*t ∧ influence a = (slope a:ℝ) := by
  induction a with
  | point i =>
    rcases i with _|(_|_) <;> norm_num [marks,value,Term.eval,intercept,slope,influence]
  | joint a b ha hb =>
    obtain ⟨u,v⟩ := ha
    obtain ⟨w,z⟩ := hb
    unfold value slope intercept at *
    simp only [Term.eval,influence,u,v,w,z,midpoint_eq_smul_add,invOf_eq_inv,smul_eq_mul]
    push_cast
    constructor <;> ring

variable {t : ℝ} (irr : ∀ q : ℚ, t ≠ q)
include irr

theorem coeff {a b c d : ℚ} (h : (a:ℝ)+b*t = c+d*t) : (b:ℝ) = d := by
  by_contra ne
  apply irr ((c-a)/(b-d))
  push_cast
  rw [eq_div_iff (sub_ne_zero.mpr ne)]
  linarith

def result (q : Question (Option Bool)) (t z : ℝ) :=
  let p := shift (marks t) 0 z
  dist (value p q.a) (value p q.b) - dist (value p q.c) (value p q.d)

theorem tied (q : Question (Option Bool)) (h : result q t 0 = 0) (z : ℝ) :
    result q t z = 0 := by
  have pair (a b : Term (Option Bool)) (s : ℝ) :
      dist (value (shift (marks t) 0 s) a) (value (shift (marks t) 0 s) b)^2 =
      (value (marks t) a-value (marks t) b)^2 + (influence a-influence b)^2*s^2 := by
    rw [displacement,smul_zero,add_zero,Real.norm_eq_abs,sq_abs,mul_pow]
  unfold result at *
  dsimp only at *
  rw [sub_eq_zero,← dist_sq_eq,pair,pair] at h ⊢
  simp only [ne_eq,OfNat.ofNat_ne_zero,not_false_eq_true,zero_pow,mul_zero,add_zero] at h
  rw [h]
  have aux (a b : Term (Option Bool)) :
      value (marks t) a-value (marks t) b =
      ((intercept a-intercept b:ℚ):ℝ) + ((slope a-slope b:ℚ):ℝ)*t := by
    rw [(affine t a).1,(affine t b).1]; push_cast; ring
  rw [aux,aux] at h
  simp only [(affine t _).2]
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp h with e | e
  · have k := coeff irr e
    push_cast at k
    rw [k]
  · have k := coeff irr (a := intercept q.a-intercept q.b) (b := slope q.a-slope q.b)
      (c := -(intercept q.c-intercept q.d)) (d := -(slope q.c-slope q.d)) (by
        rw [e,Rat.cast_neg,Rat.cast_neg];ring)
    push_cast at k
    rw [k,neg_sq]

/-- For any finite family of questions, all signs survive at some
strictly positive perpendicular height smaller than any requested bound. -/
theorem finite_record {I : Type*} [Finite I] (q : I → Question (Option Bool))
    {ε : ℝ} (pos : 0 < ε) : ∃ z : ℝ, 0 < z ∧ z < ε ∧
      ∀ i, (result (q i) t z < 0 ↔ result (q i) t 0 < 0) ∧
        (result (q i) t z = 0 ↔ result (q i) t 0 = 0) := by
  let F := fun i => result (q i) t
  have cont (i : I) : Continuous (F i) := by
    have k (a : Term (Option Bool)) : Continuous (fun z : ℝ => value (shift (marks t) 0 z) a) :=
      (shifted_continuous (marks t) a).comp (show Continuous (fun z : ℝ => ((0:ℝ),z)) by fun_prop)
    exact ((k _).dist (k _)).sub ((k _).dist (k _))
  let U (i : I) := {z | (F i z < 0 ↔ F i 0 < 0) ∧ (F i z = 0 ↔ F i 0 = 0)}
  have op (i : I) : IsOpen (U i) := by
    rcases lt_trichotomy (F i 0) 0 with a|a|a
    · have e : U i = {z | F i z < 0} := by
        ext z
        simp only [U,Set.mem_ofPred_eq,a,a.ne]
        grind
      rw [e];exact isOpen_lt (cont i) continuous_const
    · have h (z : ℝ) : F i z = 0 := tied irr _ a z
      simp [U,h]
    · have e : U i = {z | 0 < F i z} := by
        ext z
        simp only [U,Set.mem_ofPred_eq,a.not_gt,a.ne']
        grind
      rw [e];exact isOpen_lt continuous_const (cont i)
  obtain ⟨δ,d,k⟩ := Metric.isOpen_iff.mp (isOpen_iInter_of_finite op) 0
    (Set.mem_iInter.mpr (fun i => ⟨Iff.rfl,Iff.rfl⟩))
  have g := half_lt_self (lt_min pos d)
  have l := half_pos (lt_min pos d)
  exact ⟨_,l,g.trans_le (min_le_left _ _),Set.mem_iInter.mp (k (by
    rw [Metric.mem_ball,Real.dist_eq,sub_zero,abs_of_pos l]
    exact g.trans_le (min_le_right _ _)))⟩

end ReasonSpace.IrrationalDivision
