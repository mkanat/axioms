import RelationalSpace.Constructible.GeneratedPlane
import Mathlib.Analysis.InnerProductSpace.PiL2
import Mathlib.Analysis.Normed.Affine.AddTorsor

/-! The observer's generated plane in mathlib's Euclidean plane. -/

namespace RelationalSpace.Intersections

namespace Frame
variable {M : Type}

private instance pointCountable (xs : List M) : Countable (Ruler.Point xs) := by
  induction xs with
  | nil => exact inferInstanceAs (Countable Unit)
  | cons _ xs ih => exact inferInstanceAs (Countable (Option (Ruler.Point xs)))

private instance locusCountable {P : Type} [Countable P] : Countable (Locus P) := by
  let encode : Locus P → (P × P) ⊕ (P × P × P)
    | .line a b => .inl (a,b)
    | .circle o a b => .inr (o,a,b)
  apply Function.Injective.countable (f := encode)
  intro l k eq
  cases l <;> cases k <;> simp_all [encode]

private instance stepCountable (s : Frame M) : Countable s.Step := by
  apply Function.Injective.countable (f := fun i : s.Step => (i.left,i.right))
  rintro ⟨l,k,out,h⟩ ⟨l',k',out',h'⟩ eq
  obtain ⟨rfl,rfl⟩ := Prod.mk.inj eq
  have e := Option.some.inj (h.symm.trans h')
  cases e
  rfl

private noncomputable def stages (s : Frame M) : ℕ → Set (Frame M)
  | 0 => {s}
  | n+1 => ⋃ t ∈ stages s n, Set.range (fun i : t.Step => i.next)

private theorem stages_countable (s : Frame M) (n : ℕ) : (stages s n).Countable := by
  induction n with
  | zero => exact Set.countable_singleton _
  | succ n ih => exact ih.biUnion (fun _ _ => Set.countable_range _)

private theorem at_stage {s t : Frame M} (h : Run s t) : ∃ n, t ∈ stages s n := by
  induction h with
  | start => exact ⟨0,rfl⟩
  | @step t _ i ih =>
    obtain ⟨n,ht⟩ := ih
    exact ⟨n+1, Set.mem_iUnion₂.mpr ⟨t,ht,i,rfl⟩⟩

theorem generated_countable (s : Frame M) : (generated s.domain).Countable := by
  let all := ⋃ n, ⋃ t ∈ stages s n, t.domain
  have count : all.Countable := Set.countable_iUnion (fun n =>
    (stages_countable s n).biUnion fun t _ => Set.countable_range t.pos)
  apply count.mono
  intro x hx
  obtain ⟨t,run,held⟩ := (reachable_iff s x).mpr hx
  obtain ⟨n,ht⟩ := at_stage run
  exact Set.mem_iUnion.mpr ⟨n, Set.mem_iUnion₂.mpr ⟨t,ht,held⟩⟩

end Frame

abbrev EPlane := EuclideanSpace ℝ (Fin 2)

/-- Send the two frame directions to Euclidean unit vectors at 60 degrees. -/
noncomputable def euclidean (p : Pair ℝ) : EPlane :=
  WithLp.toLp 2 ![p.1 + p.2 / 2, Real.sqrt 3 * p.2 / 2]

theorem euclidean_dist_sq (p q : Pair ℝ) :
    dist (euclidean p) (euclidean q) ^ 2 = distanceSq p q := by
  rw [EuclideanSpace.dist_sq_eq, Fin.sum_univ_two]
  simp [euclidean, Real.dist_eq, sq_abs, distanceSq, form, diff]
  have sq : Real.sqrt 3 ^ 2 = 3 := Real.sq_sqrt (by norm_num)
  linear_combination (p.2-q.2)^2 / 4 * sq

theorem euclidean_injective : Function.Injective euclidean := by
  intro p q h
  have z := euclidean_dist_sq p q
  rw [h, dist_self] at z
  exact (diff_zero_iff _ _).mp ((form_zero_iff _).mp (by simpa [distanceSq] using z.symm))

theorem Frame.less_iff_dist {M : Type} (s : Frame M) (p q : s.Point × s.Point) :
    less s.ops s.catalog p q = true ↔
      dist (euclidean (s.pos p.1)) (euclidean (s.pos p.2)) <
      dist (euclidean (s.pos q.1)) (euclidean (s.pos q.2)) := by
  rw [less_iff s.interp]
  change distanceSq (s.pos _) (s.pos _) < distanceSq (s.pos _) (s.pos _) ↔ _
  rw [← euclidean_dist_sq, ← euclidean_dist_sq]
  exact sq_lt_sq₀ dist_nonneg dist_nonneg

end RelationalSpace.Intersections
