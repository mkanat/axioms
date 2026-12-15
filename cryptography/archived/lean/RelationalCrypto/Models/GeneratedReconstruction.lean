import RelationalCrypto.Models.AffineCollapse

/-! Link the ordinal frame, its coordinate field, and the observer's actual output. -/
open RelationalSpace

namespace RelationalCrypto.AffineCollapse
open Intersections

variable {S : Set (Pair ℝ)}

def OffLine (t : Triple S) := t.second ∉ domainLine t.base t.first

theorem frame_area (closed : Closed S) (t : Triple S) (off : OffLine t) :
    area (t.first.val-t.base.val) (t.second.val-t.base.val) ≠ 0 := by
  have distinct : t.base ≠ t.first := by
    intro same
    apply off
    exact Or.inl (same ▸ (domainComparison S).between_left t.base t.second)
  intro flat
  apply off
  apply (domainLine_iff_incident closed distinct _).mpr
  change det (diff t.second t.base) (diff t.first t.base) = 0
  change det (diff t.first t.base) (diff t.second t.base) = 0 at flat
  rw [direction_swap,flat,neg_zero]

/-- A direction test refers only to lines determined by distinct points. -/
def PreservesParallels (f : S → S) :=
  ∀ a b c d, a ≠ b → c ≠ d → f a ≠ f b → f c ≠ f d →
    domainParallel a b c d → domainParallel (f a) (f b) (f c) (f d)

/-- The usual mathlib affine maps preserve parallel directions. Applying the
same fact to an affine equivalence's inverse also preserves noncollinearity. -/
theorem affineMap_directions {F : Type} [Field F] (f : (F × F) →ᵃ[F] (F × F)) :
    PreservesDirections f := by
  let l := f.linear
  have components (z : F × F) : l z = z.1 • l (1,0) + z.2 • l (0,1) := by
    rw [← map_smul, ← map_smul, ← map_add]
    congr 1
    ext <;> simp
  intro a b c d parallel
  change area (f b -ᵥ f a) (f d -ᵥ f c) = 0
  rw [← f.linear_apply_vsub, ← f.linear_apply_vsub]
  change area (l (b-a)) (l (d-c)) = 0
  rw [components (b-a), components (d-c)]
  calc
    _ = area (l (1,0)) (l (0,1)) * area (b-a) (d-c) := by dsimp [area]; ring
    _ = 0 := by rw [parallel,mul_zero]

theorem affineEquiv_triangle {F : Type} [Field F] (f : (F × F) ≃ᵃ[F] (F × F))
    {a b c : F × F} (noncollinear : area (b-a) (c-a) ≠ 0) :
    area (f b - f a) (f c - f a) ≠ 0 := by
  intro collapsed
  have impossible := affineMap_directions f.symm.toAffineMap (f a) (f b) (f a) (f c) collapsed
  exact noncollinear (by simpa using impossible)

theorem directions_comp {F : Type} [Field F] {f g : F × F → F × F}
    (hf : PreservesDirections f) (hg : PreservesDirections g) : PreservesDirections (g ∘ f) :=
  fun a b c d parallel => hg _ _ _ _ (hf a b c d parallel)

private def inField (K : Subfield ℝ) (domain : S = Set.prod (K : Set ℝ) K) : S ≃ K × K where
  toFun p := (⟨p.val.1, ((domain ▸ p.property) : p.val ∈ Set.prod (K : Set ℝ) K).1⟩,
               ⟨p.val.2, ((domain ▸ p.property) : p.val ∈ Set.prod (K : Set ℝ) K).2⟩)
  invFun p := ⟨(p.1,p.2), domain ▸ ⟨p.1.property,p.2.property⟩⟩
  left_inv _ := rfl
  right_inv _ := rfl

