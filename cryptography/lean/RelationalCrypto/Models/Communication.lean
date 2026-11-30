import RelationalCrypto.Observer.Communication
import RelationalSpace.Constructible.GeneratedPlane

/-! Exact reproduction within the recipient's constructed frame. Euclidean
coordinates describe correctness in the model and are never an input to locate. -/

open RelationalSpace

namespace RelationalCrypto.Communication
open Intersections QuadraticTower
variable {C : Type} {A : Arithmetic C} (I : Interpretation A)

/-- Publicly presenting any subset of the points produced in a finite setup
from the shared frame leaves the constructible plane unchanged. -/
theorem public_setup_same_plane {s : Frame Unit} (setup : Frame.Run Frame.seed s)
    (publicPoints : Set (Pair ℝ)) (presented : publicPoints ⊆ s.domain) :
    generated (Frame.seed.domain ∪ publicPoints) = generated Frame.seed.domain := by
  apply Set.Subset.antisymm
  · intro x hx S seedIn closed
    exact hx S (Set.union_subset seedIn (presented.trans (setup.within_closed seedIn closed))) closed
  · intro x hx S contains closed
    exact hx S (Set.subset_union_left.trans contains) closed

private def linearRow (d : Pair ℝ) : Pair ℝ := (d.1+d.1+d.2, d.1+(d.2+d.2))

private theorem row_val (d : Pair C) : coords I (row A d) = linearRow (coords I d) := by
  simp [coords,row,linearRow,I.add]

private theorem det_rows (d e : Pair ℝ) : det (linearRow d) (linearRow e) = 3 * det d e := by
  dsimp [det,linearRow]; ring

private theorem circle_difference (x o b : Pair ℝ) :
    form (diff b o) + (distanceSq x o - distanceSq x b) =
      (linearRow (diff b o)).1 * (diff x o).1 + (linearRow (diff b o)).2 * (diff x o).2 := by
  dsimp [form,diff,distanceSq,linearRow]; ring

private theorem solve_rows (x o u v : Pair ℝ) (h : det u v ≠ 0) :
    let dx := diff x o
    let right := (u.1*dx.1 + u.2*dx.2, v.1*dx.1 + v.2*dx.2)
    (o.1 + det right (u.2,v.2) * (det u v)⁻¹,
      o.2 + det (u.1,v.1) right * (det u v)⁻¹) = x := by
  dsimp only
  have recover {base num dest : ℝ} (eq : num = (dest-base) * det u v) :
      base + num * (det u v)⁻¹ = dest := by
    rw [eq,mul_assoc,mul_inv_cancel₀ h,mul_one]; ring
  apply Prod.ext <;> apply recover <;> dsimp [diff,det] <;> ring

private theorem eq_test (a b : C) : (!nonzero A (sub A a b)) = true ↔ I.val a = I.val b := by
  rw [Bool.not_eq_true', Bool.eq_false_iff, ne_eq, nonzero_iff I, not_ne_iff]
  simp [sub,I.add,I.neg,← sub_eq_add_neg, sub_eq_zero]

/-- Existence for every consistent specification, including a point at a frame
vertex. The unique position can be new to the recipient. -/
theorem locate_exact (o b c : Pair C) (r s t : C) (x : Pair ℝ)
    (frame : det (diff (coords I b) (coords I o)) (diff (coords I c) (coords I o)) ≠ 0)
    (ho : I.val r = distanceSq x (coords I o)) (hb : I.val s = distanceSq x (coords I b))
    (hc : I.val t = distanceSq x (coords I c)) :
    ∃ p, locate A o b c r s t = some p ∧ coords I p = x := by
  let d := delta A b o
  let e := delta A c o
  let u := row A d
  let v := row A e
  let k := wedge A u v
  let right := (A.add (square A d) (sub A r s), A.add (square A e) (sub A r t))
  have hk : I.val k ≠ 0 := by
    simp only [k,u,v,d,e,wedge_val,row_val,coords_delta,det_rows]
    exact mul_ne_zero (by norm_num) frame
  have rhs (z : Pair C) (w : C) (hw : I.val w = distanceSq x (coords I z)) :
      I.val (A.add (square A (delta A z o)) (sub A r w)) =
      (coords I (row A (delta A z o))).1 * (diff x (coords I o)).1 +
      (coords I (row A (delta A z o))).2 * (diff x (coords I o)).2 := by
    simp only [sub, I.add, I.neg, ← sub_eq_add_neg, square_val, row_val, coords_delta, ho, hw, circle_difference]
  let p := (A.add o.1 (A.mul (wedge A right (u.2,v.2)) (A.inv k)),
            A.add o.2 (A.mul (wedge A (u.1,v.1) right) (A.inv k)))
  have atPoint : coords I p = x := by
    have solved := solve_rows x (coords I o) (coords I u) (coords I v) ((wedge_val I u v) ▸ hk)
    change (I.val (A.add _ _), I.val (A.add _ _)) = x
    simp only [I.add, I.mul, I.inv, k, wedge_val]
    change ((coords I o).1 + det (coords I right) ((coords I u).2,(coords I v).2) * _,
      (coords I o).2 + det ((coords I u).1,(coords I v).1) (coords I right) * _) = x
    have sides : coords I right = (_,_) := Prod.ext (rhs b s hb) (rhs c t hc)
    rw [sides]
    exact solved
  have fits (z : Pair C) (w : C) (hw : I.val w = distanceSq x (coords I z)) :
      (!nonzero A (sub A (separation A p z) w)) = true :=
    (eq_test I _ _).mpr (by rw [separation_val,atPoint,hw])
  have yes := (nonzero_iff I k).mpr hk
  refine ⟨p,?_,atPoint⟩
  change (do
    guard (nonzero A k)
    guard ((!nonzero A (sub A (separation A p o) r)) && (!nonzero A (sub A (separation A p b) s)) &&
      (!nonzero A (sub A (separation A p c) t)))
    pure p) = some p
  simp [yes,fits o r ho,fits b s hb,fits c t hc]

variable {M : Type}

def Matches (s : Frame M) (x : Pair ℝ) (ref : Reference s.Point) : Prop :=
  distanceSq (s.pos ref.segment.1) (s.pos ref.segment.2) = distanceSq x (s.pos ref.center)

/-- The recipient returns an actual label at the specified position and preserves
its prior catalog, even when it contains private points unknown to the sender. -/
theorem reproduce_exact (s : Frame M) (a b c : Reference s.Point) (x : Pair ℝ)
    (frame : det (diff (s.pos b.center) (s.pos a.center)) (diff (s.pos c.center) (s.pos a.center)) ≠ 0)
    (ha : Matches s x a) (hb : Matches s x b) (hc : Matches s x c) :
    ∃ out, reproduce s.ops s.catalog a b c = some out ∧
      Function.Injective (coords s.interp ∘ out.stage.address) ∧
      (∀ p, coords s.interp (out.stage.address (out.old p)) = s.pos p) ∧
      coords s.interp (out.stage.address out.point) = x := by
  have radius (z : Reference s.Point) (hz : Matches s x z) :
      s.interp.val (pairSeparation s.ops s.catalog z.segment) = distanceSq x (s.pos z.center) :=
    (separation_val s.interp _ _).trans hz
  obtain ⟨p,read,eq⟩ := locate_exact s.interp _ _ _ _ _ _ x frame (radius a ha) (radius b hb) (radius c hc)
  obtain ⟨inj,keeps,here⟩ := Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) s.catalog p s.unique
  exact ⟨_,by simp [reproduce,read],inj,keeps,here.trans eq⟩

