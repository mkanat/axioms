import ReasonSpace.Converse
import ReasonSpace.Between
import ReasonSpace.Position

namespace ReasonSpace
open scoped RealInnerProductSpace
variable {P E D V : Type*} [LinearOrder D] [OrderBot D]
  [NormedAddCommGroup V] [InnerProductSpace ℝ V]

theorem midpoint_legal (s : System E D) {x t y : E} (xt : x ≠ t) (ty : t ≠ y) (xy : x ≠ y) :
    Legal x t t y ∧ Legal (s.j x t) (s.j t y) x t := by
  have e : s.j x t ≠ s.j t y := by rw [s.comm t y]; exact (s.cancel t).ne xy
  exact ⟨⟨xt,ty,fun h => xt h.1,fun h => xy h.1⟩,
    e,xt,fun h => s.left_ne xt h.1,fun h => s.right_ne xt h.1⟩

namespace Stage
variable [Fintype P] [Nontrivial P] (s : Stage P E D)

theorem midpoint (x t y : E) : s.toSystem.Mid x t y ↔ t = s.j x y := by
  obtain ⟨_,_,_,_,_,⟨F⟩⟩ := s.representation
  exact F.mid x t y

theorem flatness {x y z a b : E} (ha : s.toSystem.Mid x a y) (hb : s.toSystem.Mid x b z) :
    s.d a b = s.shrink (s.d y z) := by
  obtain ⟨_,_,_,_,_,⟨F⟩⟩ := s.representation
  exact F.flatness ha hb

theorem roundness {a b t x y : E} (h : s.toSystem.Mid a t b)
    (p : s.d a x = s.d a y) (q : s.d b x = s.d b y) : s.d t x = s.d t y := by
  obtain ⟨_,_,_,_,_,⟨F⟩⟩ := s.representation
  exact F.roundness h p q

theorem exclude {d b e x : E} (de : d ≠ e) (hm : s.toSystem.Mid d b e)
    (ht : s.d d x = s.d e x) : s.d b x < s.d d x := by
  obtain ⟨_,_,_,_,_,⟨F⟩⟩ := s.representation
  exact F.exclude de hm ht

theorem unique_third {x y u v : E}
    (hu : s.toSystem.Mid x u (s.j u y)) (hv : s.toSystem.Mid x v (s.j v y)) : u = v := by
  obtain ⟨_,_,_,_,_,⟨F⟩⟩ := s.representation
  have e (t : E) (h : s.toSystem.Mid x t (s.j t y)) :
      F.f t = (1/3:ℝ) • ((2:ℝ) • F.f x + F.f y) := by
    apply (third_iff ..).mp
    rw [← F.mean,← F.mean]
    exact congrArg _ ((F.mid ..).mp h)
  exact F.inj ((e u hu).trans (e v hv).symm)

end Stage

/-- §11.1 with one old point translated to the origin. -/
theorem exact_distances [Fintype P] (p : P → V) (x : V) :
    (∀ y : V, ‖y‖ = ‖x‖ → (∀ i, dist y (p i) = dist x (p i)) → y = x) ↔
      x ∈ Submodule.span ℝ (Set.range p) := by
  let K := Submodule.span ℝ (Set.range p)
  have fd : FiniteDimensional ℝ K := FiniteDimensional.span_of_finite ℝ (Set.finite_range p)
  have comp : CompleteSpace K := FiniteDimensional.completeSpace ℝ K
  have mem (i : P) : p i ∈ K := Submodule.subset_span ⟨i,rfl⟩
  constructor
  · intro h
    have k := h (K.reflection x) (K.reflection.norm_map _) (fun i => by
      simpa only [Submodule.reflection_mem_subspace_eq_self (mem i)] using
        K.reflection.dist_map x (p i))
    exact (Submodule.reflection_eq_self_iff (K := K) x).mp k
  · intro hx y n d
    have orth (z : V) (hz : z ∈ K) : ⟪y-x,z⟫ = 0 := by
      induction hz using Submodule.span_induction with
      | mem z hz =>
        obtain ⟨i,rfl⟩ := hz
        have g := congrArg (fun r : ℝ => r^2) (d i)
        simp only [dist_eq_norm,norm_sub_sq_real,n] at g
        rw [inner_sub_left];linarith
      | zero => simp
      | add u v _ _ a b => rw [inner_add_right,a,b,add_zero]
      | smul r u _ a => rw [real_inner_smul_right,a,mul_zero]
    have e := orth x hx
    rw [inner_sub_left,real_inner_self_eq_norm_sq] at e
    apply sub_eq_zero.mp
    apply norm_eq_zero.mp
    have k := norm_sub_sq_real y x
    rw [n] at k
    nlinarith

end ReasonSpace
