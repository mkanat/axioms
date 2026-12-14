import ReasonSpace.Axes

/-! §11.2 in coordinates relative to a known legal solution. In an arbitrary
larger space, only the length of the perpendicular component enters the
equations. One extra real coordinate therefore suffices for the test. -/
noncomputable section
open scoped RealInnerProductSpace
namespace ReasonSpace
variable {V I : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

structure Tie (V : Type*) where
  u : V
  v : V
  a : ℝ
  b : ℝ

namespace Tie
variable (t : Tie V)

/-- A proposed move has in-span part y and perpendicular height z.
The two old displacements at the solution are u and v. -/
def holds (y : V) (z : ℝ) :=
  ‖t.u+t.a • y‖^2 + (t.a*z)^2 = ‖t.v+t.b • y‖^2 + (t.b*z)^2

def normal := t.a • t.u - t.b • t.v
def coeff := t.a^2-t.b^2
def linear (d : V) := 2 * ⟪d,t.normal⟫ + t.coeff = 0

theorem expand (base : ‖t.u‖ = ‖t.v‖) (y : V) (z : ℝ) :
    t.holds y z ↔ 2 * ⟪y,t.normal⟫ + t.coeff * (‖y‖^2 + z^2) = 0 := by
  unfold holds normal coeff
  simp only [norm_add_sq_real,real_inner_smul_right,inner_sub_right,
    norm_smul,Real.norm_eq_abs,mul_pow,sq_abs,base]
  rw [real_inner_comm t.u y,real_inner_comm t.v y]
  constructor <;> intro h <;> linarith

theorem movement (base : ‖t.u‖ = ‖t.v‖) (legal : t.u ≠ 0) : ∃ d, t.linear d := by
  by_cases h : t.coeff = 0
  · exact ⟨0,by simp [linear,h]⟩
  have ne : t.normal ≠ 0 := by
    intro k
    have r := congrArg (fun x : V => ‖x‖^2) (sub_eq_zero.mp k)
    simp only [norm_smul,Real.norm_eq_abs,mul_pow,sq_abs,← base] at r
    exact h (sub_eq_zero.mpr (mul_right_cancel₀ (pow_ne_zero 2 (norm_ne_zero_iff.mpr legal)) r))
  refine ⟨(-t.coeff/(2*‖t.normal‖^2)) • t.normal,?_⟩
  unfold linear
  rw [real_inner_smul_left,real_inner_self_eq_norm_sq]
  have := norm_pos_iff.mpr ne
  field_simp
  ring

end Tie

/-- Exact tangency test in linear form. A nonzero move in any larger
dimension is possible iff the displayed system of linear equations is
solvable. The open set O can impose all previously strict conditions. -/
theorem can_move (T : I → Tie V) (base : ∀ i, ‖(T i).u‖ = ‖(T i).v‖)
    (O : Set (V × ℝ)) (op : IsOpen O) (here : (0,0) ∈ O) :
    (∃ y z, (y,z) ∈ O ∧ (y,z) ≠ (0,0) ∧ ∀ i, (T i).holds y z) ↔
      ∃ d, ∀ i, (T i).linear d := by
  constructor
  · rintro ⟨y,z,_,ne,h⟩
    have pos : 0 < ‖y‖^2 + z^2 := by
      by_cases e : y = 0
      · subst y
        have nz : z ≠ 0 := by intro g;exact ne (by rw [g])
        positivity
      have := norm_pos_iff.mpr e
      positivity
    refine ⟨(‖y‖^2 + z^2)⁻¹ • y,fun i => ?_⟩
    have eq := ((T i).expand (base i) y z).mp (h i)
    unfold Tie.linear
    rw [real_inner_smul_left]
    field_simp
    linarith
  · rintro ⟨d,g⟩
    let den (r : ℝ) := 1 + r^2 * ‖d‖^2
    have pos (r) : 0 < den r := by unfold den; positivity
    let k (r : ℝ) := r^2/den r
    let f (r : ℝ) := (k r • d, r/den r)
    have c : Continuous f := by
      have a (r) := (pos r).ne'
      have cont : Continuous den := by unfold den;fun_prop
      unfold f k
      fun_prop (disch := exact a _)
    have zero : f 0 ∈ O := by simpa [f,k] using here
    obtain ⟨δ,hδ,H⟩ := Metric.isOpen_iff.mp (op.preimage c) 0 zero
    let r := δ/2
    have hr : 0 < r := half_pos hδ
    have inside : f r ∈ O := H (show r ∈ Metric.ball 0 δ by
      rw [Metric.mem_ball,Real.dist_eq,sub_zero,abs_of_pos hr];exact half_lt_self hδ)
    refine ⟨_,_,inside,?_,fun i => ?_⟩
    · exact fun e => (div_pos hr (pos r)).ne' (congrArg Prod.snd e)
    have eq : ‖k r • d‖^2 + (r/den r)^2 = k r := by
      rw [norm_smul,Real.norm_eq_abs,mul_pow,sq_abs]
      unfold k
      have := (pos r).ne'
      field_simp
      unfold den
      ring
    rw [(T i).expand (base i),eq,real_inner_smul_left]
    have l := g i
    unfold Tie.linear at l
    linarith [congrArg (fun x => k r * x) l]

theorem one_insufficient (t : Tie V) (base : ‖t.u‖ = ‖t.v‖) (legal : t.u ≠ 0)
    (O : Set (V × ℝ)) (op : IsOpen O) (here : (0,0) ∈ O) :
    ∃ y z, (y,z) ∈ O ∧ (y,z) ≠ (0,0) ∧ t.holds y z := by
  obtain ⟨d,hd⟩ := t.movement base legal
  obtain ⟨y,z,h,n,k⟩ := (can_move (fun _ : Unit => t) (fun _ => base) O op here).mpr
    ⟨d,fun _ => hd⟩
  exact ⟨y,z,h,n,k ()⟩

variable {P : Type*}

/-- A term depends on the new mark through a single scalar, computed
solely by following its forks. -/
def influence : Term (Option P) → ℝ
  | .point none => 1
  | .point (some _) => 0
  | .joint i j => (influence i + influence j)/2

def shift (p : Option P → V) (y : V) (z : ℝ) : Option P → Plus V
  | none => axis (p none + y) z
  | some i => old (p (some i))

theorem shifted (p : Option P → V) (t : Term (Option P)) (y : V) (z : ℝ) :
    value (shift p y z) t = axis (value p t + influence t • y) (influence t*z) := by
  induction t with
  | point i => cases i <;> simp [shift,value,Term.eval,axis,old,influence]
  | joint i j a b =>
    change midpoint ℝ (value _ i) (value _ j) =
      axis (midpoint ℝ (value p i) (value p j) + _ • y) _
    rw [a,b,influence]
    unfold axis
    simp only [midpoint_eq_smul_add, invOf_eq_inv, ← WithLp.toLp_add,← WithLp.toLp_smul]
    congr 1
    ext
    · change (2:ℝ)⁻¹ • (value p i + influence i • y + (value p j + influence j • y)) = _;module
    · change (2:ℝ)⁻¹ * (influence i * z + influence j * z) = _;ring

theorem displacement (p : Option P → V) (i j : Term (Option P)) (y : V) (z : ℝ) :
    dist (value (shift p y z) i) (value (shift p y z) j) ^ 2 =
    ‖value p i - value p j + (influence i-influence j) • y‖^2 +
      ((influence i-influence j)*z)^2 := by
  rw [shifted,shifted,dist_eq_norm,WithLp.prod_norm_sq_eq_of_L2]
  simp [axis,Real.norm_eq_abs,sq_abs,sub_mul,sub_smul,add_sub_add_comm]

def Question.equation (q : Question (Option P)) (p : Option P → V) : Tie V :=
  ⟨value p q.a-value p q.b,value p q.c-value p q.d,
    influence q.a-influence q.b,influence q.c-influence q.d⟩

theorem Question.shift_iff (q : Question (Option P)) (p : Option P → V) (y : V) (z : ℝ) :
    dist (value (shift p y z) q.a) (value (shift p y z) q.b) =
      dist (value (shift p y z) q.c) (value (shift p y z) q.d) ↔ (q.equation p).holds y z := by
  rw [← dist_sq_eq,displacement,displacement]
  rfl

theorem shifted_continuous (p : Option P → V) (t : Term (Option P)) :
    Continuous (fun w : V × ℝ => value (shift p w.1 w.2) t) := by
  simp only [shifted,axis]
  fun_prop

theorem Question.movable (q : Question (Option P)) (p : Option P → V) (h : q.holds p)
    (O : Set (V × ℝ)) (op : IsOpen O) (here : (0,0) ∈ O) :
    ∃ y z, (y,z) ∈ O ∧ (y,z) ≠ (0,0) ∧ q.holds (shift p y z) := by
  let A := fun (i j : Term (Option P)) => {w : V × ℝ |
    value (shift p w.1 w.2) i ≠ value (shift p w.1 w.2) j}
  have a (i j) : IsOpen (A i j) := isOpen_ne_fun (shifted_continuous p i) (shifted_continuous p j)
  let U := A q.a q.b ∩ (A q.c q.d ∩ ((A q.a q.c ∪ A q.b q.d) ∩ (A q.a q.d ∪ A q.b q.c)))
  have u : IsOpen U := (a _ _).inter ((a _ _).inter
    (((a _ _).union (a _ _)).inter ((a _ _).union (a _ _))))
  have useU (w : V × ℝ) : w ∈ U ↔
      Legal (value (shift p w.1 w.2) q.a) (value (shift p w.1 w.2) q.b)
        (value (shift p w.1 w.2) q.c) (value (shift p w.1 w.2) q.d) := by
    simp only [U,A,Set.mem_inter_iff,Set.mem_union,Set.mem_ofPred_eq,Legal,ne_eq]
    tauto
  have zero : (0,0) ∈ U := by
    rw [useU]
    have e : shift p 0 0 = old ∘ p := by funext i; cases i <;> simp [shift,axis,old]
    have inj : Function.Injective (old : V → Plus V) :=
      fun _ _ k => congrArg (fun v : Plus V => v.ofLp.1) k
    simp only [e,old_term,Legal,ne_eq,inj.eq_iff]
    exact h.1
  have base : ‖(q.equation p).u‖ = ‖(q.equation p).v‖ := by
    simpa only [equation,dist_eq_norm] using h.2
  obtain ⟨y,z,⟨o,v⟩,ne,k⟩ := one_insufficient _ base (sub_ne_zero.mpr h.1.1) _
    (op.inter u) ⟨here,zero⟩
  exact ⟨y,z,o,ne,(useU _).mp v,(q.shift_iff ..).mpr k⟩

end ReasonSpace
