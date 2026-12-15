import RelationalCrypto.Models.PositionRecord
import RelationalSpace.Breakpoints.Archimedean
import RelationalCrypto.Observer.AffineFrame
import RelationalSpace.Constructible.CoordinateField
import Mathlib.Algebra.Order.Field.Subfield

/-! Rigidity of an ordered affine frame for Theorem 1. All field arguments
interpret the generated plane of space §4.2. -/
open RelationalSpace

namespace RelationalCrypto.AffineCollapse
open Intersections
variable {F : Type} [Field F]

def area (u v : F × F) := u.1 * v.2 - u.2 * v.1

/-- The determinant convention includes identical lines and zero
displacements. The latter contribute tautologies. -/
def PreservesDirections (f : F × F → F × F) :=
  ∀ a b c d, area (b-a) (d-c) = 0 → area (f b-f a) (f d-f c) = 0

private theorem field_map (K : Subfield ℝ) (roots : SqrtClosed K) (f : K →+* K) (x : K) : f x = x := by
  have mono : StrictMono f := by
    intro a b ab
    let t : K := ⟨Real.sqrt ((b:ℝ)-a), roots _ (K.sub_mem b.property a.property) (by exact sub_nonneg.mpr ab.le)⟩
    have square : b-a = t*t := Subtype.ext (Real.mul_self_sqrt (by exact sub_nonneg.mpr ab.le)).symm
    have nz : t ≠ 0 := fun z => (sub_ne_zero.mpr ab.ne') (by simpa [z] using square)
    have positive := mul_self_pos.mpr (show f t ≠ 0 by simpa using f.injective.ne nz)
    have value := congrArg f square
    rw [map_mul, map_sub] at value
    exact sub_pos.mp (value.trans_gt positive)
  by_contra different
  rcases lt_or_gt_of_ne different with lower | higher
  · obtain ⟨q,hq,hx⟩ := exists_rat_btwn (show ((f x : K) : ℝ) < (x : ℝ) from lower)
    have first : f x < (q : K) := by exact_mod_cast hq
    have second : (q : K) < x := by exact_mod_cast hx
    exact (mono second).not_ge (by simpa using first.le)
  · obtain ⟨q,hx,hq⟩ := exists_rat_btwn (show (x : ℝ) < ((f x : K) : ℝ) from higher)
    have first : x < (q : K) := by exact_mod_cast hx
    have second : (q : K) < f x := by exact_mod_cast hq
    exact (mono first).not_ge (by simpa using second.le)

/-- A map preserving parallel directions and fixing a noncollinear ordered
frame is the identity. No continuity or linearity of the unknown map is assumed. -/
theorem fixed_frame (K : Subfield ℝ) (roots : SqrtClosed K) (f : K × K → K × K)
    (preserve : PreservesDirections f)
    (origin : f (0,0) = (0,0)) (horizontal : f (1,0) = (1,0)) (vertical : f (0,1) = (0,1))
    (p : K × K) : f p = p := by
  let h (x : K) := (f (x,0)).1
  let v (x : K) := (f (0,x)).2
  have split (x y : K) : f (x,y) = (h x,v y) := by
    have hx := preserve (0,0) (0,1) (x,0) (x,y) (by simp [area])
    have hy := preserve (0,0) (1,0) (0,y) (x,y) (by simp [area])
    rw [origin,vertical] at hx
    rw [origin,horizontal] at hy
    apply Prod.ext
    · symm; simpa [area,h,sub_eq_zero] using hx
    · simpa [area,v,sub_eq_zero] using hy
  have unit : h 1 = 1 := by simp [h,horizontal]
  have zero : h 0 = 0 := by simp [h,origin]
  have vu : v 1 = 1 := by simp [v,vertical]
  have diag (x : K) : v x = h x := by
    have eq := preserve (0,0) (1,1) (0,0) (x,x) (by simp [area])
    rw [origin,split,split,unit,vu] at eq
    simpa [area,sub_eq_zero] using eq
  have components (x y : K) : f (x,y) = (h x,h y) := by rw [split,diag]
  have add (x y : K) : h (x+y) = h x + h y := by
    have eq := preserve (0,0) (1,1) (x,0) (x+y,y) (by simp [area])
    simp [components,area,zero,unit] at eq
    linear_combination -eq
  have mul (x y : K) : h (x*y) = h x * h y := by
    have eq := preserve (0,0) (1,y) (0,0) (x,x*y) (by simp [area,mul_comm])
    simp [components,area,zero,unit] at eq
    linear_combination eq
  let φ : K →+* K := { toFun := h, map_one' := unit, map_zero' := zero, map_mul' := mul, map_add' := add }
  have identity (x : K) : h x = x := field_map K roots φ x
  obtain ⟨x,y⟩ := p
  simp [components,identity]

/-- The two vectors are the displacements from the first known point to
the other two. A frame requires a noncollinear triple. -/
structure Triangle (F : Type) [Field F] where
  base : F × F
  u : F × F
  v : F × F
  independent : area u v ≠ 0

namespace Triangle
variable (s : Triangle F)

def place (p : F × F) : F × F :=
  (s.base.1 + p.1*s.u.1 + p.2*s.v.1, s.base.2 + p.1*s.u.2 + p.2*s.v.2)

def read (p : F × F) : F × F :=
  (area (p-s.base) s.v / area s.u s.v, area s.u (p-s.base) / area s.u s.v)

theorem place_read (p : F × F) : s.place (s.read p) = p := by
  ext <;> dsimp [place,read] <;> field_simp [s.independent] <;> dsimp [area] <;> ring

theorem read_place (p : F × F) : s.read (s.place p) = p := by
  ext <;> dsimp [place,read] <;> field_simp [s.independent] <;> dsimp [area] <;> ring

theorem place_area (a b c d : F × F) :
    area (s.place b - s.place a) (s.place d - s.place c) = area s.u s.v * area (b-a) (d-c) := by
  dsimp [area,place]; ring

theorem read_preserves : PreservesDirections s.read := by
  intro a b c d h
  have eq := s.place_area (s.read a) (s.read b) (s.read c) (s.read d)
  simp only [place_read, h] at eq
  exact (mul_eq_zero.mp eq.symm).resolve_left s.independent

end Triangle

/-- With a known noncollinear input and output frame, transfer the target's
two output coefficients back to the input frame. This uses no query to the
unknown map after the given pairs. -/
theorem reconstruct (K : Subfield ℝ) (roots : SqrtClosed K) (f : K × K → K × K)
    (preserve : PreservesDirections f) (input output : Triangle K)
    (base : f (input.place (0,0)) = output.place (0,0))
    (first : f (input.place (1,0)) = output.place (1,0))
    (second : f (input.place (0,1)) = output.place (0,1)) (cipher : K × K) :
    ∀ m, f m = cipher ↔ m = input.place (output.read cipher) := by
  let g := output.read ∘ f ∘ input.place
  have parallel : PreservesDirections g := by
    intro a b c d h
    apply output.read_preserves
    apply preserve
    rw [input.place_area,h,mul_zero]
  have fixed := fixed_frame K roots g parallel (by simp [g,base,Triangle.read_place])
    (by simp [g,first,Triangle.read_place]) (by simp [g,second,Triangle.read_place])
  have formula (m : K × K) : output.read (f m) = input.read m := by
    simpa [g,Triangle.place_read] using fixed (input.read m)
  intro m
  constructor
  · rintro rfl
    rw [formula,input.place_read]
  · rintro rfl
    have inv := formula (input.place (output.read cipher))
    rw [input.read_place] at inv
    simpa [Triangle.place_read] using congrArg output.place inv

/-- The comparison on lines in space §4.2 gives precisely the direction hypothesis
used above when the corresponding endpoints are distinct. -/
theorem domain_directions {S : Set (Pair ℝ)} (closed : Closed S) (f : S → S)
    (preserves : ∀ a b c d : S, a ≠ b → c ≠ d → f a ≠ f b → f c ≠ f d →
      domainParallel a b c d → domainParallel (f a) (f b) (f c) (f d))
    (a b c d : S) (parallel : det (diff b a) (diff d c) = 0) :
    det (diff (f b) (f a)) (diff (f d) (f c)) = 0 := by
  by_cases ab : f a = f b
  · simp [ab, det, diff]
  by_cases cd : f c = f d
  · simp [cd, det, diff]
  have x : a ≠ b := fun h => ab (congrArg f h)
  have y : c ≠ d := fun h => cd (congrArg f h)
  exact (domainParallel_iff closed ab cd).mp (preserves a b c d x y ab cd ((domainParallel_iff closed x y).mpr parallel))

def Triple.triangle (s : Triple (F × F)) (h : area (s.first-s.base) (s.second-s.base) ≠ 0) :
    Triangle F := ⟨s.base, s.first-s.base, s.second-s.base, h⟩

/-- The record program creates or reuses exactly the reconstructed point.
Every existing point retains its position. -/
theorem reconstructPoint_spec (s : Frame M) (plain cipher : Triple s.Point) (target : s.Point)
    (hp : area (s.pos plain.first - s.pos plain.base) (s.pos plain.second - s.pos plain.base) ≠ 0)
    (hc : area (s.pos cipher.first - s.pos cipher.base) (s.pos cipher.second - s.pos cipher.base) ≠ 0) :
    let out := reconstructPoint s.ops s.catalog plain cipher target
    let value := coords s.interp ∘ out.stage.address
    Function.Injective value ∧ (∀ p, value (out.old p) = s.pos p) ∧
      value out.point = ((plain.map s.pos).triangle hp).place (((cipher.map s.pos).triangle hc).read (s.pos target)) := by
  apply And.intro
  · exact (Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) _ _ s.unique).1
  constructor
  · exact (Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) _ _ s.unique).2.1
  · refine (Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) _ _ s.unique).2.2.trans ?_
    simp only [placeCoefficients, coefficients, Triple.map, coords_at, coords_delta, s.interp.mul, s.interp.inv, wedge_val]
    ext <;> dsimp [Triangle.place, Triangle.read, Triple.triangle, Triple.map, Frame.pos, along, diff, area, det]
        <;> ring

