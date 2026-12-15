import RelationalCrypto.Models.ChordSwing
import RelationalCrypto.Models.Translation
import RelationalCrypto.Recovery

/-! Forms III and IV act on the actual intersection closure. The phase of each
round is determined by two constructed endpoints. The held coordinates supply
the same endpoints when the receiver runs the inverse. -/

open RelationalSpace

namespace RelationalCrypto.CircleCipher
open Intersections ChordSwing
noncomputable section
variable {S : Set (Pair ℝ)}

/-- The forward reference is supplied by the public oriented circle setup. -/
structure Circle (S : Set (Pair ℝ)) where
  center : S
  base : S
  forward : S
  distinct : center ≠ base
  oriented : det (diff base center) (diff forward center) ≠ 0

namespace Circle

def radiusSq (c : Circle S) := distanceSq c.center c.base
def left (c : Circle S) := decide (0 < det (diff c.base c.center) (diff c.forward c.center))

abbrev Boundary (c : Circle S) := {p : S // distanceSq p c.center = c.radiusSq}
abbrev Interior (c : Circle S) := {p : S // distanceSq p c.center < c.radiusSq}

private def oneSwing (closed : Closed S) (c : Circle S) (p q : S)
    (h : Opening c.radiusSq (distanceSq p q)) (left : Bool) (y : c.Boundary) : c.Boundary := by
  let z := result c.center y.val c.radiusSq (distanceSq p q) left
  refine ⟨⟨z,?_⟩,(result_spec h y.property left).1⟩
  have ne (a b : S) (pos : 0 < distanceSq a b) : a.val ≠ b.val := by
    intro eq
    simp [eq,distanceSq,diff,form] at pos
  obtain ⟨hz,hs,_⟩ := result_spec h y.property left
  exact closed (.circle c.center c.center c.base) (.circle y.val p q)
    ⟨c.center.property,c.center.property,c.base.property⟩ ⟨y.val.property,p.property,q.property⟩
    ⟨Subtype.val_injective.ne c.distinct,ne p q h.positive,Or.inl (ne _ _ (y.property.trans_gt h.components.1))⟩ z hz hs

/-- Lemma 2 as a permutation of the constructible circle. Both directions use
the observer swing verified in ChordSwing.swing_spec. -/
def rotation (closed : Closed S) (c : Circle S) (p q : S) (h : Opening c.radiusSq (distanceSq p q)) :
    Equiv.Perm c.Boundary where
  toFun := oneSwing closed c p q h c.left
  invFun := oneSwing closed c p q h (!c.left)
  left_inv y := Subtype.ext (Subtype.ext (result_inverse h c.center y.val.val c.left))
  right_inv y := Subtype.ext (Subtype.ext (by simpa only [oneSwing,Bool.not_not] using result_inverse h c.center y.val.val (!c.left)))

/-- An actual input catalog realizes the forward or inverse permutation by a
finite intersection and branch selection. Its old points survive that step. -/
theorem realizes_rotation (closed : Closed S) (c : Circle S) (p q : S)
    (h : Opening c.radiusSq (distanceSq p q)) (y : c.Boundary) (s : Frame M)
    (o b f a u v : s.Point) (ho : s.pos o = c.center) (hb : s.pos b = c.base)
    (hf : s.pos f = c.forward) (ha : s.pos a = y.val) (hu : s.pos u = p) (hv : s.pos v = q)
    (positive : Bool) :
    ∃ (i : s.Step) (w : i.next.Point),
      swing s.ops s.catalog o b f a u v positive = some ⟨i.out,w⟩ ∧
      (∀ old, i.next.pos (i.out.placed.old old) = s.pos old) ∧
      i.next.pos w = (if positive then rotation closed c p q h y else
        (rotation closed c p q h).symm y).val.val := by
  obtain ⟨i,w,run,hit⟩ := swing_spec s o b f a u v positive c.radiusSq (distanceSq p q) h
    (by rw [ho,hb]; rfl) (by rw [ha,ho]; exact y.property) (by rw [hu,hv])
  refine ⟨i,w,run,i.old_pos,?_⟩
  rw [leftOf_spec,ho,ha,hb,hf] at hit
  cases positive <;> simpa [rotation,oneSwing,left] using hit

def driven (closed : Closed S) (c target : Circle S) (congruent : c.radiusSq = target.radiusSq)
    (k : c.Interior) (x : c.Boundary) : Equiv.Perm target.Boundary :=
  let single := target.rotation closed x.val k.val (congruent ▸ anchor_opening x.property k.property)
  single.trans single

theorem driven_rigid (closed : Closed S) (c target : Circle S) (eq : c.radiusSq = target.radiusSq)
    (k : c.Interior) (x : c.Boundary) (a b : target.Boundary) :
    distanceSq ((driven closed c target eq k x a).val) ((driven closed c target eq k x b).val) =
      distanceSq a.val b.val := by
  have h : Opening target.radiusSq (distanceSq x.val k.val) := eq ▸ anchor_opening x.property k.property
  have unit := h.components.2.2.1
  have scalar : (cosine target.radiusSq (distanceSq x.val k.val))^2 +
      3*(if target.left then transverse target.radiusSq (distanceSq x.val k.val)
         else -transverse target.radiusSq (distanceSq x.val k.val))^2 = 1 := by split <;> simpa using unit
  dsimp only [driven,Equiv.trans_apply,rotation,Equiv.coe_fn_mk,oneSwing,result]
  rw [rigid _ _ _ scalar,rigid _ _ _ scalar]

def transport (closed : Closed S) (a b : Circle S) (eq : a.radiusSq = b.radiusSq) (z : a.Boundary) : b.Boundary :=
  ⟨Translation.encrypt closed a.center b.center z.val,by
    apply Eq.trans _ (z.property.trans eq)
    dsimp [Translation.encrypt,along,diff,distanceSq,form]; ring⟩

/-- The modulating midpoint lies strictly inside by the triangle inequality.
It cannot be the center, since its two endpoints have unequal radii. -/
def modulate (closed : Closed S) (c : Circle S) (k : c.Interior) (w : c.Boundary) : c.Interior := by
  let m := directedPoint k.val w.val (1/2)
  have hm := midpoint_interpretation k.val w.val
  let O := euclidean c.center
  let K := euclidean k.val
  let W := euclidean w.val
  have near : dist K O < dist W O := (sq_lt_sq₀ dist_nonneg dist_nonneg).mp (by
    simp only [K,W,O,euclidean_dist_sq,w.property]; exact k.property)
  have mid : dist (euclidean m) O < dist W O := by
    rw [show euclidean m = midpoint ℝ K W from hm]
    have bound := dist_midpoint_midpoint_le K W O O
    rw [midpoint_self] at bound
    linarith
  exact ⟨⟨m,midpoint_mem closed k.val.property w.val.property⟩,by
    apply LT.lt.trans_eq _ w.property
    rw [← euclidean_dist_sq,← euclidean_dist_sq]
    exact (sq_lt_sq₀ dist_nonneg dist_nonneg).mpr mid⟩

theorem modulate_noncentral (closed : Closed S) (c : Circle S) (k : c.Interior) (w : c.Boundary) :
    (modulate closed c k w).val ≠ c.center := by
  intro bad
  have center := congrArg (fun p : S => euclidean p.val) bad
  change euclidean (directedPoint k.val w.val (1/2)) = euclidean c.center at center
  rw [midpoint_interpretation] at center
  have tie : dist (euclidean k.val) (euclidean c.center) = dist (euclidean w.val) (euclidean c.center) := by
    rw [← center,dist_comm (euclidean k.val),dist_comm (euclidean w.val),dist_midpoint_left,dist_midpoint_right]
  have eq := congrArg (fun r : ℝ => r^2) tie
  simp only [euclidean_dist_sq,w.property] at eq
  exact k.property.ne eq

theorem modulate_injective (closed : Closed S) (c : Circle S) (k k' : c.Interior) (w w' : c.Boundary) :
    (modulate closed c k w = modulate closed c k w' ↔ w = w') ∧
    (modulate closed c k w = modulate closed c k' w ↔ k = k') := by
  have midpoint_eq (a b a' b' : Pair ℝ) (eq : directedPoint a b (1/2) = directedPoint a' b' (1/2)) :
      a.1 + b.1 = a'.1 + b'.1 ∧ a.2 + b.2 = a'.2 + b'.2 := by
    obtain ⟨h,j⟩ := Prod.ext_iff.mp eq
    dsimp [directedPoint,along,diff] at h j; constructor <;> linarith
  constructor <;> refine ⟨fun eq => ?_,fun eq => by cases eq; rfl⟩
  all_goals
    have coords := midpoint_eq _ _ _ _ (congrArg (fun i : c.Interior => i.val.val) eq)
    exact Subtype.ext (Subtype.ext (Prod.ext (by linarith [coords.1]) (by linarith [coords.2])))

theorem transport_injective (closed : Closed S) (a b : Circle S) (eq : a.radiusSq = b.radiusSq) :
    Function.Injective (transport closed a b eq) := by
  intro x y h
  have translated := congrArg (fun p : b.Boundary => Translation.encrypt closed b.center a.center p.val) h
  exact Subtype.ext (by simpa [transport,Translation.decrypt] using translated)

end Circle

/-- A fixed driver specifies a bijection on the moving component. -/
def updateRight (law : X → Equiv.Perm Y) : Equiv.Perm (X × Y) where
  toFun p := (p.1,law p.1 p.2)
  invFun p := (p.1,(law p.1).symm p.2)
  left_inv p := by simp
  right_inv p := by simp

def updateLeft (law : Y → Equiv.Perm X) : Equiv.Perm (X × Y) where
  toFun p := (law p.2 p.1,p.2)
  invFun p := ((law p.2).symm p.1,p.2)
  left_inv p := by simp
  right_inv p := by simp

namespace Circle
variable (closed : Closed S) (a b c : Circle S)

def typeI (eq : a.radiusSq = b.radiusSq) (k : a.Interior) :=
  updateRight (driven closed a b eq k)

def typeII (eq : b.radiusSq = a.radiusSq) (k : b.Interior) :=
  updateLeft (driven closed b a eq k)

/-- The first two rounds preserve the chord between the second components
of any two inputs sharing their first component. -/
theorem twoRound_chord (eq : a.radiusSq = b.radiusSq) (k : a.Interior) (j : b.Interior)
    (x : a.Boundary) (y z : b.Boundary) :
    let E := (typeI closed a b eq k).trans (typeII closed a b eq.symm j)
    distanceSq (E (x,y)).2.val (E (x,z)).2.val = distanceSq y.val z.val :=
  driven_rigid closed a b eq k x y z

def typeA (ab : a.radiusSq = b.radiusSq) (ca : c.radiusSq = a.radiusSq) (k : a.Interior) :
    Equiv.Perm (a.Boundary × b.Boundary × c.Boundary) where
  toFun | (x,y,z) => (x,driven closed a b ab (modulate closed a k (transport closed c a ca z)) x y,z)
  invFun | (x,y,z) => (x,(driven closed a b ab (modulate closed a k (transport closed c a ca z)) x).symm y,z)
  left_inv p := by rcases p with ⟨x,y,z⟩; simp
  right_inv p := by rcases p with ⟨x,y,z⟩; simp

def typeB (bc : b.radiusSq = c.radiusSq) (ab : a.radiusSq = b.radiusSq) (k : b.Interior) :
    Equiv.Perm (a.Boundary × b.Boundary × c.Boundary) where
  toFun | (x,y,z) => (x,y,driven closed b c bc (modulate closed b k (transport closed a b ab x)) y z)
  invFun | (x,y,z) => (x,y,(driven closed b c bc (modulate closed b k (transport closed a b ab x)) y).symm z)
  left_inv p := by rcases p with ⟨x,y,z⟩; simp
  right_inv p := by rcases p with ⟨x,y,z⟩; simp

def typeC (ca : c.radiusSq = a.radiusSq) (bc : b.radiusSq = c.radiusSq) (k : c.Interior) :
    Equiv.Perm (a.Boundary × b.Boundary × c.Boundary) where
  toFun | (x,y,z) => (driven closed c a ca (modulate closed c k (transport closed b c bc y)) z x,y,z)
  invFun | (x,y,z) => ((driven closed c a ca (modulate closed c k (transport closed b c bc y)) z).symm x,y,z)
  left_inv p := by rcases p with ⟨x,y,z⟩; simp
  right_inv p := by rcases p with ⟨x,y,z⟩; simp

/-- Theorems 3 and 4. Each supplied anchor designates a round of the given
type. The receiver applies its two reverse swings in reverse round order. -/
theorem decrypt_chain (ab : a.radiusSq = b.radiusSq)
    (keys : List (a.Interior ⊕ b.Interior)) (p : a.Boundary × b.Boundary) :
    let rounds := keys.map (Sum.elim (typeI closed a b ab) (typeII closed a b ab.symm))
    Recovery.run (Recovery.inverse rounds) (Recovery.run rounds p) = p := Recovery.inverse_run ..

theorem decrypt_modulated_chain (ab : a.radiusSq = b.radiusSq) (bc : b.radiusSq = c.radiusSq)
    (keys : List (a.Interior ⊕ (b.Interior ⊕ c.Interior))) (p : a.Boundary × b.Boundary × c.Boundary) :
    let ca := (ab.trans bc).symm
    let rounds := keys.map (Sum.elim (typeA closed a b c ab ca)
      (Sum.elim (typeB closed a b c bc ab) (typeC closed a b c ca bc)))
    Recovery.run (Recovery.inverse rounds) (Recovery.run rounds p) = p := Recovery.inverse_run ..

theorem distinct_nonces (ca : c.radiusSq = a.radiusSq) (k : a.Interior)
    (x : a.Boundary) (y : b.Boundary) {z z' : c.Boundary} (ne : z ≠ z')
    (rs : List (Equiv.Perm (a.Boundary × b.Boundary × c.Boundary))) :
    modulate closed a k (transport closed c a ca z) ≠ modulate closed a k (transport closed c a ca z') ∧
      Recovery.run rs (x,y,z) ≠ Recovery.run rs (x,y,z') := by
  constructor
  · exact fun eq => ne (transport_injective closed c a ca ((modulate_injective closed a k k _ _).1.mp eq))
  · intro eq
    have inv := congrArg (Recovery.run (Recovery.inverse rs)) eq
    simp only [Recovery.inverse_run] at inv
    exact ne (congrArg (fun p => p.2.2) inv)

end Circle
end
end RelationalCrypto.CircleCipher
