import ReasonSpace.Consequences.Constructions.Collections
import ReasonSpace.Consequences.Constructions.FiniteSearch
import ReasonSpace.Consequences.Constructions.Dimensions

/-! §§34–36. Start with any completion of the current record.
A requested position can already be occupied. -/
noncomputable section
namespace ReasonSpace.Paper
open FiniteSearch
universe u
variable {I : Type u} [Fintype I] (s : Laws I) {a b t m : I}

abbrev Laws.display : Display.{u} s.model.space :=
  ⟨I,inferInstance,s,s.point,s.model.represents⟩

theorem Laws.recover {z x y : W I} (j : Ask z x y) :
    ∃ (e : Display.{u} s.model.space) (_ : s.display.History e) (i k l : e.labels),
      (s.r z x y ↔ Display.comparePoints e.decisions i k l) ∧
      (s.r z y x ↔ Display.comparePoints e.decisions i l k) :=
  s.display.recover_question j

theorem Laws.place {I : Type} [Fintype I] (s : Laws I) {a b : I} (ab : a ≠ b) (o : Op) :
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
  obtain ⟨next,k,l⟩ := h.create used
  refine Or.inr ⟨next,k,?_⟩
  cases o
  · exact (l.midpoint_test (by simp) (by simp [ab]) (by simp)).mpr rfl
  exact (l.midpoint_test (by simp [ab]) (by simp) (by simp)).mpr ((extend_iff ..).mpr rfl)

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

theorem Laws.third_possible (ab : a ≠ b) :
    (∃ t, s.M (atom a) (atom t) (two t b)) ∨
    ∃ next : Laws (Option I), Extends s next ∧
      next.M (atom (some a)) (atom none) (two none (some b)) := by
  by_cases k : (1/3:ℝ) • ((2:ℝ) • s.point a + s.point b) ∈ Set.range s.point
  · obtain ⟨i,g⟩ := k
    have ne := s.model.represents.1.ne ab
    have ai : a ≠ i := by
      rintro rfl
      apply ne
      calc
        s.point a = (3:ℝ) • s.point a - (2:ℝ) • s.point a := by module
        _ = s.point b := by nth_rw 1 [g]; module
    have ib : i ≠ b := by
      rintro rfl
      apply ne.symm
      calc
        s.point i = (3/2:ℝ) • s.point i - (1/2:ℝ) • s.point i := by module
        _ = s.point a := by nth_rw 1 [g]; module
    exact Or.inl ⟨i,(s.third ai ab ib).1.mpr g⟩
  exact Or.inr (s.model.represents.create_third ab k)

theorem Laws.ruler (ab : a ≠ b) (m : ℤ) (n : ℕ) :
    let start : Display.{u} s.model.space :=
      ⟨I,inferInstance,s,s.atUnit a b,(s.unitDrawing ab).1⟩
    ∃ e, start.History e ∧ e.Has ((share n * m) • s.atUnit a b b) :=
  (Reach.ruler (v := fun _ : Unit => s.atUnit a b b) () m n).history
    _ ⟨a,(s.unitDrawing ab).2.1⟩ (fun _ => ⟨b,rfl⟩)

theorem Laws.recipe {J : Type} [Fintype J] [DecidableEq J] (w : Laws J) (r : Recipe J) :
    let plan := compile r id (fun _ _ i => .done i)
    Good (value w.point r) plan w.point ∧ Steps plan (size r) :=
  ⟨recipe_correct r w.point,recipe_steps r⟩

theorem Laws.make_cross {c : I} (mid : s.M (atom a) (atom b) (atom c)) :
    ∃ next : Laws (Option I), Extends s next ∧ Cross next (some a) (some b) (some c) none := by
  have q := s.domain mid.1.1
  obtain ⟨next,h,t,k⟩ := s.enlarge_frame b a (mt (congrArg atom) q.px)
  exact ⟨next,h,h.mid mid,t,k a c (mt (congrArg atom) q.xy) mid⟩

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
    rw [h.square bc bd cd o u v k,o,square_iff u v k]
    exact g
  obtain ⟨next,w,l⟩ := h.create used
  refine Or.inr ⟨next,w,?_⟩
  have z : System.insert p (p c + p d) (some b) = 0 := o
  apply (l.square (b := some b) (c := some c) (d := some d)
    (by simp [bc]) (by simp [bd]) (by simp [cd]) z u v k).mpr
  change dist (p c + p d) (p c) = 1 ∧ dist (p c + p d) (p d) = 1 ∧
    dist (p b) (p c + p d) = dist (p c) (p d)
  change p b = 0 at o
  rw [o]
  exact (square_iff u v k).mpr rfl

end ReasonSpace.Paper