private theorem wordMarks_pos (mark : M) (w : List Communication.Token) : 0 < (wordMarks mark w).length := by
  induction w with
  | nil => simp [wordMarks]
  | cons t w ih => cases t <;> simp [wordMarks]; omega

/-- Separate finite position presentations reach different endpoints. Neither
lengths nor their binary arithmetic are supplied to the observer. -/
theorem wordMarks_injective (mark : M) (w v : List Communication.Token) :
    (wordMarks mark w).length = (wordMarks mark v).length ↔ w = v := by
  constructor
  · induction w generalizing v with
    | nil =>
      cases v with
      | nil => simp
      | cons t rest =>
        have pos := wordMarks_pos mark rest
        cases t <;> intro eq <;> simp only [wordMarks,List.length_cons,List.length_nil,List.length_append] at eq <;> omega
    | cons t rest ih =>
      cases v with
      | nil =>
        have pos := wordMarks_pos mark rest
        cases t <;> intro eq <;> simp only [wordMarks,List.length_cons,List.length_nil,List.length_append] at eq <;> omega
      | cons t' rest' =>
        cases t <;> cases t' <;> simp [wordMarks] <;> intro eq <;>
          first | exact ih _ (by omega) | omega
  · rintro rfl; rfl

/-- The observer can actually obtain the encoded endpoint on any held base
in the ordered seed coordinates, using its public position procedure. -/
theorem rulerEncoding_spec (s : Frame M) (o u x : s.Point)
    (hx : s.pos x ∈ generated Frame.seed.domain) :
    ∃ word out, Communication.PositionMessage.sendPosition s.ops (s.catalog.address x) = some word ∧
      rulerEncoding s.ops s.catalog o u x = some out ∧ ∃ p ∈ out.points,
      coords s.interp (out.stage.address p) =
        directedPoint (s.pos o) (s.pos u) ((wordMarks s.catalog.mark word).length : ℝ) := by
  obtain ⟨word, sent, _⟩ := Communication.PositionMessage.exchange s Frame.seed x hx
    (some none) none (by intro e; cases e)
  let ms := wordMarks s.catalog.mark word
  refine ⟨word,copiesAlong s.ops s.catalog o u ms,sent,by simp [rulerEncoding,sent,ms],?_⟩
  have positive := wordMarks_pos s.catalog.mark word
  change 0 < ms.length at positive
  change ∃ p ∈ (copiesAlong s.ops s.catalog o u ms).points, _ = directedPoint _ _ (ms.length : ℝ)
  cases h : ms with
  | nil => simp [h] at positive
  | cons m tail =>
    simpa using s.copied_endpoint o u tail m