theorem position_unique (s : Frame M) (a b c : Reference s.Point) {x y : Pair ℝ}
    (frame : det (diff (s.pos b.center) (s.pos a.center)) (diff (s.pos c.center) (s.pos a.center)) ≠ 0)
    (xa : Matches s x a) (xb : Matches s x b) (xc : Matches s x c)
    (ya : Matches s y a) (yb : Matches s y b) (yc : Matches s y c) : x = y := by
  obtain ⟨out,h,_,_,hx⟩ := reproduce_exact s a b c x frame xa xb xc
  obtain ⟨other,k,_,_,hy⟩ := reproduce_exact s a b c y frame ya yb yc
  obtain rfl := Option.some.inj (h.symm.trans k)
  exact hx.symm.trans hy

/-- Two observers can set the same compass opening with different pairs of
created endpoints. A line instruction identifies its two defining positions. -/
inductive MatchingLoci : Locus (Pair ℝ) → Locus (Pair ℝ) → Prop where
  | line (a b : Pair ℝ) : MatchingLoci (.line a b) (.line a b)
  | circle (o : Pair ℝ) {a b c d : Pair ℝ} (opening : distanceSq a b = distanceSq c d) :
      MatchingLoci (.circle o a b) (.circle o c d)

private theorem MatchingLoci.incident {l r} (h : MatchingLoci l r) (x : Pair ℝ) :
    Incident l x ↔ Incident r x := by
  cases h with
  | line => rfl
  | circle _ opening => simp only [Incident, opening]

private theorem MatchingLoci.admissible {l k l' k'} (hl : MatchingLoci l l') (hk : MatchingLoci k k') :
    Admissible l k ↔ Admissible l' k' := by
  have zero (a b : Pair ℝ) : distanceSq a b = 0 ↔ a = b := by
    simp only [distanceSq, form_zero_iff, diff_zero_iff]
  cases hl <;> cases hk <;> simp_all only [Admissible, Nondegenerate, ne_eq, ← zero]

/-- Given the public defining positions and openings, the recipient can
execute the same intersection instruction. All returned positions agree,
including both branches when the instruction produces two points. -/
theorem reproduce_intersection {M N : Type} {sender : Frame M} (recipient : Frame N)
    (i : sender.Step) (l k : Locus recipient.Point)
    (left : MatchingLoci (i.left.map sender.pos) (l.map recipient.pos))
    (right : MatchingLoci (i.right.map sender.pos) (k.map recipient.pos)) :
    ∃ j : recipient.Step, j.left = l ∧ j.right = k ∧
      ∀ x, x ∈ i.out.placed.points.map i.next.pos ↔ x ∈ j.out.placed.points.map j.next.pos := by
  have allowed := (sender.can_step i.left i.right).mp ⟨i, rfl, rfl⟩
  obtain ⟨j, jl, jk⟩ := (recipient.can_step l k).mpr ((left.admissible right).mp allowed)
  refine ⟨j, jl, jk, fun x => ?_⟩
  rw [i.mem_results_iff, j.mem_results_iff, jl, jk]
  exact and_congr (left.incident x) (right.incident x)

end RelationalCrypto.Communication
