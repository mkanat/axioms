import ReasonProblem.FiniteRecord.Box

/-! Isolating a solution inside a nonempty convex family.
All additional constraints serve the proof only. They are not
new questions available to the Observer. -/
namespace ReasonProblem.FiniteRecord
open Classical
noncomputable section
variable {I : Type} [Fintype I]

def Allowed (fs : List (Form I)) (G : Sq I) :=
  G.PosSemidef ∧ ∀ f ∈ fs, 0 ≤ f.val G

def Fixes (fs : List (Form I)) (G : Sq I) :=
  Allowed fs G ∧ ∀ H, Allowed fs H → H = G

def mix (G H : Sq I) (t : ℝ) := (1-t) • G + t • H

omit [Fintype I] in
theorem mix_entry (G H : Sq I) (t : ℝ) (i j : I) :
    mix G H t i j = (1-t)*G i j + t*H i j := rfl

theorem Form.mix_val (f : Form I) (G H : Sq I) (t : ℝ) :
    f.val (mix G H t) = (1-t)*f.val G + t*f.val H := by
  simp only [val,mix_entry,mul_add,Finset.sum_add_distrib,Finset.mul_sum]
  simp_rw [mul_left_comm (↑(f.w _) : ℝ) (1-t),mul_left_comm (↑(f.w _) : ℝ) t]
  ring

variable {fs : List (Form I)} {G H : Sq I} {t : ℝ}

theorem Allowed.mix (a : Allowed fs G) (b : Allowed fs H) (lo : 0 ≤ t) (hi : t ≤ 1) :
    Allowed fs (mix G H t) := by
  have p := sub_nonneg.mpr hi
  refine ⟨(a.1.smul p).add (b.1.smul lo),fun f e => ?_⟩
  rw [Form.mix_val]
  exact add_nonneg (mul_nonneg p (a.2 _ e)) (mul_nonneg lo (b.2 _ e))

def equalTo (i : I × I) (r : ℚ) : Form I :=
  ⟨-r,fun j => if j = i then 1 else 0⟩

@[simp] theorem equalTo_val (i : I × I) (r : ℚ) (G : Sq I) :
    (equalTo i r).val G = -(r:ℝ) + G i.1 i.2 := by
  simp [equalTo,Form.val,apply_ite (fun q : ℚ => (q:ℝ)),ite_mul]

theorem restrict_entry (a : Allowed fs G) (b : Allowed fs H) (i : I × I)
    (e : G i.1 i.2 < H i.1 i.2) :
    ∃ gs J, Allowed gs J ∧ ∀ M, Allowed gs M → Allowed fs M ∧ M i.1 i.2 = J i.1 i.2 := by
  obtain ⟨r,l,u⟩ := exists_rat_btwn e
  let t : ℝ := (r-G i.1 i.2)/(H i.1 i.2-G i.1 i.2)
  have d := sub_pos.mpr e
  have p : 0 ≤ t := div_nonneg (sub_nonneg.mpr l.le) d.le
  have q : t ≤ 1 := (div_le_one d).mpr (by linarith)
  have j : mix G H t i.1 i.2 = r := by
    rw [mix_entry]
    unfold t
    field_simp
    ring
  let f := equalTo i r
  let gs := f :: f.neg :: fs
  have test (M : Sq I) : Allowed gs M ↔ Allowed fs M ∧ M i.1 i.2 = r := by
    simp only [gs,Allowed,List.forall_mem_cons,f,Form.val_neg,equalTo_val]
    constructor
    · rintro ⟨h,s,k,tr⟩
      exact ⟨⟨h,tr⟩,by linarith⟩
    rintro ⟨⟨h,tr⟩,z⟩
    exact ⟨h,by linarith,by linarith,tr⟩
  refine ⟨gs,mix G H t,(test _).mpr ⟨a.mix b p q,j⟩,fun M m => ?_⟩
  exact ⟨((test M).mp m).1,((test M).mp m).2.trans j.symm⟩

theorem one_entry (a : Allowed fs G) (i : I × I) :
    ∃ gs J, Allowed gs J ∧ ∀ M, Allowed gs M → Allowed fs M ∧ M i.1 i.2 = J i.1 i.2 := by
  by_cases v : ∀ M, Allowed fs M → M i.1 i.2 = G i.1 i.2
  · exact ⟨fs,G,a,fun M m => ⟨m,v M m⟩⟩
  push Not at v
  obtain ⟨M,m,h⟩ := v
  rcases h.lt_or_gt with l|l
  · exact restrict_entry m a i l
  exact restrict_entry a m i l

theorem on_entries (a : Allowed fs G) (s : Finset (I × I)) :
    ∃ gs J, Allowed gs J ∧ ∀ M, Allowed gs M →
      Allowed fs M ∧ ∀ i ∈ s, M i.1 i.2 = J i.1 i.2 := by
  induction s using Finset.induction_on with
  | empty => exact ⟨fs,G,a,fun M m => ⟨m,by simp⟩⟩
  | insert i s _ ih =>
    obtain ⟨gs,J,b,o⟩ := ih
    obtain ⟨hs,K,c,z⟩ := one_entry b i
    refine ⟨hs,K,c,fun M m => ⟨(o M (z M m).1).1,fun j y => ?_⟩⟩
    rcases Finset.mem_insert.mp y with rfl|e
    · exact (z M m).2
    exact ((o M (z M m).1).2 j e).trans ((o K (z K c).1).2 j e).symm

theorem isolate (a : Allowed fs G) : ∃ gs J, Allowed fs J ∧ Fixes gs J := by
  obtain ⟨gs,J,b,o⟩ := on_entries a Finset.univ
  refine ⟨gs,J,(o _ b).1,b,fun M m => ?_⟩
  ext i j
  exact (o M m).2 (i,j) (Finset.mem_univ _)

end
end ReasonProblem.FiniteRecord
