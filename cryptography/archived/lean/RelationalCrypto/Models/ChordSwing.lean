import RelationalCrypto.Models.AffineCollapse
import RelationalCrypto.Observer.ChordSwing

/-! A valid compass opening gives two distinct intersections on the generated
circle. Their orientations are opposite, and reversing a signed swing returns
the original point. Coordinates here interpret the finite observer procedure. -/

open RelationalSpace

namespace RelationalCrypto.ChordSwing
open Intersections AffineCollapse QuadraticTower
noncomputable section

/-- Rotate a radius using the orthogonal basis formed by the radius and its
positive perpendicular, whose length is √3 times the radius. -/
def applyTurn (o y : Pair ℝ) (u v : ℝ) : Pair ℝ :=
  let d := diff y o
  (o.1 + u*d.1 - v*(d.1 + 2*d.2), o.2 + u*d.2 + v*(2*d.1 + d.2))

def radiusBasis (o x : Pair ℝ) (pos : 0 < distanceSq x o) : Triangle ℝ :=
  let d := diff x o
  ⟨o,d,(-(d.1+2*d.2),2*d.1+d.2),by
    have eq : area d (-(d.1+2*d.2),2*d.1+d.2) = 2*distanceSq x o := by
      dsimp [d,area,distanceSq,diff,form]; ring
    rw [eq]; positivity⟩

theorem radiusBasis_place {o x : Pair ℝ} (pos : 0 < distanceSq x o) (p : Pair ℝ) :
    (radiusBasis o x pos).place p = applyTurn o x p.1 p.2 := by
  ext <;> dsimp [radiusBasis,Triangle.place,applyTurn,diff]; ring

theorem radius_turn (o y : Pair ℝ) (u v : ℝ) :
    distanceSq (applyTurn o y u v) o = distanceSq y o * (u^2+3*v^2) := by
  dsimp [distanceSq, form, diff, applyTurn]; ring

theorem chord_turn (o y : Pair ℝ) (u v : ℝ) :
    distanceSq (applyTurn o y u v) y = distanceSq y o * ((u-1)^2+3*v^2) := by
  dsimp [distanceSq, form, diff, applyTurn]; ring

theorem orientation_turn (o y : Pair ℝ) (u v : ℝ) :
    det (diff y o) (diff (applyTurn o y u v) o) = 2*distanceSq y o*v := by
  dsimp [distanceSq, form, diff, det, applyTurn]; ring

theorem compose (o y : Pair ℝ) (a b c d : ℝ) :
    applyTurn o (applyTurn o y a b) c d = applyTurn o y (a*c-3*b*d) (a*d+b*c) := by
  ext <;> dsimp [applyTurn,diff] <;> ring

theorem rigid (o y z : Pair ℝ) {u v : ℝ} (unit : u^2+3*v^2=1) :
    distanceSq (applyTurn o y u v) (applyTurn o z u v) = distanceSq y z := by
  calc
    _ = distanceSq y z * (u^2+3*v^2) := by dsimp [applyTurn,distanceSq,form,diff]; ring
    _ = _ := by rw [unit,mul_one]

theorem undo (o y : Pair ℝ) {u v : ℝ} (unit : u^2+3*v^2=1) :
    applyTurn o (applyTurn o y u v) u (-v) = y := by
  rw [compose,show u*u-3*v*(-v)=1 by linarith only [unit],
    show u*(-v)+v*u=0 by ring]
  ext <;> simp [applyTurn,diff]

/-- D and s are the squared radius and squared compass opening. -/
structure Opening (D s : ℝ) : Prop where
  positive : 0 < s
  belowDiameter : s < 4*D

def cosine (D s : ℝ) := 1-s/(2*D)
def transverse (D s : ℝ) := Real.sqrt ((1-(cosine D s)^2)/3)

theorem Opening.components {D s : ℝ} (h : Opening D s) :
    0 < D ∧ 0 < transverse D s ∧ (cosine D s)^2+3*(transverse D s)^2 = 1 ∧
      2*D*(1-cosine D s) = s := by
  have pos := h.positive
  have high := h.belowDiameter
  have Dpos : 0 < D := by linarith
  have eq : 2*D*(1-cosine D s) = s := by unfold cosine; field_simp; ring
  have c : -1 < cosine D s ∧ cosine D s < 1 := by
    constructor <;> nlinarith only [eq,high,pos,Dpos]
  have r : 0 < (1-(cosine D s)^2)/3 := by nlinarith only [mul_pos (sub_pos.mpr c.2) (show 0 < 1+cosine D s by linarith [c.1])]
  refine ⟨Dpos,Real.sqrt_pos.mpr r,?_,eq⟩
  rw [transverse,Real.sq_sqrt r.le]
  ring

