import ReasonSpace.Grid

/-! A recipe is realized by a finite history. Each step has a new label,
a completion extending every old answer, and the two legal decisions.
The sets and drawings in this file are certificates for that assertion. -/
noncomputable section
namespace ReasonSpace.Paper
universe u
variable {I : Type u}

/-- Formation with *distinct* children. Equal subtrees can be discarded. -/
inductive Formed : W I → Prop
  | single (i : I) : Formed (atom i)
  | group {x y : W I} : Formed x → Formed y → x ≠ y → Formed (pair x y)

theorem formed_iff [Fintype I] {x : W I} : Formed x ↔ Valid x := by
  constructor
  · intro g
    induction g with
    | single i => exact atom_valid i
    | group _ _ _ a b => exact a.pairing b
  intro h
  obtain ⟨t,rfl⟩ := h.finite
  clear h
  induction t with
  | point i => exact Formed.single i
  | joint a b g k =>
    change Formed (pair (weights a) (weights b))
    by_cases eq : weights a = weights b
    · rwa [eq,pair_self]
    exact .group g k eq

variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
structure Display (V : Type*) [NormedAddCommGroup V] [InnerProductSpace ℝ V] where
  labels : Type u
  finite : Fintype labels
  decisions : @Laws labels finite
  drawing : labels → V
  verifies : @RepresentsAll labels V finite _ _ drawing decisions

attribute [instance] Display.finite
namespace Display
variable {d f g : Display.{u} V}

def Has (d : Display.{u} V) (x : V) := x ∈ Set.range d.drawing

/-- At each addition choose which role the new label fills. -/
inductive History (d : Display.{u} V) : Display.{u} V → Prop
  | start : History d d
  | step {f : Display.{u} V} (h : History d f)
      {next : Laws (Option f.labels)} {x : V}
      (ok : Extends f.decisions next)
      (h' : RepresentsAll (System.insert f.drawing x) next)
      (i j : f.labels) (test :
        next.M (atom (some i)) (atom none) (atom (some j)) ∨
        next.M (atom (some i)) (atom (some j)) (atom none)) :
      History d ⟨_,inferInstance,next,_,h'⟩

theorem History.thenDo (h : History d f) (k : History f g) : History d g := by
  induction k with
  | start => exact h
  | step _ ok u i j test ih => exact ih.step ok u i j test

theorem History.retain (h : History d f) {x : V} (a : d.Has x) : f.Has x := by
  induction h with
  | start => exact a
  | step _ _ _ _ _ _ ih =>
    obtain ⟨i,e⟩ := ih
    exact ⟨some i,e⟩

theorem place {x y t : V} (a : d.Has x) (b : d.Has y)
    (e : t = midpoint ℝ x y ∨ t = (2:ℝ) • y - x) :
    ∃ f : Display.{u} V, History d f ∧ f.Has t := by
  by_cases used : d.Has t
  · exact ⟨d,.start,used⟩
  obtain ⟨i,rfl⟩ := a
  obtain ⟨j,rfl⟩ := b
  obtain ⟨next,k,h⟩ := d.verifies.create (v := t) used
  have ne : i ≠ j := by
    rintro rfl
    apply used
    refine ⟨i,?_⟩
    rcases e with rfl|rfl
    · rw [midpoint_self]
    module
  refine ⟨_,History.start.step k h i j ?_,none,rfl⟩
  rw [h.midpoint_test (by simp) (by simp [ne]) (by simp),
      h.midpoint_test (by simp [ne]) (by simp) (by simp)]
  simp only [System.insert,extend_iff (d.drawing i) (d.drawing j)]
  exact e

end Display

open Display
variable {D : Type*} {v : D → V}

theorem Reach.history {t : V} (h : Reach v t) (d : Display.{u} V)
    (o : d.Has 0) (ends : ∀ i, d.Has (v i)) :
    ∃ f : Display.{u} V, History d f ∧ f.Has t := by
  induction h generalizing d with
  | origin => exact ⟨d,.start,o⟩
  | unit i => exact ⟨d,.start,ends i⟩
  | mean _ _ ih ik =>
    obtain ⟨f,g,a⟩ := ih d o ends
    obtain ⟨j,k,b⟩ := ik f (g.retain o) (fun i => g.retain (ends i))
    obtain ⟨l,m,c⟩ := place (k.retain a) b (.inl rfl)
    exact ⟨l,g.thenDo (k.thenDo m),c⟩
  | extend _ _ ih ik =>
    obtain ⟨f,g,a⟩ := ih d o ends
    obtain ⟨j,k,b⟩ := ik f (g.retain o) (fun i => g.retain (ends i))
    obtain ⟨l,m,c⟩ := place (k.retain a) b (.inr rfl)
    exact ⟨l,g.thenDo (k.thenDo m),c⟩

theorem grid_history [Fintype D] (d : Display.{u} V) (o : d.Has 0) (ends : ∀ i, d.Has (v i))
    (h : Orthonormal ℝ v) (r : D → ℝ) {ε : ℝ} (pos : 0 < ε) :
    ∃ f : Display.{u} V, History d f ∧ ∃ i, dist (grid v r) (f.drawing i) < ε := by
  obtain ⟨t,g,k⟩ := precision h r pos
  obtain ⟨f,a,i,rfl⟩ := g.history d o ends
  exact ⟨f,a,i,k⟩

end ReasonSpace.Paper
