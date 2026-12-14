import RelationalSpace.Constructible.Intersections

/-! A finite run extends an actual creation catalog by intersection instructions.
The union of possible finite runs realizes the least intersection-closed set. -/

namespace RelationalSpace.Intersections

open QuadraticTower

/-- All defining points of this locus belong to the set. -/
def Supported {P : Type} (S : Set P) : Locus P → Prop
  | .line a b => a ∈ S ∧ b ∈ S
  | .circle o a b => o ∈ S ∧ a ∈ S ∧ b ∈ S

def Closed (S : Set (Pair ℝ)) : Prop :=
  ∀ l k, Supported S l → Supported S k → Admissible l k →
    ∀ x, Incident l x → Incident k x → x ∈ S

/-- The least domain containing these seeds and closed under the three
finite-output operations. -/
def generated (seeds : Set (Pair ℝ)) : Set (Pair ℝ) :=
  {x | ∀ S, seeds ⊆ S → Closed S → x ∈ S}

structure Frame (M : Type) where
  Coeff : Type
  ops : Arithmetic Coeff
  interp : Interpretation ops
  catalog : Catalog M (Pair Coeff)
  unique : Function.Injective (coords interp ∘ catalog.address)

namespace Frame
variable {M : Type}

abbrev Point (s : Frame M) := s.catalog.Point
def pos (s : Frame M) : s.Point → Pair ℝ := coords s.interp ∘ s.catalog.address
def domain (s : Frame M) := Set.range s.pos

def marked (s : RatioPlane.Stage M) (h : s.Valid) : Frame M where
  Coeff := RatioPlane.Record M
  ops := marks s.mark
  interp := markValues s.mark
  catalog := s
  unique := by
    intro a b eq
    apply h
    have ex : ((s.coords a).1 : ℝ) = ((s.coords b).1 : ℝ) := congrArg Prod.fst eq
    have ey : ((s.coords a).2 : ℝ) = ((s.coords b).2 : ℝ) := congrArg Prod.snd eq
    exact Prod.ext (by exact_mod_cast ex) (by exact_mod_cast ey)

theorem marked_pos (s : RatioPlane.Stage M) (h : s.Valid) (a : s.Point) :
    (marked s h).pos a = (((s.coords a).1 : ℝ), ((s.coords a).2 : ℝ)) := rfl

theorem marked_preserves (s : RatioPlane.Stage M) (h : s.Valid) :
    let f := marked s h
    (comparison f.interp f.catalog f.unique).PreservesRanking (s.comparison h) id := by
  dsimp only
  intro a b c d
  change less _ _ _ _ = true ↔ s.less _ _ = true
  rw [less_iff, RatioPlane.Stage.less_iff]
  have sep (p q : s.Point) : distanceSq ((marked s h).pos p) ((marked s h).pos q) =
      (RatioPlane.separation (s.coords p,s.coords q) : ℝ) := by
    simp only [marked_pos, distanceSq, form, diff, RatioPlane.separation, RatioPlane.normSq]
    push_cast
    ring
  change distanceSq ((marked s h).pos a) ((marked s h).pos b) <
    distanceSq ((marked s h).pos c) ((marked s h).pos d) ↔ _
  rw [sep,sep,Rat.cast_lt]
  rfl

structure Step (s : Frame M) where
  left : Locus s.Point
  right : Locus s.Point
  out : Result s.ops s.catalog
  performed : construct s.ops s.catalog left right = some out

private abbrev Step.spec {s : Frame M} (i : s.Step) :=
  construct_spec s.interp s.catalog i.left i.right s.unique i.out i.performed

noncomputable def Step.next {s : Frame M} (i : s.Step) : Frame M where
  Coeff := s.Coeff × s.Coeff
  ops := adjoin s.ops i.out.radicand
  interp := adjoinValues i.out.radicand s.interp i.spec.choose
  catalog := i.out.placed.stage
  unique := i.spec.choose_spec.1

theorem Step.old_pos {s : Frame M} (i : s.Step) (p : s.Point) :
    i.next.pos (i.out.placed.old p) = s.pos p := i.spec.choose_spec.2.1 p

theorem Step.mem_results_iff {s : Frame M} (i : s.Step) (x : Pair ℝ) :
    x ∈ i.out.placed.points.map i.next.pos ↔
      Incident (i.left.map s.pos) x ∧ Incident (i.right.map s.pos) x :=
  (i.spec.choose_spec.2.2 x).symm

theorem Step.preserves {s : Frame M} (i : s.Step) :
    (comparison i.next.interp i.next.catalog i.next.unique).PreservesRanking
      (comparison s.interp s.catalog s.unique) i.out.placed.old := by
  intro a b c d
  change less _ _ _ _ = true ↔ less _ _ _ _ = true
  rw [less_iff i.next.interp, less_iff s.interp]
  change distanceSq (i.next.pos _) (i.next.pos _) < distanceSq (i.next.pos _) (i.next.pos _) ↔ _
  rw [i.old_pos, i.old_pos, i.old_pos, i.old_pos]
  rfl