def result (o y : Pair ℝ) (D s : ℝ) (left : Bool) :=
  applyTurn o y (cosine D s) (if left then transverse D s else - transverse D s)

theorem result_spec {D s : ℝ} (h : Opening D s) {o y : Pair ℝ} (hy : distanceSq y o = D) (left : Bool) :
    distanceSq (result o y D s left) o = D ∧ distanceSq (result o y D s left) y = s ∧
      (0 < det (diff y o) (diff (result o y D s left) o) ↔ left = true) := by
  obtain ⟨hD,hv,unit,chord⟩ := h.components
  cases left <;> simp only [result,Bool.false_eq_true,↓reduceIte,radius_turn,chord_turn,orientation_turn,hy,neg_sq]
  all_goals refine ⟨by rw [unit,mul_one],?_,?_⟩
  all_goals first | linear_combination D * unit + chord | simp [hD,hv,le_of_lt,not_lt_of_ge]

/-- The circle equations determine the longitudinal coefficient and the
absolute transverse coefficient in the basis of the input radius. -/
theorem unique_result {D s : ℝ} (h : Opening D s) {o y x : Pair ℝ}
    (hy : distanceSq y o = D) (hx : distanceSq x o = D) (ch : distanceSq x y = s) :
    x = result o y D s (decide (0 < det (diff y o) (diff x o))) := by
  obtain ⟨hD,hv,unit,chord⟩ := h.components
  let d := diff y o
  let t : Triangle ℝ := ⟨o,d,(-(d.1+2*d.2),2*d.1+d.2),by
    have eq : area d (-(d.1+2*d.2),2*d.1+d.2) = 2*distanceSq y o := by
      dsimp [d,area,distanceSq,form,diff]; ring
    rw [eq,hy]; positivity⟩
  let p := t.read x
  have place : applyTurn o y p.1 p.2 = x := by
    convert t.place_read x using 1
    ext <;> dsimp [p,t,Triangle.place,applyTurn,d]; ring
  rw [← place,radius_turn,hy] at hx
  rw [← place,chord_turn,hy] at ch
  have norm : p.1^2+3*p.2^2=1 := mul_left_cancel₀ hD.ne' (hx.trans (mul_one D).symm)
  have c : p.1 = cosine D s := by
    apply mul_left_cancel₀ (a := 2*D) (by positivity)
    linear_combination D * norm - ch + chord
  have sq : p.2^2 = (transverse D s)^2 := by rw [c] at norm; linarith
  have side : det (diff y o) (diff x o) = 2*D*p.2 := by rw [← place,orientation_turn,hy]
  rw [side,← place]
  unfold result
  rw [c]
  rcases sq_eq_sq_iff_eq_or_eq_neg.mp sq with hp | hp
  · simp [hp,hD,hv]
  · simp [hp,not_lt_of_gt (show 0 < 2*D*transverse D s by positivity)]

theorem leftOf_spec (s : Frame M) (o y w : s.Point) :
    leftOf s.ops s.catalog o y w = decide (0 < det (diff (s.pos y) (s.pos o)) (diff (s.pos w) (s.pos o))) := by
  apply Bool.eq_iff_iff.mpr
  rw [decide_eq_true_eq]
  simp [leftOf,s.interp.pos,Frame.pos]

