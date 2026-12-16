import ReasonProblem.Storage.Inscription

/-! Compare any two inscriptions by a single lawful Similarity question.
The representation occurs only in the proof about the answer. -/
namespace ReasonProblem.Inscription
open ReasonSpace ReasonSpace.Paper Numerals
variable {I : Type} [Fintype I] {a b c : I} {V : Type}
    [NormedAddCommGroup V] [InnerProductSpace ℝ V]

omit [Fintype I] in
theorem small (ab : a ≠ b) (w : List Bool) :
    0 < weights (spell a b w) b ∧ weights (spell a b w) b ≤ 1 :=
  ⟨(inside ab w).1,(inside ab w).2.le⟩

theorem length_of_inscription (p : I → V) (ab : a ≠ b) (w : List Bool) :
    dist (mark p (weights (spell a b w))) (p a) = share a b w * dist (p b) (p a) := by
  have key : mark p (weights (spell a b w)) - p a = share a b w • (p b - p a) := by
    induction w with
    | nil =>
      change mark p (pair (atom a) (atom b)) - p a = _
      rw [mark_pair,mark_atom,mark_atom,middle ab,midpoint_eq_smul_add,invOf_eq_inv]
      module
    | cons i w h =>
      have e : mark p (weights (spell a b w)) = share a b w • (p b - p a) + p a :=
        sub_eq_iff_eq_add.mp h
      change mark p (pair (atom (if i then b else a)) (weights (spell a b w))) - p a = _
      rw [mark_pair,mark_atom,e,midpoint_eq_smul_add]
      cases i
      · rw [low ab]
        change (2:ℝ)⁻¹ • (p a + _) - p a = _
        module
      · rw [high]
        change (2:ℝ)⁻¹ • (p b + _) - p a = _
        module
  rw [dist_eq_norm,dist_eq_norm,key,norm_smul,Real.norm_eq_abs,abs_of_pos (inside ab w).1]

def Permitted (a b c : I) (u v : W I) :=
  Formed (subject a b c v) ∧ Formed (first a b c u v) ∧ Formed (second a b c) ∧
    Ask (subject a b c v) (first a b c u v) (second a b c)

theorem permitted (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (x y : List Bool) :
    Permitted a b c (weights (spell a b x)) (weights (spell a b y)) := by
  have l := formed_of_legal (legal ab x)
  have r := formed_of_legal (legal ab y)
  obtain ⟨p,u,v⟩ := make_formed ab ac bc l r (small ab x) (small ab y)
  exact ⟨p,u,v,ask_formed ab ac bc l r (small ab x) (small ab y) (outside ac bc y)⟩

def Left (s : Laws I) (a b c : I) (u v : W I) :=
  s.r (subject a b c v) (first a b c u v) (second a b c)

def Right (s : Laws I) (a b c : I) (u v : W I) :=
  s.r (subject a b c v) (second a b c) (first a b c u v)

theorem compare (s : Laws I) (ab : a ≠ b) (ac : a ≠ c) (bc : b ≠ c) (x y : List Bool) :
    let u := weights (spell a b x)
    let v := weights (spell a b y)
    (Left s a b c u v ↔ share a b x ≤ share a b y) ∧
    (Right s a b c u v ↔ share a b y ≤ share a b x) := by
  obtain ⟨E,_,_,_,_,p,h⟩ := s.representation
  have ask := (permitted ab ac bc x y).2.2.2
  obtain ⟨u,v⟩ := distances p a b c (weights (spell a b x)) (weights (spell a b y))
  have pos := dist_pos.mpr (h.1.ne ab.symm)
  dsimp only [Left,Right]
  rw [h.weak ask,h.weak ask.rev,u,v,length_of_inscription p ab,length_of_inscription p ab,
    div_le_div_iff_of_pos_right (by norm_num : (0:ℝ) < 16),
    div_le_div_iff_of_pos_right (by norm_num : (0:ℝ) < 16),
    mul_le_mul_iff_left₀ pos,mul_le_mul_iff_left₀ pos]
  exact ⟨Iff.rfl,Iff.rfl⟩

end ReasonProblem.Inscription
