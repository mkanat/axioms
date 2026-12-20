import ReasonSpace.Consequences.Constructions.Collections
import ReasonSpace.Consequences.Constructions.FiniteSearch

/-! Four letters on one line. Coordinates certify choices of individual labels.
The predicates for comparison and midpoint use only the space paper's questions. -/
noncomputable section
namespace ReasonComputation
open ReasonSpace ReasonSpace.Paper ReasonSpace.Paper.Display

abbrev Board := Display.{0} ℝ
inductive Letter where
  | A | B | C | D
  deriving DecidableEq, Repr

def anchor : Letter → ℝ
  | .A => 0
  | .B => 1
  | .C => 2
  | .D => 3

def middle (a : Letter) (x : ℝ) := (anchor a + x) / 2
def put (a : Letter) (x : ℝ) := middle a x / 2
def code : List Letter → ℝ
  | [] => 1/2
  | a :: w => put a (code w)

theorem inside (w : List Letter) : 0 < code w ∧ code w < 1 := by
  induction w with
  | nil => norm_num [code]
  | cons a w ih =>
    cases a <;> simp only [code, put, middle, anchor] <;> constructor <;> linarith

theorem interval (a : Letter) (w : List Letter) :
    anchor a / 4 < code (a :: w) ∧ code (a :: w) < (anchor a + 1) / 4 := by
  simp only [code, put, middle]
  constructor <;> linarith [inside w]

theorem code_injective : Function.Injective code := by
  have ne (a : Letter) (w : List Letter) : code (a :: w) ≠ code [] := by
    have h := interval a w
    cases a <;> norm_num [anchor] at h <;> change _ ≠ (1:ℝ)/2 <;> intro e <;> linarith
  intro xs
  induction xs with
  | nil =>
    rintro (_|⟨b,ys⟩) eq
    · rfl
    · exact ((ne b ys) eq.symm).elim
  | cons a xs ih =>
    rintro (_|⟨b,ys⟩) eq
    · exact (ne a xs eq).elim
    have ab : a = b := by
      have h := interval a xs
      have k := interval b ys
      cases a <;> cases b <;> first | rfl | (norm_num [anchor] at h k; exfalso; linarith)
    subst b
    simp only [code,put,middle] at eq
    exact congrArg (List.cons a) (ih (by linarith))

/-- A coordinate in the proof must name an individual at this stage. -/
def Mid (d : Board) (x y z : ℝ) :=
  ∃ i j k : d.labels, d.drawing i = x ∧ d.drawing j = y ∧ d.drawing k = z ∧
    d.decisions.M (atom i) (atom j) (atom k)

/-- One weak answer. Reversing the alternatives supplies the other answer bit. -/
def Near (d : Board) (x a b : ℝ) :=
  ∃ i : d.labels, d.drawing i = x ∧ ∃ j, d.drawing j = a ∧ ∃ k, d.drawing k = b ∧
    d.decisions.r (atom i) (atom j) (atom k)

variable {d e : Board} {x y z a b : ℝ}

theorem mid_value (m : Mid d x y z) : y = (x + z) / 2 := by
  obtain ⟨i,j,k,rfl,rfl,rfl,h⟩ := m
  have eq := (d.verifies.mid (d.decisions.domain h.1.1) (d.decisions.domain h.2.1)).mp h
  simpa [mark_atom,midpoint_eq_smul_add,div_eq_mul_inv,mul_comm] using eq

theorem mid_of (hx : d.Has x) (hy : d.Has y) (hz : d.Has z) (ne : x ≠ z)
    (eq : y = (x + z) / 2) : Mid d x y z := by
  obtain ⟨i,rfl⟩ := hx
  obtain ⟨j,rfl⟩ := hy
  obtain ⟨k,rfl⟩ := hz
  have ij : i ≠ j := by rintro rfl; apply ne; linarith
  have jk : j ≠ k := by rintro rfl; apply ne; linarith
  refine ⟨i,j,k,rfl,rfl,rfl,(d.verifies.midpoint_test ij (fun e => ne (congrArg _ e)) jk).mpr ?_⟩
  rw [midpoint_eq_smul_add,invOf_eq_inv,smul_eq_mul]
  linarith

