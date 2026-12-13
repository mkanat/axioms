import ReasonSpace.Converse

namespace ReasonSpace
open scoped RealInnerProductSpace
variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

theorem segment_prefers {a b x y t : V} (h : t ∈ segment ℝ a b)
    (p : dist a x < dist a y) (q : dist b x < dist b y) : dist t x < dist t y := by
  have eq (u : V) : dist u x < dist u y ↔
      2 * ⟪u,y-x⟫ < ‖y‖ ^ 2 - ‖x‖ ^ 2 := by
    rw [← dist_sq_lt,dist_eq_norm,dist_eq_norm,norm_sub_sq_real,norm_sub_sq_real,
      inner_sub_right]
    constructor <;> intro k <;> linarith
  have lin : IsLinearMap ℝ (fun u : V => 2 * ⟪u,y-x⟫) := by
    constructor
    · intro u v; rw [inner_add_left,mul_add]
    · intro r u; rw [real_inner_smul_left,smul_eq_mul]; ring
  exact (eq _).mpr ((convex_halfSpace_lt lin _).segment_subset
    ((eq _).mp p) ((eq _).mp q) h)

def ends (a b : V) (i : Bool) := if i then a else b

theorem interior_term {a b : V} (ne : a ≠ b) {S : Set V} (op : IsOpen S)
    {q : V} (hs : q ∈ S) (hq : q ∈ segment ℝ a b) :
    ∃ t : Term Bool, let z := t.eval (midpoint ℝ) (ends a b)
                     z ∈ S ∧ z ∈ segment ℝ a b ∧ z ≠ a ∧ z ≠ b := by
  rw [segment_eq_image] at hq
  obtain ⟨r,hr,rfl⟩ := hq
  let g := fun s : ℝ => (1-s) • a + s • b
  have o := op.preimage (show Continuous g by unfold g;fun_prop)
  obtain ⟨ε,he,k⟩ := Metric.isOpen_iff.mp o r hs
  let l := max 0 (r-ε)
  let u := min 1 (r+ε)
  have lu : l < u := by
    unfold l u
    rw [max_lt_iff,lt_min_iff,lt_min_iff]
    obtain ⟨h,j⟩ := hr
    exact ⟨⟨by norm_num,by linarith⟩,by linarith,by linarith⟩
  have inj : Function.Injective (ends a b) := by
    intro i j
    cases i <;> cases j <;> simp [ends,ne,Ne.symm ne]
  let F := ofPointsRealization _ inj
  obtain ⟨z,s,ls,su,ez,_⟩ := F.separate F (label _ true) (label _ false)
    (show 0 ≤ l from le_max_left ..) (show u ≤ 1 from min_le_left ..) lu
  change z.val = g s at ez
  obtain ⟨t,ht⟩ := z.property
  rw [max_lt_iff] at ls
  rw [lt_min_iff] at su
  refine ⟨t,?_⟩
  dsimp only
  rw [ht,ez]
  refine ⟨k ?_,?_,?_,?_⟩
  · rw [Metric.mem_ball,Real.dist_eq,abs_lt]
    exact ⟨by linarith [ls.2],by linarith [su.2]⟩
  · rw [segment_eq_image]
    exact ⟨s,⟨ls.1.le,su.1.le⟩,rfl⟩
  · intro e
    have h : s • (b-a) = 0 := by rw [show s • (b-a) = g s-a by unfold g;module,e,sub_self]
    exact smul_ne_zero ls.1.ne' (sub_ne_zero.mpr ne.symm) h
  · intro e
    have h : (1-s) • (a-b) = 0 := by
      rw [show (1-s) • (a-b) = g s-b by unfold g;module,e,sub_self]
    exact smul_ne_zero (sub_pos.mpr su.1).ne' (sub_ne_zero.mpr ne) h

