import ReasonSpace.Consequences.Constructions.FiniteSearch

/-! Hard instances for finding the closest candidate on a ray.
The distances and ranks are used only in the lower-bound proof. -/
noncomputable section
namespace ReasonComplexity
open ReasonSpace ReasonSpace.Paper

variable {I : Type}
structure Test (I : Type) where
  a : I
  b : I
  c : I
  ab : a ≠ b
  ac : a ≠ c
  bc : b ≠ c
  half : Bool

def first (t : Test I) (x : I → ℝ) :=
  dist (x t.a) (x t.b)

def second (t : Test I) (x : I → ℝ) :=
  if t.half then dist (x t.a) (x t.c) / 2 else dist (x t.a) (x t.c)

def sign (a b : ℝ) : Ordering := if a < b then .lt else if b < a then .gt else .eq

theorem sign_lt {a b : ℝ} : sign a b = .lt ↔ a < b := by
  unfold sign; split_ifs <;> simp_all

theorem sign_gt {a b : ℝ} : sign a b = .gt ↔ b < a := by
  unfold sign; split_ifs <;> simp_all; linarith

def answer (t : Test I) (x : I → ℝ) := sign (first t x) (second t x)

theorem legal [Fintype I] (t : Test I) :
    Ask (atom t.a) (atom t.b) (atom t.c) ∧
    Ask (atom t.a) (atom t.b) (two t.a t.c) :=
  ⟨ask_atoms t.ab t.ac t.bc,(midpoint_questions t.ab t.ac t.bc).2⟩

/-- The distances are those in the representation theorem, including
the comparison against the Collection of subject and second alternative. -/
theorem reads [Fintype I] {s : Laws I} {x : I → ℝ} (h : RepresentsAll x s)
    (t : Test I) :
    s.r (atom t.a) (atom t.b) (if t.half then two t.a t.c else atom t.c) ↔
      first t x ≤ second t x := by
  unfold first second
  split
  · rw [h.weak (legal t).2,two,mark_pair,mark_atom,mark_atom,mark_atom]
    have e := mid_dist (x t.c) (x t.a) (x t.a)
    rw [midpoint_self,midpoint_comm,dist_comm,dist_comm (x t.c)] at e
    rw [e]
  · rw [h.weak (legal t).1,mark_atom,mark_atom,mark_atom]

structure Spaced (o : I) (x : I → ℝ) : Prop where
  zero : x o = 0
  pos : ∀ i, i ≠ o → 0 < x i
  inj : Function.Injective x
  gap : ∀ i j, x i < x j → 4*x i ≤ x j

variable {o : I} {x y : I → ℝ}
theorem Spaced.nn (h : Spaced o x) (i : I) : 0 ≤ x i := by
  by_cases eq : i = o
  · rw [eq,h.zero]
  · exact (h.pos i eq).le

/-- If the second alternative is the largest of the three, the first
always wins, even against the half-distance test. -/
theorem right_large (t : Test I) (h : Spaced o x)
    (a : x t.a < x t.c) (b : x t.b < x t.c) : answer t x = .lt := by
  rw [answer,sign_lt,first,second,Real.dist_eq,Real.dist_eq,
    abs_of_nonpos (sub_nonpos.mpr a.le)]
  split <;> rw [abs_lt] <;> constructor <;>
    linarith [h.gap _ _ a,h.gap _ _ b,h.nn t.a,h.nn t.b]

theorem left_large (t : Test I) (h : Spaced o x)
    (a : x t.a < x t.b) (c : x t.c < x t.b) : answer t x = .gt := by
  rw [answer,sign_gt,first,second,Real.dist_eq,Real.dist_eq,
    abs_of_nonpos (sub_nonpos.mpr a.le)]
  split
  · rw [div_lt_iff₀ (by norm_num : (0:ℝ) < 2),abs_lt]
    constructor <;> linarith [h.gap _ _ a,h.gap _ _ c,h.nn t.a,h.nn t.c]
  · rw [abs_lt]
    constructor <;> linarith [h.gap _ _ a,h.gap _ _ c,h.nn t.a,h.nn t.c]

theorem subject_large (t : Test I) (h : Spaced o x)
    (b : x t.b < x t.a) (c : x t.c < x t.a) :
    answer t x = if t.half then .gt else sign (x t.c) (x t.b) := by
  rw [answer,first,second,Real.dist_eq,Real.dist_eq,
    abs_of_nonneg (sub_nonneg.mpr b.le),abs_of_nonneg (sub_nonneg.mpr c.le)]
  split
  · rw [sign_gt]
    linarith [h.gap _ _ b,h.nn t.b,h.nn t.c]
  · rcases (h.inj.ne t.bc).lt_or_gt with l|l
    · rw [sign_gt.mpr l,sign_gt]; linarith
    · rw [sign_lt.mpr l,sign_lt]; linarith

