import ReasonSpace.Consequences.Decisions.Comparisons
import ReasonSpace.Consequences.Geometry.Axes

/-! §§37–40. No ambient dimension bound is needed for the two
prescriptions of the last corner to be equivalent. -/
noncomputable section
namespace ReasonSpace.Paper
open scoped RealInnerProductSpace
variable {I V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  {u v r : V}

theorem square_iff (hu : ‖u‖ = 1) (hv : ‖v‖ = 1) (orth : ⟪u,v⟫ = 0) :
    (dist r u = 1 ∧ dist r v = 1 ∧ dist 0 r = dist u v) ↔ r = u + v := by
  have e := norm_sub_sq_real u v
  have k := norm_add_sq_real u v
  rw [hu,hv,orth] at e k
  simp only [dist_eq_norm,zero_sub,norm_neg]
  constructor
  · rintro ⟨a,b,c⟩
    have m := norm_sub_sq_real r u
    have n := norm_sub_sq_real r v
    rw [a,hu,c] at m
    rw [b,hv,c] at n
    apply sub_eq_zero.mp
    apply norm_eq_zero.mp
    have w := norm_sub_sq_real r (u+v)
    rw [inner_add_right,c] at w
    nlinarith [norm_nonneg (r-(u+v))]
  rintro rfl
  rw [add_sub_cancel_left,add_sub_cancel_right,hu,hv]
  exact ⟨rfl,rfl,by nlinarith [norm_nonneg (u+v),norm_nonneg (u-v)]⟩

theorem opposite_corners (hu : ‖u‖ = 1) (hv : ‖v‖ = 1) (orth : ⟪u,v⟫ = 0) :
    dist (u+v) (-u) ^ 2 = 5 ∧ dist (u+v) (-v) ^ 2 = 5 := by
  have g := norm_add_smul_sq orth 2
  have k := norm_add_smul_sq (show ⟪v,u⟫ = 0 by rw [real_inner_comm,orth]) 2
  simp only [hu,hv,two_smul] at g k
  rw [dist_eq_norm,dist_eq_norm,sub_neg_eq_add,sub_neg_eq_add,
    show u+v+u = v+(u+u) by abel,add_assoc]
  constructor <;> linarith

variable [Fintype I] {s : Laws I} {p : I → V} {b c d i : I}

theorem RepresentsAll.square (h : RepresentsAll p s)
    (bc : b ≠ c) (bd : b ≠ d) (cd : c ≠ d)
    (o : p b = 0) (hu : ‖p c‖ = 1) (hv : ‖p d‖ = 1) (orth : ⟪p c,p d⟫ = 0) :
    s.M (atom c) (two b i) (atom d) ↔
    dist (p i) (p c) = 1 ∧ dist (p i) (p d) = 1 ∧ dist (p b) (p i) = dist (p c) (p d) := by
  have a : Ask (two b i) (atom c) (atom d) :=
    ⟨two_valid ..,atom_valid _,atom_valid _,(apart _ bc.symm (two_pos ..)).symm,
      (apart _ bd.symm (two_pos ..)).symm,atom_inj.ne cd,
      b,c,d,two_pos ..,pos_atom _,pos_atom _,bc,bd,cd⟩
  have j : Ask (atom c) (two b i) (two c d) := by
    refine ⟨atom_valid _,two_valid ..,two_valid ..,a.px.symm,apart _ cd (two_pos' ..),
      ?_,c,b,d,pos_atom _,two_pos ..,two_pos' ..,bc.symm,cd,bd⟩
    unfold two
    rw [pair_comm (atom b)]
    exact two_apart bc bd _
  rw [h.mid a j,o,square_iff hu hv orth]
  simp only [two,mark_pair,mark_atom,o,midpoint_eq_smul_add,invOf_eq_inv,zero_add]
  exact (smul_right_injective V (by norm_num : (2:ℝ)⁻¹ ≠ 0)).eq_iff

theorem RepresentsAll.flat (h : RepresentsAll p s) {x y z f g : W I}
    (a : s.M x f y) (b : s.M x g z) :
    dist (mark p f) (mark p g) = dist (mark p y) (mark p z) / 2 := by
  rw [(h.mid (s.domain a.1.1) (s.domain a.2.1)).mp a,
    (h.mid (s.domain b.1.1) (s.domain b.2.1)).mp b,
    midpoint_comm (mark p x),midpoint_comm (mark p x),mid_dist]

theorem Laws.round (s : Laws I) {a b m x y : W I}
    (g : s.M a m b) (u : s.tie a x y) (v : s.tie b x y) (j : Ask m x y) :
    s.tie m x y := by
  obtain ⟨V,gr,ip,_,_,p,h⟩ := s.representation
  rw [h.tie (s.domain u.1)] at u
  rw [h.tie (s.domain v.1)] at v
  rw [h.tie j,(h.mid (s.domain g.1.1) (s.domain g.2.1)).mp g,← dist_sq_eq,
    median,median,u,v]

end ReasonSpace.Paper