/-- A disagreement witness needs only a finite term on the endpoints
and one further joint consideration with T. -/
theorem outside {a b t : V} (ne : a ≠ b) (out : t ∉ segment ℝ a b) :
    ∃ w : Term Bool, let u := w.eval (midpoint ℝ) (ends a b)
                     let v := midpoint ℝ u t
                     u ≠ a ∧ u ≠ b ∧ u ≠ t ∧ v ≠ a ∧ v ≠ b ∧ v ≠ t ∧ u ≠ v ∧
                      dist a u < dist a v ∧ dist b u < dist b v ∧ dist t v < dist t u := by
  have comp : IsCompact (segment ℝ a b) := by
    rw [segment_eq_image];exact isCompact_Icc.image (by fun_prop)
  have cv := convex_segment (𝕜 := ℝ) a b
  obtain ⟨q,hq,h⟩ := exists_norm_eq_iInf_of_complete_convex
    ⟨a,left_mem_segment ℝ a b⟩ comp.isComplete cv t
  have sep := (norm_eq_iInf_iff_real_inner_le_zero cv hq).mp h
  have tq : t ≠ q := by rintro rfl; contradiction
  have pref (x : V) (hx : x ∈ segment ℝ a b) : dist x q < dist x (midpoint ℝ q t) := by
    have k := sep x hx
    rw [real_inner_comm] at k
    rw [← dist_sq_lt,dist_comm x (midpoint ℝ q t),median,dist_comm q x,
      dist_comm t x,dist_comm q t,dist_eq_norm,dist_eq_norm,dist_eq_norm]
    rw [show x-t = (x-q)-(t-q) by abel,norm_sub_sq_real (x-q) (t-q)]
    nlinarith [sq_pos_of_pos (norm_pos_iff.mpr (sub_ne_zero.mpr tq))]
  let S := fun x : V => {u : V | dist x u < dist x (midpoint ℝ u t)}
  have op (x : V) : IsOpen (S x) := by
    apply isOpen_lt (by fun_prop)
    simp only [midpoint_eq_smul_add]
    fun_prop
  obtain ⟨w,hw⟩ := interior_term ne ((op a).inter (op b))
    ⟨pref a (left_mem_segment ..),pref b (right_mem_segment ..)⟩ hq
  let u := w.eval (midpoint ℝ) (ends a b)
  have ut : u ≠ t := fun e => out (e ▸ hw.2.1)
  have p : dist a u < dist a (midpoint ℝ u t) := hw.1.1
  have j : dist b u < dist b (midpoint ℝ u t) := hw.1.2
  refine ⟨w,hw.2.2.1,hw.2.2.2,ut,?_,?_,mt (midpoint_eq_right_iff ℝ).mp ut,
    Ne.symm (mt (midpoint_eq_left_iff ℝ).mp ut),p,j,?_⟩
  · intro e;rw [e,dist_self] at p;exact p.not_ge dist_nonneg
  · intro e;rw [e,dist_self] at j;exact j.not_ge dist_nonneg
  · rw [dist_comm t,dist_comm t u]
    have r := mid_dist u t t
    rw [midpoint_self] at r
    rw [r]
    exact half_lt_self (dist_pos.mpr ut)

variable {E D : Type*} [LinearOrder D] [OrderBot D]

inductive Built (s : System E D) (a t b : E) : E → Prop where
  | first : Built s a t b a
  | middle : Built s a t b t
  | last : Built s a t b b
  | joint {x y} : Built s a t b x → Built s a t b y → Built s a t b (s.j x y)

def System.Between (s : System E D) (a t b : E) :=
  ∀ u v, Built s a t b u → Built s a t b v →
    u ≠ a → u ≠ t → u ≠ b → v ≠ a → v ≠ t → v ≠ b → u ≠ v →
    s.d a u < s.d a v → s.d b u < s.d b v → s.d t u < s.d t v

theorem Realization.between {s : System E D} (F : Realization s V)
    {a t b : E} (ne : a ≠ b) : s.Between a t b ↔ F.f t ∈ segment ℝ (F.f a) (F.f b) := by
  constructor
  · intro h
    by_contra out
    obtain ⟨w,u⟩ := outside (F.inj.ne ne) out
    have e (z : Term Bool) : F.f (z.eval s.j (ends a b)) =
        z.eval (midpoint ℝ) (ends (F.f a) (F.f b)) ∧
        Built s a t b (z.eval s.j (ends a b)) := by
      induction z with
      | point i =>
        cases i
        · exact ⟨rfl,.last⟩
        · exact ⟨rfl,.first⟩
      | joint i j p q =>
        exact ⟨(F.mean _ _).trans (congrArg₂ (midpoint ℝ) p.1 q.1),.joint p.2 q.2⟩
    dsimp only at u
    rw [← (e w).1,← F.mean] at u
    obtain ⟨ua,ub,ut,va,vb,vt,uv,ha,hb,ht⟩ := u
    have k := h _ _ (e w).2 (.joint (e w).2 .middle)
      (mt (congrArg F.f) ua) (mt (congrArg F.f) ut) (mt (congrArg F.f) ub)
      (mt (congrArg F.f) va) (mt (congrArg F.f) vt) (mt (congrArg F.f) vb)
      (mt (congrArg F.f) uv) ((F.strict ..).mpr ha) ((F.strict ..).mpr hb)
    exact ht.not_ge ((F.strict ..).mp k).le
  · intro seg u v _ _ _ _ _ _ _ _ _ p q
    exact (F.strict ..).mpr (segment_prefers seg ((F.strict ..).mp p) ((F.strict ..).mp q))

end ReasonSpace