/-- S occupies the closest positions. The positions outside S are fixed. -/
structure Low (o : I) (s : Finset I) (x : I → ℝ) : Prop extends Spaced o x where
  out : o ∉ s
  below : ∀ i ∈ s, ∀ j ∉ s, j ≠ o → x i < x j

variable [DecidableEq I] {s : Finset I}

def edge (o : I) (t : Test I) : I × I :=
  if t.b = o then (t.a,t.c) else if t.c = o then (t.a,t.b) else (t.b,t.c)

theorem edge_invariance (t : Test I) (l : Low o s x) (r : Low o s y)
    (fixed : ∀ i ∉ s, x i = y i)
    (miss : ¬ ((edge o t).1 ∈ s ∧ (edge o t).2 ∈ s)) :
    answer t x = answer t y := by
  have notO {i} (h : i ∈ s) : i ≠ o := fun g => l.out (g ▸ h)
  have bc : ¬ (t.b ∈ s ∧ t.c ∈ s) := by
    rintro ⟨b,c⟩
    exact miss (by simp [edge,notO b,notO c,b,c])
  have transfer (i j) (m : ¬ (i ∈ s ∧ j ∈ s)) : x i < x j ↔ y i < y j := by
    by_cases a : i ∈ s
    · have b := fun h => m ⟨a,h⟩
      by_cases e : j = o
      · rw [e,l.zero,r.zero]; exact iff_of_false (l.nn _).not_gt (r.nn _).not_gt
      exact iff_of_true (l.below i a j b e) (r.below i a j b e)
    by_cases b : j ∈ s
    · by_cases e : i = o
      · rw [e,l.zero,r.zero]; exact iff_of_true (l.pos _ (notO b)) (r.pos _ (notO b))
      exact iff_of_false (l.below j b i a e).not_gt (r.below j b i a e).not_gt
    rw [fixed i a,fixed j b]
  by_cases ab : t.a ∈ s ∧ t.b ∈ s
  · have co : t.c ≠ o := fun e => miss (by simp [edge,notO ab.2,e,ab.1,ab.2])
    have cu : t.c ∉ s := fun m => bc ⟨ab.2,m⟩
    exact (right_large t l.toSpaced (l.below _ ab.1 _ cu co) (l.below _ ab.2 _ cu co)).trans
      (right_large t r.toSpaced (r.below _ ab.1 _ cu co) (r.below _ ab.2 _ cu co)).symm
  by_cases ac : t.a ∈ s ∧ t.c ∈ s
  · have bo : t.b ≠ o := fun e => miss (by simp [edge,e,ac.1,ac.2])
    have bu : t.b ∉ s := fun m => bc ⟨m,ac.2⟩
    exact (left_large t l.toSpaced (l.below _ ac.1 _ bu bo) (l.below _ ac.2 _ bu bo)).trans
      (left_large t r.toSpaced (r.below _ ac.1 _ bu bo) (r.below _ ac.2 _ bu bo)).symm
  have g := transfer _ _ ab
  have h := transfer _ _ ac
  have k := transfer _ _ bc
  have g' := transfer t.b t.a (by simpa [and_comm] using ab)
  have h' := transfer t.c t.a (by simpa [and_comm] using ac)
  have k' := transfer t.c t.b (by simpa [and_comm] using bc)
  rcases (l.inj.ne t.ab).lt_or_gt with u|u
  · rcases (l.inj.ne t.bc).lt_or_gt with v|v
    · rw [right_large t l.toSpaced (u.trans v) v,right_large t r.toSpaced (h.mp (u.trans v)) (k.mp v)]
    · rw [left_large t l.toSpaced u v,left_large t r.toSpaced (g.mp u) (k'.mp v)]
  · rcases (l.inj.ne t.ac).lt_or_gt with v|v
    · rw [right_large t l.toSpaced v (u.trans v),right_large t r.toSpaced (h.mp v) (k.mp (u.trans v))]
    · rw [subject_large t l.toSpaced u v,subject_large t r.toSpaced (g'.mp u) (h'.mp v)]
      simp only [sign,k,k']

end ReasonComplexity
