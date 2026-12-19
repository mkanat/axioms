import ReasonSpace.Foundations.Formation
import ReasonSpace.Consequences.Constructions.Recipes

/-! §§34 and 36. A construction can use a smaller family of questions
while each extension preserves the full system of answers. -/
noncomputable section
namespace ReasonSpace.Paper
universe u
variable {I : Type u} [Fintype I] {s : Laws I}
  {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  {p : I → V} {a t b m : I}

namespace Display

/-- Replace a finite Collection by the actual point at its mark. If a label
already occupies that mark use it. All History steps use individual M. -/
theorem realize_mark {x : W I} (h : Valid x) (p : I → V) (d : Display.{u} V)
    (available : ∀ i, d.Has (p i)) :
    ∃ e : Display.{u} V, History d e ∧ e.Has (mark p x) := by
  suffices ∃ r : FiniteSearch.Recipe d.labels, FiniteSearch.value d.drawing r = mark p x by
    obtain ⟨r,e⟩ := this
    rw [← e]
    exact d.realize r
  have f := formed_iff.mpr h
  clear h
  induction f with
  | single i =>
    obtain ⟨j,e⟩ := available i
    exact ⟨.leaf j,by rw [mark_atom]; exact e⟩
  | group _ _ _ left right =>
    obtain ⟨a,ea⟩ := left
    obtain ⟨b,eb⟩ := right
    exact ⟨.pair .bisect a b,by rw [mark_pair,← ea,← eb]; rfl⟩

open scoped Classical in
/-- If two marks coincide we can settle their comparison by identity.
Only in the remaining case does the Observer ask a Similarity question. -/
def comparePoints (s : Laws I) (i j k : I) :=
  if i = j ∨ j = k then True else if i = k then False else s.r (atom i) (atom j) (atom k)

open scoped Classical in
theorem compare_correct (r : RepresentsAll p s) (i j k : I) :
    comparePoints s i j k ↔ dist (p i) (p j) ≤ dist (p i) (p k) := by
  unfold comparePoints
  split
  · rename_i h
    rcases h with rfl|rfl <;> simp [dist_nonneg]
  rename_i h
  have ij : i ≠ j := fun e => h (.inl e)
  have jk : j ≠ k := fun e => h (.inr e)
  split
  · rename_i ik
    subst k
    simp [r.1.ne ij]
  rename_i ik
  rw [r.weak (ask_atoms ij ik jk)]
  simp

/-- Simulate both answer bits of any permissible question, using only
individuals for the final comparison. The proof is for a fixed completion. -/
theorem recover_question (d : Display.{u} V) {u x y : W d.labels} (q : Ask u x y) :
    ∃ (e : Display.{u} V) (_ : History d e) (i j k : e.labels),
      (d.decisions.r u x y ↔ comparePoints e.decisions i j k) ∧
      (d.decisions.r u y x ↔ comparePoints e.decisions i k j) := by
  obtain ⟨f,h,w⟩ := realize_mark q.subject d.drawing d (fun i => ⟨i,rfl⟩)
  obtain ⟨g,l,v⟩ := realize_mark q.first d.drawing f (fun i => h.retain ⟨i,rfl⟩)
  obtain ⟨e,m,k,c⟩ := realize_mark q.second d.drawing g (fun i => l.retain (h.retain ⟨i,rfl⟩))
  obtain ⟨i,a⟩ := m.retain (l.retain w)
  obtain ⟨j,b⟩ := m.retain v
  refine ⟨e,h.thenDo (l.thenDo m),i,j,k,?_⟩
  rw [d.verifies.weak q,d.verifies.weak q.rev,compare_correct e.verifies,
    compare_correct e.verifies,a,b,c]
  simp

end Display

/-- The only Collection in a paper §12 question is (a,b) at subject a. -/
def Laws.halfTie (s : Laws I) (a t b : I) :=
  s.tie (atom a) (atom t) (two a b)

theorem half_dist (r : RepresentsAll p s) (at' : a ≠ t) (ab : a ≠ b) (tb : t ≠ b) :
    s.halfTie a t b ↔ dist (p a) (p t) = dist (p a) (p b) / 2 := by
  rw [Laws.halfTie,r.tie (midpoint_questions at' ab tb).2,two,mark_pair,mark_atom,mark_atom,mark_atom]
  have e := mid_dist (p b) (p a) (p a)
  rw [midpoint_self,midpoint_comm,dist_comm,dist_comm (p b)] at e
  rw [e]

/-- U = (T,A), L = (A,B). The two direct comparisons say UT = TL and
UL = TA = 2 UT. Thus T is the midpoint of U and L. -/
theorem third_geometry (A T B : V) :
    (dist T A = dist T B / 2 ∧ dist T (midpoint ℝ T A) = dist T (midpoint ℝ A B)) ↔
    T = (1/3:ℝ) • ((2:ℝ) • A + B) := by
  have u : dist (midpoint ℝ T A) T = dist T A / 2 := by
    simpa only [midpoint_self,midpoint_comm T A,dist_comm A T] using mid_dist A T T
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
    refine ⟨atom_valid _,two_valid ..,two_valid ..,apart _ at'.symm (two_pos' ..),
      apart _ tb (two_pos' ..),?_,t,a,b,pos_atom _,two_pos' ..,two_pos' ..,at'.symm,tb,ab⟩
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
  have u := mid_dist (p a) (p t) (p t)
  rw [midpoint_self,midpoint_comm,dist_comm,dist_comm (p a)] at u
  rw [u]
  exact and_congr Iff.rfl eq_comm

end ReasonSpace.Paper