private theorem field_area (K : Subfield ℝ) (domain : S = Set.prod (K : Set ℝ) K)
    (a b c d : S) :
    ((area (inField K domain b - inField K domain a)
      (inField K domain d - inField K domain c) : K) : ℝ) = det (diff b a) (diff d c) := rfl

private theorem coordinates_inverse (K : Subfield ℝ) (roots : SqrtClosed K)
    (domain : S = Set.prod (K : Set ℝ) K) (closed : Closed S)
    (f : S → S) (preserves : PreservesParallels f) (p c : Triple S)
    (hp : OffLine p) (hc : OffLine c) (pairs : p.map f = c) (target : S) :
    ∃ answer : S, (∀ m, f m = target ↔ m = answer) ∧
      answer.val = ((p.map Subtype.val).triangle (frame_area closed p hp)).place
        (((c.map Subtype.val).triangle (frame_area closed c hc)).read target.val) := by
  let e := inField K domain
  let g := e ∘ f ∘ e.symm
  have directions : PreservesDirections g := by
    intro a b c d parallel
    apply Subtype.ext
    change ((area (e (f (e.symm b))-e (f (e.symm a))) (e (f (e.symm d))-e (f (e.symm c))) : K) : ℝ) = 0
    rw [field_area]
    apply domain_directions closed f preserves
    rw [← field_area K domain]
    change ((area (b-a) (d-c) : K) : ℝ) = 0
    exact_mod_cast parallel
  have nonzero (t : Triple S) (off : OffLine t) :
      area (e t.first - e t.base) (e t.second - e t.base) ≠ 0 := by
    intro zero
    apply frame_area closed t off
    exact congrArg Subtype.val zero
  let input := (p.map e).triangle (nonzero p hp)
  let output := (c.map e).triangle (nonzero c hc)
  have transform : ∀ m, g m = e target ↔ m = input.place (output.read (e target)) := by
    apply reconstruct K roots g directions
    all_goals simp [input,output,Triple.triangle,Triple.map,Triangle.place,g,← pairs]
  let answer := e.symm (input.place (output.read (e target)))
  refine ⟨answer, fun m => ?_, ?_⟩
  · simpa only [g,Function.comp_apply,Equiv.symm_apply_apply,Equiv.apply_eq_iff_eq,
      Equiv.eq_symm_apply,answer] using transform (e m)
  · rfl

/-- On any plane generated from the public seed and setup, a finite observer
holding the three known pairs and the target returns the unique preimage.
Its two noncollinearity conditions use the paper's betweenness definition. -/
theorem generated_reconstruction (setup : Set (Pair ℝ)) (s : Frame M)
    (inside : s.domain ⊆ generated (Frame.seed.domain ∪ setup))
    (f : generated (Frame.seed.domain ∪ setup) → generated (Frame.seed.domain ∪ setup))
    (preserves : PreservesParallels f) (p c : Triple s.Point) (target : s.Point) :
    let here (a : s.Point) : generated (Frame.seed.domain ∪ setup) := ⟨s.pos a,inside ⟨a,rfl⟩⟩
    OffLine (p.map here) → OffLine (c.map here) → (p.map here).map f = c.map here →
    let out := reconstructPoint s.ops s.catalog p c target
    ∃ answer : generated (Frame.seed.domain ∪ setup),
      coords s.interp (out.stage.address out.point) = answer.val ∧
      ∀ m, f m = here target ↔ m = answer := by
  intro here hp hc pairs
  obtain ⟨K,roots,domain,_⟩ := generated_coordinate_field setup
  have closed := generated_closed (Frame.seed.domain ∪ setup)
  obtain ⟨answer,inv,pos⟩ := coordinates_inverse K roots domain closed f preserves
    (p.map here) (c.map here) hp hc pairs (here target)
  exact ⟨answer,(reconstructPoint_spec s p c target (frame_area closed _ hp)
    (frame_area closed _ hc)).2.2.trans pos.symm,inv⟩

end RelationalCrypto.AffineCollapse
