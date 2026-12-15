import RelationalCrypto.Models.ThreeRounds
import RelationalCrypto.Models.CircleCoordinates

/-! Membership in the three-round family from completed forward and inverse
input–output observations. -/
open RelationalSpace

namespace RelationalCrypto.ThreeRoundProbe

/-- Store the graph point observed in each call, in execution order. On an
inverse call the reply supplies the input coordinate of the graph point. -/
def observedPairs (e : Equiv.Perm P) : Query P → List (P × P)
  | .done _ => []
  | .forward x next => (x, e x) :: observedPairs e (next (e x))
  | .inverse c next => (e.symm c, c) :: observedPairs e (next (e.symm c))

theorem replay_pairs (e other : Equiv.Perm P) (tree : Query P)
    (agreement : ∀ pair ∈ observedPairs e tree, other pair.1 = pair.2) :
    observedPairs other tree = observedPairs e tree ∧ run other tree = run e tree := by
  induction tree with
  | done => exact ⟨rfl,rfl⟩
  | forward x next ih =>
    have answer := agreement (x, e x) List.mem_cons_self
    obtain ⟨same,verdict⟩ := ih (e x) (fun p hp => agreement p (List.mem_cons_of_mem _ hp))
    simp only [observedPairs,run,show other x = e x from answer,same,verdict,and_self]
  | inverse c next ih =>
    have answer : other.symm c = e.symm c :=
      other.injective ((other.apply_symm_apply c).trans (agreement _ List.mem_cons_self).symm)
    obtain ⟨same,verdict⟩ := ih (e.symm c) (fun p hp => agreement p (List.mem_cons_of_mem _ hp))
    simp only [observedPairs,run,answer,same,verdict,and_self]

private theorem graph_correct (e : Equiv.Perm P) (tree : Query P) :
    ∀ p ∈ observedPairs e tree, e p.1 = p.2 := by
  induction tree with
  | done => simp [observedPairs]
  | forward x _ ih => simpa [observedPairs] using ih (e x)
  | inverse c _ ih => simpa [observedPairs] using ih (e.symm c)

/-- Realize the observed pairs by a finite sequence of swaps. Everywhere
outside a finite set, the resulting bijection is the identity. -/
private theorem finite_copy [DecidableEq P] (e : Equiv.Perm P) (xs : List P) :
    ∃ (g : Equiv.Perm P) (touched : List P),
      (∀ x ∈ xs, g x = e x) ∧ ∀ z ∉ touched, g z = z := by
  induction xs with
  | nil => exact ⟨Equiv.refl _, [], by simp, fun _ _ => rfl⟩
  | cons x xs ih =>
    obtain ⟨g, touched, agrees, fixes⟩ := ih
    let update := Equiv.swap (g x) (e x)
    refine ⟨g.trans update, g x :: e x :: touched, ?_, ?_⟩
    · intro z hz
      by_cases atX : z = x
      · subst z; exact Equiv.swap_apply_left _ _
      · have old := agrees z ((List.mem_cons.mp hz).resolve_left atX)
        exact (Equiv.swap_apply_of_ne_of_ne (g.injective.ne atX) (old ▸ e.injective.ne atX)).trans old
    · intro z hz
      simp only [List.mem_cons,not_or] at hz
      change update (g z) = z
      rw [fixes z hz.2.2]
      exact Equiv.swap_apply_of_ne_of_ne hz.1 hz.2.1

open AngularSwing Intersections CircleCipher

/-- An arbitrary finite set of first coordinates leaves some constructible
boundary position unused. The points have distinct longitudinal coefficients
in the public circle frame. -/
private theorem infinite_boundary (setup : Set (Pair ℝ)) (c : Circle (generated (Frame.seed.domain ∪ setup))) :
    Infinite c.Boundary := by
  obtain ⟨K,roots,domain,_⟩ := generated_coordinate_field setup
  let u (n : ℕ) : ℝ := ((n:ℝ) + 1)⁻¹
  let z (n : ℕ) : ℂ := ⟨u n, Real.sqrt (1 - (u n)^2)⟩
  have sq (n) : 0 ≤ 1 - (u n)^2 := by
    have bounds : 0 ≤ u n ∧ u n ≤ 1 := ⟨by dsimp [u]; positivity, inv_le_one_of_one_le₀ (by simp)⟩
    nlinarith only [bounds.1,bounds.2,mul_nonneg bounds.1 (sub_nonneg.mpr bounds.2)]
  have inK (n) : u n ∈ K := K.inv_mem (K.add_mem (natCast_mem K n) K.one_mem)
  have pt (n) : position c (z n) ∈ generated (Frame.seed.domain ∪ setup) :=
    position_mem roots domain c (inK n) (roots _ (K.sub_mem K.one_mem (K.pow_mem (inK n) 2)) (sq n))
  have onCircle (n) : distanceSq (position c (z n)) c.center = c.radiusSq := by
    rw [position,ChordSwing.radius_turn,circle_radius,mul_pow]
    change c.radiusSq * ((u n)^2 + 3 * ((handed c.left)^2 * (Real.sqrt (1 - (u n)^2))^2)) = _
    rw [Real.sq_sqrt (sq n), ← mul_assoc,handed_unit,one_mul,add_sub_cancel,mul_one]
  let point (n : ℕ) : c.Boundary := ⟨⟨_,pt n⟩,onCircle n⟩
  apply Infinite.of_injective point
  intro n m h
  have eq := congrArg Complex.re (position_injective c (congrArg (fun p : c.Boundary => p.val.val) h))
  change ((n:ℝ) + 1)⁻¹ = ((m:ℝ) + 1)⁻¹ at eq
  exact_mod_cast (add_right_cancel (inv_inj.mp eq) : (n:ℝ) = m)

/-- Every finite forward/inverse experiment on an honest law admits exactly
the same replies from a bijection outside the three-round family. -/
theorem outsider_matches (setup : Set (Pair ℝ)) (a b : Circle (generated (Frame.seed.domain ∪ setup)))
    (ab : a.radiusSq = b.radiusSq) (e : Equiv.Perm (a.Boundary × b.Boundary))
    (tree : Query (a.Boundary × b.Boundary)) :
    ∃ g, observedPairs g tree = observedPairs e tree ∧ run g tree = run e tree ∧
      ∀ k j l, j.val ≠ b.center → g ≠ Circle.threeRounds (generated_closed _) a b ab k j l := by
  classical
  let pairs := observedPairs e tree
  obtain ⟨g,touched,agrees,fixes⟩ := finite_copy e (pairs.map Prod.fst)
  obtain ⟨same,verdict⟩ := replay_pairs e g tree (fun p hp =>
    (agrees _ (List.mem_map.mpr ⟨p,hp,rfl⟩)).trans (graph_correct e tree p hp))
  let : Infinite a.Boundary := infinite_boundary setup a
  obtain ⟨x,fresh⟩ := Infinite.exists_notMem_finset ((touched.map Prod.fst).toFinset)
  have fixed (y : b.Boundary) : g (x,y) = (x,y) := fixes _ (fun mem =>
    fresh (List.mem_toFinset.mpr (List.mem_map.mpr ⟨(x,y),mem,rfl⟩)))
  obtain ⟨y,z,w,yz,yw,zw⟩ := Circle.public_probes (generated_closed _) b
  refine ⟨g,same,verdict,?_⟩
  rintro k j l off rfl
  have spread := Circle.preliminary (generated_closed _) a b ab k j l off x y z w yz yw zw
  simp only [fixed,ne_self_iff_false,or_self] at spread

end RelationalCrypto.ThreeRoundProbe