/-- Run the observer's two-circle construction and its oriented branch selection.
The public reference pair chooses either sense relative to the equilateral frame. -/
theorem swing_spec (s : Frame M) (o base forward y p q : s.Point) (positive : Bool)
    (D len : ℝ) (h : Opening D len) (radius : distanceSq (s.pos o) (s.pos base) = D)
    (onCircle : distanceSq (s.pos y) (s.pos o) = D) (chord : distanceSq (s.pos p) (s.pos q) = len) :
    ∃ (i : s.Step) (w : i.next.Point),
      swing s.ops s.catalog o base forward y p q positive = some ⟨i.out,w⟩ ∧
      i.next.pos w = result (s.pos o) (s.pos y) D len (leftOf s.ops s.catalog o base forward == positive) := by
  have Dpos := h.components.1
  have self (a : Pair ℝ) : distanceSq a a = 0 := by simp [distanceSq,form,diff]
  have distinct {a b : Pair ℝ} (ab : 0 < distanceSq a b) : a ≠ b := by
    rintro rfl; simp [self] at ab
  have ok : Admissible ((Locus.circle o o base).map s.pos) ((Locus.circle y p q).map s.pos) :=
    ⟨distinct (radius.trans_gt Dpos), distinct (chord.trans_gt h.positive), Or.inl (distinct (onCircle.trans_gt Dpos))⟩
  obtain ⟨i,il,ir⟩ := (s.can_step _ _).mpr ok
  let left := leftOf s.ops s.catalog o base forward == positive
  let x := result (s.pos o) (s.pos y) D len left
  have hits (z : Pair ℝ) : z ∈ i.out.placed.points.map i.next.pos ↔
      distanceSq z (s.pos o) = D ∧ distanceSq z (s.pos y) = len := by
    rw [i.mem_results_iff,il,ir]; simp [Locus.map,Incident,radius,chord]
  obtain ⟨circle,opening,orient⟩ := result_spec h onCircle left
  obtain ⟨w,hw,atX⟩ := List.mem_map.mp ((hits x).mpr ⟨circle,opening⟩)
  let test (v : i.next.Point) := leftOf i.next.ops i.next.catalog (i.out.placed.old o) (i.out.placed.old y) v == left
  have test_spec (v : i.next.Point) : test v = true ↔
      decide (0 < det (diff (s.pos y) (s.pos o)) (diff (i.next.pos v) (s.pos o))) = left := by
    have side := leftOf_spec i.next (i.out.placed.old o) (i.out.placed.old y) v
    rw [i.old_pos o, i.old_pos y] at side
    simp only [test, beq_iff_eq]
    exact ⟨fun h => side.symm.trans h, fun h => side.trans h⟩
  have yes : test w = true := (test_spec w).mpr (by rw [atX]; exact Bool.eq_iff_iff.mpr (by simpa [x] using orient))
  cases found : i.out.placed.points.find? test with
  | none => exact False.elim (List.find?_eq_none.mp found w hw yes)
  | some v =>
    have mem := List.mem_of_find?_eq_some found
    obtain ⟨hc,hs⟩ := (hits _).mp (List.mem_map.mpr ⟨v,mem,rfl⟩)
    have side := (test_spec v).mp (List.find?_some found)
    have action := i.performed
    rw [il,ir] at action
    refine ⟨i,v,?_,?_⟩
    · simp only [swing,action]
      change (i.out.placed.points.find? test).bind _ = _
      rw [found]; rfl
    · simpa [side] using unique_result h onCircle hc hs

/-- Lemma 1. The Euclidean triangle inequality bounds the chord of a boundary
point and an interior anchor on either of two congruent circles. -/
theorem anchor_opening {o x k : Pair ℝ} {D : ℝ} (hx : distanceSq x o = D)
    (hk : distanceSq k o < D) : Opening D (distanceSq x k) := by
  let d (a b : Pair ℝ) := dist (euclidean a) (euclidean b)
  have square (a b : Pair ℝ) : d a b ^ 2 = distanceSq a b := euclidean_dist_sq a b
  have near : d k o < d x o := (sq_lt_sq₀ dist_nonneg dist_nonneg).mp (by rwa [square,square,hx])
  have ne : x ≠ k := fun eq => (eq ▸ near).false
  have bound := dist_triangle_right (euclidean x) (euclidean k) (euclidean o)
  change d x k ≤ d x o + d k o at bound
  have small : d x k < 2*d x o := by linarith
  constructor
  · exact dir_pos ne.symm
  · rw [← hx,← square,← square]
    nlinarith only [(sq_lt_sq₀ (show 0 ≤ d x k from dist_nonneg)
      (show 0 ≤ 2*d x o by have : 0 ≤ d x o := dist_nonneg; linarith)).mpr small]

theorem result_inverse {D len : ℝ} (h : Opening D len) (o y : Pair ℝ) (left : Bool) :
    result o (result o y D len left) D len (!left) = y := by
  have unit := h.components.2.2.1
  cases left <;> simp only [result,Bool.not_false,Bool.not_true,Bool.false_eq_true,↓reduceIte]
  · simpa using undo o y (v := -transverse D len) (by simpa using unit)
  · exact undo o y unit

/-- The last comparison in the paper's schedule selects the forward candidate.
Both possible choices of orientation have the same strict comparison. -/
theorem quarter_comparison {o y : Pair ℝ} {D len : ℝ} (h : Opening D len)
    (hy : distanceSq y o = D) (left : Bool) :
    let q := applyTurn o y 0 (if left then Real.sqrt (1/3) else -Real.sqrt (1/3))
    distanceSq (result o y D len left) q < distanceSq (result o y D len (!left)) q := by
  have calcDist (a b c d : ℝ) : distanceSq (applyTurn o y a b) (applyTurn o y c d) =
      D*((a-c)^2+3*(b-d)^2) := by rw [← hy]; dsimp [applyTurn,distanceSq,form,diff]; ring
  have product : 0 < D * transverse D len * Real.sqrt (1/3) :=
    mul_pos (mul_pos h.components.1 h.components.2.1) (Real.sqrt_pos.mpr (by norm_num))
  cases left <;> simp only [result,Bool.false_eq_true,Bool.not_false,Bool.not_true,↓reduceIte,calcDist] <;>
    nlinarith only [product]

end
end RelationalCrypto.ChordSwing