/-- In the seed-generated plane, distinct points can be sent to distinct
ruler points. For the forward incidence tests, all lines through two images
then coincide. The mathematical witness uses the proved countability of finite
observer runs. -/
theorem into_one_line :
    let S := generated Frame.seed.domain
    ∃ f : S → S, Function.Injective f ∧ ∀ p, (f p).val.2 = 0 := by
  let S := generated Frame.seed.domain
  let : Countable S := Frame.seed.generated_countable.to_subtype
  obtain ⟨index, inj⟩ := exists_injective_nat S
  have seed : Frame.seed.domain ⊆ S := fun _ hx _ inside _ => inside hx
  rw [Frame.seed_domain] at seed
  have o := seed (by simp : ((0,0) : Pair ℝ) ∈ _)
  have u := seed (by simp : ((1,0) : Pair ℝ) ∈ _)
  have onRuler (n : ℕ) : ((n,0) : Pair ℝ) ∈ S := by
    simpa [directedPoint,along,diff] using rational_ruler_mem (generated_closed _) o u (n : ℚ)
  let f (p : S) : S := ⟨_,onRuler (index p)⟩
  refine ⟨f, ?_, fun _ => rfl⟩
  intro p q eq
  apply inj
  have e : (index p : ℝ) = (index q : ℝ) := congrArg (fun x : S => x.val.1) eq
  exact_mod_cast e