theorem near_iff (hx : d.Has x) (ha : d.Has a) (hb : d.Has b)
    (xa : x ≠ a) (xb : x ≠ b) (ab : a < b) :
    Near d x a b ↔ 2*x ≤ a+b := by
  obtain ⟨i,rfl⟩ := hx
  obtain ⟨j,rfl⟩ := ha
  obtain ⟨k,rfl⟩ := hb
  have legal := ask_atoms (fun e : i = j => xa (congrArg _ e))
    (fun e : i = k => xb (congrArg _ e)) (fun e : j = k => ab.ne (congrArg _ e))
  have inj := d.verifies.1
  simp only [Near,inj.eq_iff,exists_eq_left,d.verifies.weak legal,mark_atom]
  rw [← dist_sq_le,Real.dist_eq,Real.dist_eq,sq_abs,sq_abs]
  constructor
  · intro h
    by_contra! bad
    nlinarith [mul_pos (sub_pos.mpr ab) (sub_pos.mpr bad)]
  · intro h
    nlinarith [mul_nonneg (sub_nonneg.mpr ab.le) (sub_nonneg.mpr h)]

/-- The anchors are fixed individual labels. -/
def Ready (d : Board) := (∀ c, d.Has (anchor c)) ∧ d.Has (1/2)

theorem retain (h : History d e) (r : Ready d) : Ready e :=
  ⟨fun c => h.retain (r.1 c),h.retain r.2⟩

private theorem place {t : ℝ} (hx : d.Has x) (hz : d.Has z) (o : FiniteSearch.Op)
    (atTarget : t = FiniteSearch.target o x z) :
    ∃ e, History d e ∧ e.Has t := by
  obtain ⟨i,rfl⟩ := hx
  obtain ⟨j,rfl⟩ := hz
  rw [atTarget]
  exact d.realize (.pair o (.leaf i) (.leaf j))

theorem bisect (hx : d.Has x) (hz : d.Has z) (ne : x ≠ z) :
    ∃ e, History d e ∧ Mid e x ((x+z)/2) z := by
  obtain ⟨e,h,m⟩ := place (t := (x+z)/2) hx hz .bisect (by
    rw [FiniteSearch.target,midpoint_eq_smul_add,invOf_eq_inv,smul_eq_mul]; ring)
  exact ⟨e,h,mid_of (h.retain hx) m (h.retain hz) ne rfl⟩

theorem setup (zero : d.Has 0) (one : d.Has 1) :
    ∃ e, History d e ∧ Ready e := by
  obtain ⟨f,h,two⟩ := place (t := (2:ℝ)) zero one .extend (by norm_num [FiniteSearch.target])
  obtain ⟨g,k,three⟩ := place (t := (3:ℝ)) (h.retain one) two .extend (by norm_num [FiniteSearch.target])
  have m := h.thenDo k
  obtain ⟨e,l,half⟩ := place (t := (1/2:ℝ)) (m.retain zero) (m.retain one)
    .bisect (by norm_num [FiniteSearch.target,midpoint_eq_smul_add,invOf_eq_inv])
  refine ⟨e,m.thenDo l,?_,half⟩
  rintro (_|_|_|_)
  · exact l.retain (m.retain zero)
  · exact l.retain (m.retain one)
  · exact l.retain (k.retain two)
  · exact l.retain three

def ends : Bool → ℝ := fun i => if i then 1 else 0

theorem distinct : Function.Injective ends := by
  intro i j
  cases i <;> cases j <;> norm_num [ends]

def seed : Board := ⟨Bool,inferInstance,ofDrawing ends distinct,ends,converse ends distinct⟩

end ReasonComputation
