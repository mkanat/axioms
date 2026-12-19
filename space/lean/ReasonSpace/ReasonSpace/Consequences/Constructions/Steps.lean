import ReasonSpace.Consequences.Constructions.Collections
import ReasonSpace.Consequences.Constructions.FiniteSearch
import ReasonSpace.Consequences.Constructions.Dimensions

/-! §§34–36. Start with any completion of the current record.
A requested position can already be occupied. -/
noncomputable section
namespace ReasonSpace.Paper
open FiniteSearch
universe u

section Thirds
variable {I : Type u} [Fintype I] {s : Laws I}
  {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  {p : I → V} {a t b m : I}

/-- At subject `a`, `t` ties the Collection of `a` and `b`: the second midpoint
question of §12. -/
def Laws.halfTie (s : Laws I) (a t b : I) :=
  s.tie (atom a) (atom t) (two a b)

/-- In a represented system, `halfTie a t b` says `t` lies at half the distance of `b` from `a`. -/
theorem half_dist (r : RepresentsAll p s) (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    s.halfTie a t b ↔ dist (p a) (p t) = dist (p a) (p b) / 2 := by
  rw [Laws.halfTie,r.tie (midpoint_questions at' ab tb).2,two,mark_pair,mark_atom,mark_atom,
      mark_atom]
  rw [dist_left_mid]

/-- U = (T,A), L = (A,B). The two direct comparisons say UT = TL and
UL = TA = 2 UT. Thus T is the midpoint of U and L. -/
theorem third_geometry (A T B : V) :
    (dist T A = dist T B / 2 ∧ dist T (midpoint ℝ T A) = dist T (midpoint ℝ A B)) ↔
    T = (1/3:ℝ) • ((2:ℝ) • A + B) := by
  have u : dist (midpoint ℝ T A) T = dist T A / 2 := dist_mid_left T A
  have v : dist (midpoint ℝ T A) (midpoint ℝ A B) = dist T B / 2 := by
    rw [midpoint_comm A B,mid_dist]
  have affine : T = midpoint ℝ (midpoint ℝ T A) (midpoint ℝ A B) ↔
      T = (1/3:ℝ) • ((2:ℝ) • A + B) := by
    simp only [midpoint_eq_smul_add,invOf_eq_inv]
    constructor
    · intro h
      calc
        T = (4/3:ℝ) • T - (1/3:ℝ) • T := by module
        _ = _ := by nth_rw 1 [h]; module
    · rintro rfl; module
  rw [← affine,← midpoint_iff,u,v,dist_comm T (midpoint ℝ T A),u]
  constructor <;> rintro ⟨h,k⟩ <;> constructor <;> linarith

/-- Exact thirds with T as the subject of both questions. No helper, no
nested participant. The representatives for the second question are T,A,B. -/
theorem shallow_third (r : RepresentsAll p s) (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    (s.halfTie t a b ∧ s.tie (atom t) (two t a) (two a b)) ↔
    p t = (1/3:ℝ) • ((2:ℝ) • p a + p b) := by
  have legal : Ask (atom t) (two t a) (two a b) := by
    refine ⟨atom_valid _,two_valid ..,two_valid ..,apart _ at'.symm (two_right_pos ..),
      apart _ tb (two_right_pos ..),?_,t,a,b,pos_atom _,two_right_pos ..,two_right_pos ..,
      at'.symm,tb,ab⟩
    unfold two
    rw [pair_comm (atom t)]
    exact two_apart at'.symm tb _
  rw [half_dist r at'.symm tb ab,r.tie legal,← third_geometry]
  simp only [two,mark_pair,mark_atom]

/-- With an individual at the midpoint of A and B, both tests are of the single
paper §12 form. A direct third can be tested or requested. -/
theorem narrow_third (r : RepresentsAll p s) (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b)
    (am : a ≠ m) (mb : m ≠ b) (tm : t ≠ m) (mid : s.M (atom a) (atom m) (atom b)) :
    (s.halfTie t a b ∧ s.halfTie t m a) ↔ p t = (1/3:ℝ) • ((2:ℝ) • p a + p b) := by
  rw [r.midpoint_test am ab mb] at mid
  rw [half_dist r at'.symm tb ab,half_dist r tm at'.symm am.symm,mid,← third_geometry]
  rw [dist_left_mid]
  exact and_congr Iff.rfl eq_comm

end Thirds
variable {I : Type u} [Fintype I] (s : Laws I) {a b t m : I}

/-- §34. Both answers to a permissible question are recovered by comparing three individual labels
after a finite history. -/
theorem Laws.recover {z x y : W I} (j : Ask z x y) :
    ∃ (e : Display.{u} s.model.space) (_ : s.display.History e) (i k l : e.labels),
      (s.r z x y ↔ Display.comparePoints e.decisions i k l) ∧
      (s.r z y x ↔ Display.comparePoints e.decisions i l k) :=
  s.display.recover_question j

/-- The target of bisection or extension of two distinct labels is an existing label with both
decisions, or a fresh label with the requested decisions. -/
theorem Laws.place {a b : I} (ab : a ≠ b) (o : Op) :
    (∃ t, match o with
      | .bisect => s.M (atom a) (atom t) (atom b)
      | .extend => s.M (atom a) (atom b) (atom t)) ∨
    ∃ next : Laws (Option I), Extends s next ∧ Request o a b next := by
  have h := s.model.represents
  let x := target o (s.point a) (s.point b)
  by_cases used : x ∈ Set.range s.point
  · obtain ⟨i,g⟩ := used
    have e := endpoints h o a b ab
    have ai : a ≠ i := fun w => e.1 ((congrArg s.point w).trans g)
    have bi : b ≠ i := fun w => e.2 ((congrArg s.point w).trans g)
    refine Or.inl ⟨i,?_⟩
    cases o
    · exact (h.midpoint_test ai ab bi.symm).mpr g
    exact (h.midpoint_test ab ai bi).mpr ((extend_iff ..).mpr g)
  obtain ⟨next,k,_,l⟩ := h.request o ab used
  exact Or.inr ⟨next,k,l⟩

/-- The decision that `t` is the midpoint of `a` and the Collection of `t` and `b` places `t` one
third of the way from `a` to `b`. It is equivalent to `halfTie t a b` with one tie at `t`, and,
given a midpoint label `m` of `a` and `b`, to two half-distance ties. -/
theorem Laws.third (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    (s.M (atom a) (atom t) (two t b) ↔
      s.point t = (1/3:ℝ) • ((2:ℝ) • s.point a + s.point b)) ∧
    (s.M (atom a) (atom t) (two t b) ↔
      s.halfTie t a b ∧ s.tie (atom t) (two t a) (two a b)) ∧
    (∀ m, a ≠ m → m ≠ b → t ≠ m → s.M (atom a) (atom m) (atom b) →
      (s.M (atom a) (atom t) (two t b) ↔ s.halfTie t a b ∧ s.halfTie t m a)) := by
  have h := s.model.represents
  have g := h.third at' ab tb
  exact ⟨g,g.trans (shallow_third h at' ab tb).symm,
    fun _ am mb tm mid => g.trans (narrow_third h at' ab tb am mb tm mid).symm⟩

/-- The two ties hold exactly when the label lies one third of the way from
A to B in the model. Participation rules out either endpoint as a witness.
Uniqueness and creation are `Laws.third_possible`. -/
theorem Laws.third_position (ab : a ≠ b) :
    s.M (atom a) (atom t) (two t b) ↔
      s.point t = (1/3:ℝ) • ((2:ℝ) • s.point a + s.point b) := by
  constructor
  · intro m
    have h := s.domain m.1.1
    have at' : a ≠ t := mt (congrArg atom) h.px.symm
    have tb : t ≠ b := fun e => h.py (by rw [two,e,pair_self])
    exact (s.third at' ab tb).1.mp m
  intro eq
  let f : Fraction := ⟨1,3,by decide,by decide,by decide⟩
  have pos : s.point t = f.location (s.point a) (s.point b) := by
    rw [eq]
    norm_num [Fraction.location,f]
    module
  have ne := f.distinct (s.model.represents.1.ne ab)
  rw [← pos] at ne
  exact (s.third (mt (congrArg s.point) ne.1) ab (mt (congrArg s.point) ne.2)).1.mpr eq

/-- Reuse the unique existing third, or add one fresh label preserving all old answers. -/
theorem Laws.third_possible (ab : a ≠ b) :
    (∃! t, s.M (atom a) (atom t) (two t b)) ∨
    ∃ next : Laws (Option I), Extends s next ∧
      next.M (atom (some a)) (atom none) (two none (some b)) := by
  by_cases k : (1/3:ℝ) • ((2:ℝ) • s.point a + s.point b) ∈ Set.range s.point
  · obtain ⟨i,g⟩ := k
    exact Or.inl ⟨i,(s.third_position ab).mpr g,fun j m =>
      s.model.represents.1 (((s.third_position ab).mp m).trans g.symm)⟩
  exact Or.inr (s.model.represents.create_third ab k)

/-- A finite history realizes every point `m / 2 ^ n` on the ruler from `a` to `b`. -/
theorem Laws.ruler (ab : a ≠ b) (m : ℤ) (n : ℕ) :
    ∃ e, (s.unitDisplay ab).History e ∧ e.Has ((share n * m) • s.atUnit a b b) :=
  (Reach.ruler (v := fun _ : Unit => s.atUnit a b b) () m n).history
    _ ⟨a,(s.unitDrawing ab).2.1⟩ (fun _ => ⟨b,rfl⟩)

/-- The plan for each recipe reaches its value on every consistent branch in `size r` steps. -/
theorem Laws.recipe {J : Type*} [Fintype J] [DecidableEq J] (w : Laws J) (r : Recipe J) :
    Good (value w.point r) (program r) w.point ∧ Steps (program r) (size r) :=
  ⟨recipe_correct r w.point,recipe_steps r⟩

/-- When `b` is the midpoint of `a` and `c`, an extension adds a fresh label completing a cross. -/
theorem Laws.make_cross {c : I} (mid : s.M (atom a) (atom b) (atom c)) :
    ∃ next : Laws (Option I), Extends s next ∧ Cross next (some a) (some b) (some c) none := by
  have q := s.domain mid.1.1
  obtain ⟨next,h,t,k⟩ := s.enlarge_frame b a (mt (congrArg atom) q.px)
  exact ⟨next,h,h.mid mid,t,k a c (mt (congrArg atom) q.xy) mid⟩

/-- The fourth corner of the square on `b`, `c` and `d` is a unique existing label, or an extension
adds it as a fresh label. -/
theorem Cross.complete {s : Laws I} {c d : I} (f : Cross s a b c d) :
    (∃! r, s.M (atom c) (two b r) (atom d)) ∨
    ∃ next : Laws (Option I), Extends s next ∧
      next.M (atom (some c)) (two (some b) none) (atom (some d)) := by
  obtain ⟨bc,bd,cd⟩ := f.arms
  obtain ⟨h,o,_,u,v,k⟩ := f.coordinates
  let p := s.atUnit b c
  by_cases used : p c + p d ∈ Set.range p
  · obtain ⟨r,g⟩ := used
    refine Or.inl ⟨r,?_,fun i m => h.1 ((f.corner m).trans g.symm)⟩
    dsimp only
    rw [h.square o u v k,o,square_iff u v k]
    exact g
  obtain ⟨next,w,l⟩ := h.create used
  refine Or.inr ⟨next,w,?_⟩
  have z : System.insert p (p c + p d) (some b) = 0 := o
  apply (l.square (b := some b) (c := some c) (d := some d) z u v k).mpr
  change dist (p c + p d) (p c) = 1 ∧ dist (p c + p d) (p d) = 1 ∧
    dist (p b) (p c + p d) = dist (p c) (p d)
  change p b = 0 at o
  rw [o]
  exact (square_iff u v k).mpr rfl

end ReasonSpace.Paper
