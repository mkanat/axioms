import ReasonSpace.Consequences.Constructions.Grid

/-! Increasing the rank, adding an axis, and the limitation of ordinary
bisection before the nested question of Appendix A. -/
noncomputable section
namespace ReasonSpace.Paper
open scoped RealInnerProductSpace
variable {I V D : Type*} [Fintype I] [NormedAddCommGroup V] [InnerProductSpace ℝ V]
  {s : Laws I} {p : I → V} {v : D → V}

theorem increase [Fintype D] (h : Orthonormal ℝ v) {x : V} (ne : x ≠ 0)
    (ties : ∀ i, dist x (-v i) = dist x (v i)) :
    Module.finrank ℝ (Submodule.span ℝ (Set.range
      (fun o : Option D => o.casesOn' x v))) = Fintype.card D + 1 := by
  rw [finrank_span_eq_card (h.linearIndependent.option (outside_span ne ties)),
    Fintype.card_option]

theorem Laws.adjoin_pair (s : Laws I) (b u : I) (bu : b ≠ u) :
    ∃ next : Laws (Option I), Extends s next ∧
      next.tie (atom (some b)) (atom none) (atom (some u)) ∧
      (∀ a c : I, a ≠ c → s.M (atom a) (atom b) (atom c) →
        next.tie (atom none) (atom (some a)) (atom (some c))) ∧
      ∃ last : Laws (Option (Option I)), Extends next last ∧
        last.M (atom none) (atom (some (some b))) (atom (some none)) := by
  obtain ⟨V,gr,ip,_,_,p,h⟩ := s.representation
  obtain ⟨e,ne,g⟩ := adjoin (p b) (dist (p b) (p u)) (dist_pos.mpr (h.1.ne bu))
  obtain ⟨next,k,l⟩ := h.enlarge.create
    (by rintro ⟨i,z⟩;exact ne (p i) z.symm)
  refine ⟨next,k,?_,?_,?_⟩
  case refine_3 =>
    let r := dist (p b) (p u)
    have pos : 0 < r := dist_pos.mpr (h.1.ne bu)
    let z := (2:ℝ) • old (p b) - axis (p b) r
    have fresh : z ∉ Set.range (System.insert (old ∘ p) (axis (p b) r)) := by
      rintro ⟨(_|i),eq⟩ <;>
        have t := congrArg (fun v : Plus V => v.ofLp.2) eq <;>
        simp [System.insert,z,old,axis,r,h.1.ne bu] at t
      unfold r at pos
      linarith
    obtain ⟨last,ext,rep⟩ := l.create fresh
    refine ⟨last,ext,?_⟩
    rw [rep.midpoint_test (by simp) (by simp) (by simp),midpoint_comm,extend_iff]
    rfl
  · rw [l.tie (ask_atoms (by simp) (by simp [bu]) (by simp))]
    simpa only [mark_atom,System.insert,Function.comp_apply,old_dist] using e
  intro a c ac m
  have mid := (h.enlarge.mid (s.domain m.1.1) (s.domain m.2.1)).mp m
  simp only [mark_atom,Function.comp_apply] at mid
  have a' : old (p b) - (old (p c) - old (p b)) = old (p a) := by
    rw [mid,midpoint_eq_smul_add,invOf_eq_inv];module
  have t := (neutral _ _ _).mpr (g (p c))
  rw [a',add_sub_cancel] at t
  rw [l.tie (ask_atoms (by simp) (by simp) (by simp [ac])),mark_atom,mark_atom,mark_atom]
  exact t

theorem Laws.enlarge_frame (s : Laws I) (b u : I) (bu : b ≠ u) :
    ∃ next : Laws (Option I), Extends s next ∧
      next.tie (atom (some b)) (atom none) (atom (some u)) ∧
      ∀ a c : I, a ≠ c → s.M (atom a) (atom b) (atom c) →
        next.tie (atom none) (atom (some a)) (atom (some c)) := by
  obtain ⟨t,h,k,g,_⟩ := s.adjoin_pair b u bu
  exact ⟨t,h,k,g⟩

theorem RepresentsAll.create_third (h : RepresentsAll p s) {a b : I} (ab : a ≠ b)
    (fresh : (1/3:ℝ) • ((2:ℝ) • p a + p b) ∉ Set.range p) :
    ∃ next : Laws (Option I), Extends s next ∧
      next.M (atom (some a)) (atom none) (two none (some b)) := by
  obtain ⟨next,k,l⟩ := h.create fresh
  exact ⟨next,k,(l.third (by simp) (by simp [ab]) (by simp)).mpr rfl⟩

theorem ruler_limit {x : ℝ} (g : Reach (fun _ : Unit => (1:ℝ)) x) : x ≠ 1/3 := by
  have h : (fun _ : Unit => x) ∈ tally Unit := by
    induction g with
    | origin => exact (tally Unit).zero_mem
    | unit i =>
      exact Filter.Eventually.of_forall fun n _ => ⟨2^n,by simp⟩
    | mean _ _ a b =>
      rw [midpoint_eq_smul_add,invOf_eq_inv]
      exact tally_half ((tally Unit).add_mem a b)
    | extend _ _ a b =>
      rw [two_smul]
      exact (tally Unit).sub_mem ((tally Unit).add_mem b b) a
  intro e
  rw [e] at h
  obtain ⟨n,k⟩ := (show ∀ᶠ n : ℕ in Filter.atTop, ∀ _ : Unit, ∃ m : ℤ,
    (m:ℝ) = 2^n * (1/3) from h).exists
  obtain ⟨m,f⟩ := k ()
  have r : (2:ℤ)^n = 3*m := by
    have t : (2:ℝ)^n = 3*m := by linarith
    exact_mod_cast t
  have t := congrArg Int.natAbs r
  rw [Int.natAbs_pow,Int.natAbs_mul] at t
  exact (by decide : ¬ 3 ∣ (2:ℕ)) (Nat.prime_three.dvd_of_dvd_pow (n := n) ⟨m.natAbs,t⟩)

end ReasonSpace.Paper