theorem one_line_preserves {S : Set (Pair ℝ)} (closed : Closed S) (f : S → S)
    (inj : Function.Injective f) (onLine : ∀ p, (f p).val.2 = 0) :
    (∀ a b x, a ≠ b → f x ∈ domainLine (f a) (f b)) ∧
    ∀ a b c d, a ≠ b → c ≠ d → domainParallel (f a) (f b) (f c) (f d) := by
  constructor
  · intro a b x ab
    apply (domainLine_iff_incident closed (inj.ne ab) _).mpr
    simp [Incident,det,diff,onLine]
  · intro a b c d ab cd
    apply (domainParallel_iff closed (inj.ne ab) (inj.ne cd)).mpr
    simp [det,diff,onLine]

/-- Swapping two points outside the sample keeps all sampled outputs and
changes the preimage of the chosen target. Both maps still send all points
injectively into the same line. -/
theorem one_line_ambiguity {S : Set (Pair ℝ)} (f : S → S) (inj : Function.Injective f)
    (axis : ∀ p, (f p).val.2 = 0) (known : Set S) {x y : S} (different : x ≠ y)
    (hx : x ∉ known) (hy : y ∉ known) :
    ∃ g : S → S, Function.Injective g ∧ (∀ p, (g p).val.2 = 0) ∧ (∀ p ∈ known, g p = f p) ∧
      g y = f x ∧ g x ≠ f x := by
  classical
  refine ⟨f ∘ Equiv.swap x y, inj.comp (Equiv.swap x y).injective, fun p => axis _, ?_, ?_, ?_⟩
  · intro p held
    have px : p ≠ x := fun e => hx (e ▸ held)
    have py : p ≠ y := fun e => hy (e ▸ held)
    simp [Equiv.swap_apply_of_ne_of_ne px py]
  · simp
  · simpa using inj.ne different.symm

end RelationalCrypto.AffineCollapse