theorem Step.domain_eq {s : Frame M} (i : s.Step) :
    i.next.domain = s.domain ∪ {x | Incident (i.left.map s.pos) x ∧ Incident (i.right.map s.pos) x} := by
  ext x
  have spec := (i.mem_results_iff x).symm
  constructor
  · rintro ⟨p,rfl⟩
    rcases construct_cases s.catalog i.left i.right i.out i.performed p with ⟨q,rfl⟩ | mem
    · exact Or.inl ⟨q,(i.old_pos q).symm⟩
    · exact Or.inr (spec.mpr (List.mem_map.mpr ⟨p,mem,rfl⟩))
  · rintro (⟨p,rfl⟩ | hit)
    · exact ⟨_,i.old_pos p⟩
    · obtain ⟨p,_,eq⟩ := List.mem_map.mp (spec.mp hit)
      exact ⟨p,eq⟩

/-- Both geometric and observer-side admissibility characterize when the
instruction can run. The data used by construct are the old labels. -/
theorem can_step (s : Frame M) (l k : Locus s.Point) :
    (∃ i : s.Step, i.left = l ∧ i.right = k) ↔ Admissible (l.map s.pos) (k.map s.pos) := by
  have spec := candidates_available s.interp (l.map s.catalog.address) (k.map s.catalog.address)
  rw [map_map, map_map] at spec
  constructor
  · rintro ⟨i,hl,hk⟩
    have h := i.performed
    rw [hl,hk] at h
    cases eq : candidates s.ops (l.map s.catalog.address) (k.map s.catalog.address) with
    | none => simp [construct, eq] at h
    | some cs => exact spec.mp ⟨cs,eq⟩
  · intro yes
    obtain ⟨cs,eq⟩ := spec.mpr yes
    cases run : construct s.ops s.catalog l k with
    | none => simp [construct, eq] at run
    | some out => exact ⟨⟨l,k,out,run⟩,rfl,rfl⟩

/-- A finite sequence of successful observer instructions starting from s. -/
inductive Run (s : Frame M) : Frame M → Prop
  | start : Run s s
  | step {t} : Run s t → (i : t.Step) → Run s i.next

theorem Run.append {s t u : Frame M} (h : Run s t) (k : Run t u) : Run s u := by
  induction k with
  | start => exact h
  | step _ i ih => exact ih.step i

theorem Run.retains {s t : Frame M} (h : Run s t) : s.domain ⊆ t.domain := by
  induction h with
  | start => exact Set.Subset.rfl
  | step _ i ih => rw [i.domain_eq]; exact ih.trans Set.subset_union_left

private theorem map_supported (s : Frame M) (l : Locus s.Point) : Supported s.domain (l.map s.pos) := by
  have held (p : s.Point) : s.pos p ∈ s.domain := ⟨p,rfl⟩
  cases l with
  | line a b => exact ⟨held a, held b⟩
  | circle o a b => exact ⟨held o, held a, held b⟩

private theorem supported_mono {P : Type} {S T : Set P} (sub : S ⊆ T) (l : Locus P) :
    Supported S l → Supported T l := by
  cases l with
  | line a b => exact fun h => ⟨sub h.1,sub h.2⟩
  | circle o a b => exact fun h => ⟨sub h.1,sub h.2.1,sub h.2.2⟩

private theorem held_locus (s : Frame M) (l : Locus (Pair ℝ)) (h : Supported s.domain l) :
    ∃ m : Locus s.Point, m.map s.pos = l := by
  cases l with
  | line a b =>
    obtain ⟨⟨a,rfl⟩,⟨b,rfl⟩⟩ := h
    exact ⟨.line a b,rfl⟩
  | circle o a b =>
    obtain ⟨⟨o,rfl⟩,⟨a,rfl⟩,⟨b,rfl⟩⟩ := h
    exact ⟨.circle o a b,rfl⟩

theorem Run.within_closed {s t : Frame M} (h : Run s t) {S : Set (Pair ℝ)}
    (initial : s.domain ⊆ S) (closed : Closed S) : t.domain ⊆ S := by
  induction h with
  | start => exact initial
  | @step t _ i ih =>
    rw [i.domain_eq, Set.union_subset_iff]
    refine ⟨ih, fun x hit => ?_⟩
    exact closed _ _ (supported_mono ih _ (map_supported t i.left))
      (supported_mono ih _ (map_supported t i.right))
      ((t.can_step _ _).mp ⟨i,rfl,rfl⟩) x hit.1 hit.2

/-- A point can still be obtained after every earlier finite choice of
instructions. This lets a single run collect the inputs to both loci. -/
private def obtainable (s : Frame M) : Set (Pair ℝ) :=
  {x | ∀ t, Run s t → ∃ u, Run t u ∧ x ∈ u.domain}

private def inputs {P : Type} : Locus P → List P
  | .line a b => [a,b]
  | .circle o a b => [o,a,b]

private theorem supported_iff {P : Type} (S : Set P) (l : Locus P) :
    Supported S l ↔ ∀ p ∈ inputs l, p ∈ S := by
  cases l <;> simp [Supported, inputs]

private theorem gather {s t : Frame M} (run : Run s t) (ps : List (Pair ℝ))
    (can : ∀ p ∈ ps, p ∈ obtainable s) :
    ∃ u, Run t u ∧ ∀ p ∈ ps, p ∈ u.domain := by
  induction ps generalizing t with
  | nil => exact ⟨t,.start,by simp⟩
  | cons p rest ih =>
    obtain ⟨u,tu,hp⟩ := can p List.mem_cons_self t run
    obtain ⟨v,uv,others⟩ := ih (run.append tu) (fun q h => can q (List.mem_cons_of_mem _ h))
    refine ⟨v,tu.append uv,?_⟩
    intro q hq
    rcases List.mem_cons.mp hq with rfl | h
    · exact uv.retains hp
    · exact others q h

private theorem obtainable_closed (s : Frame M) : Closed (obtainable s) := by
  intro l k hl hk ok x hitL hitK t st
  obtain ⟨u,tu,held⟩ := gather st (inputs l ++ inputs k) (by
    intro p hp
    exact (List.mem_append.mp hp).elim ((supported_iff _ l).mp hl p) ((supported_iff _ k).mp hk p))
  have supportL := (supported_iff u.domain l).mpr (fun p h => held p (List.mem_append_left _ h))
  have supportK := (supported_iff u.domain k).mpr (fun p h => held p (List.mem_append_right _ h))
  obtain ⟨a,ha⟩ := held_locus u l supportL
  obtain ⟨b,hb⟩ := held_locus u k supportK
  obtain ⟨i,ia,ib⟩ := (u.can_step a b).mpr (ha ▸ hb ▸ ok)
  refine ⟨i.next,tu.step i,?_⟩
  rw [i.domain_eq, ia, ib, ha, hb]
  exact Or.inr ⟨hitL,hitK⟩

/-- For the same initial creations, the observer reaches exactly the least
classical line-and-circle closure. Each witness is a finite run. -/
theorem reachable_iff (s : Frame M) (x : Pair ℝ) :
    (∃ t, Run s t ∧ x ∈ t.domain) ↔ x ∈ generated s.domain := by
  constructor
  · rintro ⟨t,run,hx⟩ S initial closed
    exact run.within_closed initial closed hx
  · intro hx
    have can : x ∈ obtainable s := hx _ (fun _ h t run => ⟨t,.start,run.retains h⟩) (obtainable_closed s)
    exact can s .start

/-- The starting frame can be produced from the created origin, base end, and
equilateral tip. No public coordinate is supplied to the construction. -/
def seed : Frame Unit :=
  let base := RatioPlane.seedBase
  have h : base.Valid := RatioPlane.Stage.fromGrid_valid _ (Ruler.uniform_valid _ _)
  marked RatioPlane.equilateralSeed (base.third_spec _ _ h).1

theorem seed_domain : seed.domain = {((0,0) : Pair ℝ), (1,0), (0,1)} := by
  ext x
  change (∃ p : Option (Option Unit), seed.pos p = x) ↔ _
  have atPoint (p : seed.Point) (u v : ℚ) (h : RatioPlane.Stage.coords RatioPlane.equilateralSeed p = (u,v)) :
      seed.pos p = ((u : ℝ), (v : ℝ)) := by
    change ((↑(RatioPlane.Stage.coords RatioPlane.equilateralSeed p).1 : ℝ),
      (↑(RatioPlane.Stage.coords RatioPlane.equilateralSeed p).2 : ℝ)) = _
    rw [h]
  have a : seed.pos (some (some ())) = (0,0) := by simpa using atPoint (some (some ())) 0 0 (by decide +kernel)
  have b : seed.pos (some none) = (1,0) := by simpa using atPoint (some none) 1 0 (by decide +kernel)
  have c : seed.pos none = (0,1) := by simpa using atPoint none 0 1 (by decide +kernel)
  simp only [Set.mem_insert_iff, Set.mem_singleton_iff]
  constructor
  · rintro ⟨(_ | (_ | ⟨⟩)),rfl⟩
    · exact Or.inr (Or.inr c)
    · exact Or.inr (Or.inl b)
    · exact Or.inl a
  · rintro (rfl | rfl | rfl)
    · exact ⟨_,a⟩
    · exact ⟨_,b⟩
    · exact ⟨_,c⟩

theorem reachable_from_seed (x : Pair ℝ) :
    (∃ t, Run seed t ∧ x ∈ t.domain) ↔ x ∈ generated {((0,0) : Pair ℝ), (1,0), (0,1)} := by
  rw [reachable_iff, seed_domain]

end Frame
end RelationalSpace.Intersections
