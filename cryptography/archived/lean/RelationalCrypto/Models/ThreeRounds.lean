import RelationalCrypto.Models.CircleCipher
import RelationalCrypto.Observer.ThreeRoundProbe

/-! The completed chosen-query identity of Proposition 2. Rotations and their
transfer between two held points are verified on the constructible circles. -/

open RelationalSpace

namespace RelationalCrypto.CircleCipher
open Intersections ChordSwing AffineCollapse
noncomputable section
variable {S : Set (Pair ℝ)}

private theorem faithful {o x : Pair ℝ} (pos : 0 < distanceSq x o) {a b c d : ℝ}
    (h : applyTurn o x a b = applyTurn o x c d) : (a,b) = (c,d) := by
  let t := radiusBasis o x pos
  exact Function.LeftInverse.injective t.read_place (by simpa only [t,radiusBasis_place] using h)

namespace Circle

private theorem positive (c : Circle S) : 0 < c.radiusSq :=
  dir_pos (Subtype.val_injective.ne c.distinct).symm

def IsTurn (c : Circle S) (e : Equiv.Perm c.Boundary) :=
  ∃ a b : ℝ, ∀ y : c.Boundary, (e y).val.val = applyTurn c.center y.val a b

theorem driven_turn (closed : Closed S) (c t : Circle S) (eq : c.radiusSq = t.radiusSq)
    (k : c.Interior) (x : c.Boundary) : t.IsTurn (driven closed c t eq k x) := by
  let a := cosine t.radiusSq (distanceSq x.val k.val)
  let b := if t.left then transverse t.radiusSq (distanceSq x.val k.val) else -transverse t.radiusSq (distanceSq x.val k.val)
  exact ⟨a*a-3*b*b,a*b+b*a,fun y => compose t.center y.val a b a b⟩

theorem turns_commute {c : Circle S} {e f : Equiv.Perm c.Boundary}
    (he : c.IsTurn e) (hf : c.IsTurn f) (p : c.Boundary) : e (f p) = f (e p) := by
  obtain ⟨a,b,he⟩ := he
  obtain ⟨u,v,hf⟩ := hf
  apply Subtype.ext; apply Subtype.ext
  rw [he,hf,hf,he,compose,compose]
  congr 1 <;> ring

theorem turn_determined {c : Circle S} {e f : Equiv.Perm c.Boundary} (he : c.IsTurn e)
    (hf : c.IsTurn f) (x : c.Boundary) (h : e x = f x) : e = f := by
  obtain ⟨a,b,ha⟩ := he
  obtain ⟨u,v,hu⟩ := hf
  have eq := congrArg (fun p : c.Boundary => p.val.val) h
  change (e x).val.val = (f x).val.val at eq
  rw [ha,hu] at eq
  obtain ⟨rfl,rfl⟩ := Prod.mk.inj (faithful (x.property.trans_gt c.positive) eq)
  apply Equiv.ext
  intro y
  exact Subtype.ext (Subtype.ext ((ha y).trans (hu y).symm))

/-- Transfer a rotation of a circle by reproducing its compass opening at the
new point. This includes identity and half-turn displacements. -/
def transfer (closed : Closed S) (c : Circle S) (a b x : c.Boundary) : c.Boundary := by
  let t := radiusBasis c.center a.val (a.property.trans_gt c.positive)
  let p := t.read b.val
  let w := applyTurn c.center x.val p.1 p.2
  refine ⟨⟨w,?_⟩,?_⟩
  all_goals
    have hb : applyTurn c.center a.val p.1 p.2 = b.val := (radiusBasis_place _ _).symm.trans (t.place_read b.val)
    have unit : p.1^2+3*p.2^2 = 1 := by
      have eq := radius_turn c.center a.val p.1 p.2
      rw [hb,b.property,a.property] at eq
      exact mul_left_cancel₀ c.positive.ne' (eq.symm.trans (mul_one _).symm)
    have onC : distanceSq w c.center = c.radiusSq := by
      rw [show w = _ from rfl,radius_turn,unit,mul_one,x.property]
  · by_cases same : a = b
    · have normal : applyTurn c.center a.val 1 0 = a.val := by ext <;> simp [applyTurn,diff]
      have pars := Prod.mk.inj (faithful (a.property.trans_gt c.positive) (hb.trans ((congrArg (fun z : c.Boundary => z.val.val) same).symm.trans normal.symm)))
      have stays : w = x.val := by simp [w,pars.1,pars.2,applyTurn,diff]
      simpa only [stays] using x.val.property
    · have xne : x.val.val ≠ c.center.val := by
        intro heq
        have pos := x.property.trans_gt c.positive
        simp [heq,distanceSq,form,diff] at pos
      have ch := chord_turn c.center a.val p.1 p.2
      rw [hb,a.property] at ch
      refine closed (.circle c.center c.center c.base) (.circle x.val b.val a.val)
        ⟨c.center.property,c.center.property,c.base.property⟩ ⟨x.val.property,b.val.property,a.val.property⟩
        ⟨Subtype.val_injective.ne c.distinct,fun e => same (Subtype.ext (Subtype.ext e.symm)),Or.inl xne⟩ w onC ?_
      change distanceSq (applyTurn c.center x.val p.1 p.2) x.val = _
      rw [ch,chord_turn,x.property]
  · exact onC

/-- The observer's coefficient transfer returns exactly the rotation
specified by the two given boundary positions, at any point on the circle. -/
theorem placeTransfer_spec (closed : Closed S) (c : Circle S) (a b x : c.Boundary)
    (s : Frame M) (o u v z : s.Point) (ho : s.pos o = c.center) (hu : s.pos u = a.val)
    (hv : s.pos v = b.val) (hz : s.pos z = x.val) :
    let placed := ThreeRoundProbe.placeTransfer s.ops s.catalog o u v z
    let pos := coords s.interp ∘ placed.stage.address
    (∀ old, pos (placed.old old) = s.pos old) ∧ pos placed.point = (transfer closed c a b x).val.val := by
  let base := ThreeRoundProbe.radialFrame s.ops (s.catalog.address o) (s.catalog.address u)
  let target := ThreeRoundProbe.radialFrame s.ops (s.catalog.address o) (s.catalog.address z)
  let p := coefficients s.ops base (s.catalog.address v)
  obtain ⟨_,old,value⟩ := Catalog.insert_spec (coords s.interp) _ (same_iff s.interp) s.catalog
    (placeCoefficients s.ops target p) s.unique
  refine ⟨old,value.trans ?_⟩
  have frame (i : s.Point) : coords s.interp
      (ThreeRoundProbe.radialFrame s.ops (s.catalog.address o) (s.catalog.address i)).second =
      applyTurn (s.pos o) (s.pos i) 0 1 := by
    simp only [ThreeRoundProbe.radialFrame, coords_at,s.interp.one]
    ext <;> dsimp [Frame.pos,coords,along,applyTurn,delta,diff,QuadraticTower.sub] <;>
      simp [s.interp.add,s.interp.neg] <;> ring
  let t := radiusBasis c.center a.val (a.property.trans_gt c.positive)
  have coeff : coords s.interp p = t.read b.val := by
    change (s.interp.val p.1,s.interp.val p.2) = _
    simp only [p,coefficients,s.interp.mul,s.interp.inv,wedge_val,coords_delta]
    let d := diff (s.pos u) (s.pos o)
    let e := diff (coords s.interp base.second) (s.pos o)
    let v' := diff (s.pos v) (s.pos o)
    change (det v' e * (det d e)⁻¹, det d v' * (det d e)⁻¹) = _
    have normal (o z : Pair ℝ) : diff (applyTurn o z 0 1) o =
        (-((diff z o).1+2*(diff z o).2),2*(diff z o).1+(diff z o).2) := by
      ext <;> dsimp [applyTurn,diff] <;> ring
    simp only [v',d,e,base,frame,ho,hu,hv,normal,t,radiusBasis,Triangle.read,div_eq_mul_inv]
    rfl
  change coords s.interp (placeCoefficients s.ops target p) =
    applyTurn c.center x.val (t.read b.val).1 (t.read b.val).2
  rw [← coeff]
  simp only [placeCoefficients,coords_at,coords_delta]
  change along (along (s.pos o) (diff (s.pos z) (s.pos o)) _) (diff (coords s.interp target.second) (s.pos o)) _ = _
  rw [show coords s.interp target.second = _ from frame z,ho,hz]
  ext <;> dsimp [coords,applyTurn,along,diff] <;> ring

theorem transfer_source (closed : Closed S) (c : Circle S) (a b : c.Boundary) :
    transfer closed c a b a = b := by
  apply Subtype.ext; apply Subtype.ext
  exact (radiusBasis_place _ _).symm.trans ((radiusBasis _ _ _).place_read b.val)

theorem transfer_eq_turn (closed : Closed S) {c : Circle S} {e : Equiv.Perm c.Boundary}
    (he : c.IsTurn e) {a b : c.Boundary} (hit : e a = b) (x : c.Boundary) :
    transfer closed c a b x = e x := by
  obtain ⟨u,v,he⟩ := he
  let t := radiusBasis c.center a.val (a.property.trans_gt c.positive)
  let p := t.read b.val
  have how : applyTurn c.center a.val p.1 p.2 = b.val := (radiusBasis_place _ _).symm.trans (t.place_read b.val)
  have pars := Prod.mk.inj (faithful (a.property.trans_gt c.positive) (how.trans
    ((congrArg (fun z : c.Boundary => z.val.val) hit).symm.trans (he a))))
  apply Subtype.ext; apply Subtype.ext
  change applyTurn c.center x.val p.1 p.2 = _
  rw [pars.1,pars.2,he]

theorem transfer_commute (closed : Closed S) {c : Circle S} {e : Equiv.Perm c.Boundary}
    (he : c.IsTurn e) (a b x : c.Boundary) :
    transfer closed c a b (e x) = e (transfer closed c a b x) := by
  obtain ⟨u,v,he⟩ := he
  let t := radiusBasis c.center a.val (a.property.trans_gt c.positive)
  let p := t.read b.val
  apply Subtype.ext; apply Subtype.ext
  change applyTurn c.center (e x).val p.1 p.2 = _
  rw [he,he]
  change applyTurn _ (applyTurn _ _ _ _) _ _ = applyTurn _ (applyTurn _ _ _ _) _ _
  rw [compose,compose]; congr 1 <;> ring

theorem transfer_chord (closed : Closed S) (c : Circle S) (a b x : c.Boundary) :
    distanceSq (transfer closed c a b x).val x.val = distanceSq b.val a.val := by
  let t := radiusBasis c.center a.val (a.property.trans_gt c.positive)
  let p := t.read b.val
  have how : applyTurn c.center a.val p.1 p.2 = b.val := (radiusBasis_place _ _).symm.trans (t.place_read b.val)
  change distanceSq (applyTurn c.center x.val p.1 p.2) x.val = _
  rw [← how,chord_turn,chord_turn,x.property,a.property]

/-- A second center distinct from the circle center has at most two boundary points at any given distance.
At a tangent there is just one. -/
theorem distance_fiber (c : Circle S) (k : S) (off : k ≠ c.center) (x y z : c.Boundary)
    (xy : distanceSq x.val k = distanceSq y.val k)
    (xz : distanceSq x.val k = distanceSq z.val k) : x = y ∨ x = z ∨ y = z := by
  let D := distanceSq k c.center
  have pos : 0 < D := dir_pos (Subtype.val_injective.ne off).symm
  let t := radiusBasis c.center k pos
  let read (w : c.Boundary) := t.read w.val
  have locate (w : c.Boundary) : applyTurn c.center k (read w).1 (read w).2 = w.val :=
    (radiusBasis_place _ _).symm.trans (t.place_read w.val)
  have inj : Function.Injective read := fun w v eq => Subtype.ext (Subtype.ext (by
    rw [← locate w,← locate v,eq]))
  have fiber (w : c.Boundary) (h : distanceSq x.val k = distanceSq w.val k) :
      read w = read x ∨ read w = ((read x).1,-(read x).2) := by
    have rad (v : c.Boundary) : D*((read v).1^2+3*(read v).2^2) = c.radiusSq :=
      (radius_turn ..).symm.trans ((congrArg (fun j => distanceSq j c.center) (locate v)).trans v.property)
    have ch (v : c.Boundary) : D*(((read v).1-1)^2+3*(read v).2^2) = distanceSq v.val k :=
      (chord_turn ..).symm.trans (congrArg (fun j => distanceSq j k) (locate v))
    have radial := (rad w).trans (rad x).symm
    have chord := (ch w).trans (h.symm.trans (ch x).symm)
    have ax : (read w).1 = (read x).1 := by
      apply mul_left_cancel₀ (a := 2*D) (by positivity)
      linear_combination radial - chord
    have r := mul_left_cancel₀ pos.ne' radial
    rw [ax] at r
    have sq : (read w).2^2 = (read x).2^2 := by linarith only [r]
    rcases sq_eq_sq_iff_eq_or_eq_neg.mp sq with h | h
    · exact Or.inl (Prod.ext ax h)
    · exact Or.inr (Prod.ext ax h)
  rcases fiber y xy with h | h
  · exact Or.inl (inj h).symm
  rcases fiber z xz with j | j
  · exact Or.inr (Or.inl (inj j).symm)
  · exact Or.inr (Or.inr (inj (h.trans j.symm)))

theorem anchor_fiber (c : Circle S) (k : c.Interior) (off : k.val ≠ c.center) (x y z : c.Boundary)
    (xy : distanceSq x.val k.val = distanceSq y.val k.val)
    (xz : distanceSq x.val k.val = distanceSq z.val k.val) : x = y ∨ x = z ∨ y = z :=
  distance_fiber c k.val off x y z xy xz

/-- Two successive forward swings through a strictly positive subdiameter
chord determine their opening. Squaring a rotation here is injective because
both unsquared angles lie in the same open semicircle. -/
theorem double_opening {c : Circle S} (x : c.Boundary) {s t : ℝ}
    (hs : Opening c.radiusSq s) (ht : Opening c.radiusSq t)
    (eq : result c.center (result c.center x.val c.radiusSq s c.left) c.radiusSq s c.left =
      result c.center (result c.center x.val c.radiusSq t c.left) c.radiusSq t c.left) : s = t := by
  let D := c.radiusSq
  let a := cosine D s
  let b := transverse D s
  let u := cosine D t
  let v := transverse D t
  have aa : a^2+3*b^2=1 := hs.components.2.2.1
  have uu : u^2+3*v^2=1 := ht.components.2.2.1
  have bp : 0 < b := hs.components.2.1
  have vp : 0 < v := ht.components.2.1
  let B := if c.left then b else -b
  let V := if c.left then v else -v
  change applyTurn _ (applyTurn _ _ a B) a B = applyTurn _ (applyTurn _ _ u V) u V at eq
  rw [compose,compose] at eq
  obtain ⟨lon,cross⟩ := Prod.mk.inj (faithful (x.property.trans_gt c.positive) eq)
  have sq : a^2 = u^2 ∧ b^2 = v^2 := by
    cases side : c.left <;> simp [B,V,side] at lon <;> constructor <;> nlinarith only [lon,aa,uu]
  have bv := (sq_eq_sq₀ bp.le vp.le).mp sq.2
  have bv' : B = V := by simp [B,V,bv]
  have vn : V ≠ 0 := by cases side : c.left <;> simp [V,side,vp.ne']
  rw [bv'] at cross
  have au : a=u := by apply mul_right_cancel₀ (b := V) vn; linarith only [cross]
  exact (hs.components.2.2.2).symm.trans ((congrArg (fun v => 2*D*(1-v)) au).trans ht.components.2.2.2)

/-- An admissible positive double swing never returns to its starting point. -/
theorem driven_ne_start (closed : Closed S) (b a : Circle S) (ba : b.radiusSq = a.radiusSq)
    (j : b.Interior) (z : b.Boundary) (x : a.Boundary) : driven closed b a ba j z x ≠ x := by
  let s := distanceSq z.val j.val
  have op : Opening a.radiusSq s := ba ▸ anchor_opening z.property j.property
  let u := cosine a.radiusSq s
  let v := if a.left then transverse a.radiusSq s else -transverse a.radiusSq s
  have unit : u^2+3*v^2 = 1 := by dsimp [u,v]; split <;> simpa using op.components.2.2.1
  have nv : v ≠ 0 := by dsimp [v]; split <;> simp [op.components.2.1.ne']
  intro eq
  have turn : applyTurn a.center (applyTurn a.center x.val u v) u v = x.val.val :=
    congrArg (fun p : a.Boundary => p.val.val) eq
  have idturn : applyTurn a.center x.val 1 0 = x.val.val := by ext <;> simp [applyTurn,diff]
  rw [compose] at turn
  have coeff := congrArg Prod.fst (faithful (x.property.trans_gt a.positive) (turn.trans idturn.symm))
  change u*u-3*v*v = 1 at coeff
  nlinarith only [coeff,unit,sq_pos_of_ne_zero nv]

variable (closed : Closed S) (a b : Circle S) (ab : a.radiusSq = b.radiusSq)
    (k : a.Interior) (j : b.Interior) (l : a.Interior)

def threeRounds := ((typeI closed a b ab k).trans (typeII closed a b ab.symm j)).trans (typeI closed a b ab l)

/-- One forward reply distinguishes the three-round family from the identity.
Only the middle round moves the first coordinate. Its double swing has no fixed point. -/
theorem threeRounds_moves_first (x : a.Boundary) (y : b.Boundary) :
    (threeRounds closed a b ab k j l (x,y)).1 ≠ x :=
  driven_ne_start closed b a ab.symm j (driven closed a b ab k x y) x

/-- Three distinct second coordinates always supply a usable pair of first
outputs for an honest chain when the middle anchor is off-center. -/
theorem preliminary (off : j.val ≠ b.center) (x : a.Boundary) (y z w : b.Boundary)
    (yz : y ≠ z) (yw : y ≠ w) (zw : z ≠ w) :
    let E := threeRounds closed a b ab k j l
    (E (x,y)).1 ≠ (E (x,z)).1 ∨ (E (x,y)).1 ≠ (E (x,w)).1 := by
  let F := driven closed a b ab k x
  let G := driven closed b a ab.symm j
  have opening (p : b.Boundary) : Opening a.radiusSq (distanceSq p.val j.val) :=
    ab.symm ▸ anchor_opening p.property j.property
  change G (F y) x ≠ G (F z) x ∨ G (F y) x ≠ G (F w) x
  by_contra! same
  have length {u v : b.Boundary} (h : G (F u) x = G (F v) x) :
      distanceSq (F u).val j.val = distanceSq (F v).val j.val :=
    double_opening x (opening _) (opening _) (congrArg (fun p : a.Boundary => p.val.val) h)
  rcases anchor_fiber b j off (F y) (F z) (F w) (length same.1) (length same.2) with h | h | h
  · exact yz (F.injective h)
  · exact yw (F.injective h)
  · exact zw (F.injective h)

/-- The inverse query recovers the first coordinate by transferring exactly
the observed oriented displacement. It follows that the two chords are tied. -/
theorem completed_identity (x : a.Boundary) (y₁ y₂ : b.Boundary) :
    let E := threeRounds closed a b ab k j l
    let ⟨u₁,_⟩ := E (x,y₁)
    let ⟨u₂,v₂⟩ := E (x,y₂)
    let x₃ := (E.symm (u₂,transfer closed b y₂ y₁ v₂)).1
    x₃ = transfer closed a u₁ u₂ x ∧ distanceSq x₃.val x.val = distanceSq u₂.val u₁.val := by
  let F := driven closed a b ab k x
  let G := driven closed b a ab.symm j
  let H := driven closed a b ab l
  let u₁ := G (F y₁) x
  let u₂ := G (F y₂) x
  let v₂ := H u₂ (F y₂)
  have undoLast : (H u₂).symm (transfer closed b y₂ y₁ v₂) = F y₁ := by
    apply (H u₂).injective
    rw [Equiv.apply_symm_apply]
    dsimp only [v₂]
    rw [transfer_commute closed (driven_turn ..),transfer_commute closed (driven_turn ..),transfer_source]
  have first : (G ((H u₂).symm (transfer closed b y₂ y₁ v₂))).symm u₂ = transfer closed a u₁ u₂ x := by
    rw [undoLast]
    apply (G (F y₁)).injective
    rw [Equiv.apply_symm_apply,← transfer_commute closed (driven_turn ..),show G (F y₁) x = u₁ from rfl,transfer_source]
  exact ⟨first,(congrArg (fun w : a.Boundary => distanceSq w.val x.val) first).trans (transfer_chord closed a u₁ u₂ x)⟩

/-- Three publicly constructible, distinct boundary points. -/
theorem public_probes (closed : Closed S) (c : Circle S) : ∃ y a b : c.Boundary, y ≠ a ∧ y ≠ b ∧ a ≠ b := by
  let o := c.center.val
  let r := c.base.val
  have ne : o ≠ r := Subtype.val_injective.ne c.distinct
  obtain ⟨h₁,h₂⟩ := tips_mem closed c.center.property c.base.property ne
  let y : c.Boundary := ⟨c.base,by dsimp [radiusSq,distanceSq,diff,form]; ring⟩
  let a : c.Boundary := ⟨⟨firstTip o r,h₁⟩,by dsimp [radiusSq,o,r,firstTip,distanceSq,form,diff]; ring⟩
  let b : c.Boundary := ⟨⟨secondTip o r,h₂⟩,by dsimp [radiusSq,o,r,secondTip,distanceSq,form,diff]; ring⟩
  have det₁ : det (diff r o) (diff (firstTip o r) o) = distanceSq r o := by dsimp [det,diff,firstTip,distanceSq,form]; ring
  have det₂ : det (diff r o) (diff (secondTip o r) o) = -distanceSq r o := by dsimp [det,diff,secondTip,distanceSq,form]; ring
  let orientation (v : c.Boundary) := det (diff r o) (diff v.val o)
  have h₀ : orientation y = 0 := by dsimp [orientation,y,r,det]; ring
  have positive : 0 < distanceSq r o := dir_pos ne
  have first : 0 < orientation a := det₁.trans_gt positive
  have last : orientation b < 0 := det₂.trans_lt (neg_neg_of_pos positive)
  exact ⟨y,a,b,fun eq => by rw [← eq,h₀] at first; exact lt_irrefl _ first,
    fun eq => by rw [← eq,h₀] at last; exact lt_irrefl _ last,
    fun eq => by rw [← eq] at last; exact lt_asymm first last⟩

end Circle
end
end RelationalCrypto.CircleCipher

namespace RelationalCrypto.ThreeRoundProbe
open CircleCipher Intersections

def run (E : Equiv.Perm P) : Query P → Bool
  | .done value => value
  | .forward p next => run E (next (E p))
  | .inverse p next => run E (next (E.symm p))

/-- The two bounds count forward and inverse calls separately, on every possible
path, independently of the responses and the geometric inspection costs. -/
def Within : Query P → ℕ → ℕ → Prop
  | .done _, _, _ => True
  | .forward _ next, f+1, i => ∀ p, Within (next p) f i
  | .inverse _ next, f, i+1 => ∀ p, Within (next p) f i
  | _, _, _ => False

theorem query_bound (same : X → X → Bool) (mx : X → X → X → X) (my : Y → Y → Y → Y)
    (x : X) (y a b : Y) : Within (procedure same mx my x y a b) 3 1 := by
  simp only [procedure,Within]
  intro first candidate
  split
  · intro last; dsimp only; split <;> simp [Within]
  · simp [Within]

variable {S : Set (Pair ℝ)} (closed : Closed S) (a b : Circle S)

noncomputable def test (x : a.Boundary) (y z w : b.Boundary) : Query (a.Boundary × b.Boundary) := by
  classical
  exact procedure (fun x y => decide (x=y)) (Circle.transfer closed a) (Circle.transfer closed b) x y z w

theorem family_passes (ab : a.radiusSq = b.radiusSq) (k : a.Interior) (j : b.Interior) (l : a.Interior)
    (off : j.val ≠ b.center) (x : a.Boundary) (y z w : b.Boundary) (yz : y ≠ z) (yw : y ≠ w) (zw : z ≠ w) :
    run (Circle.threeRounds closed a b ab k j l) (test closed a b x y z w) = true := by
  classical
  let E := Circle.threeRounds closed a b ab k j l
  have preliminary := Circle.preliminary closed a b ab k j l off x y z w yz yw zw
  have pass (q : b.Boundary) := (Circle.completed_identity closed a b ab k j l x y q).1
  change run E _ = true
  simp only [test,procedure,run,decide_eq_true_eq]
  by_cases eq : (E (x,y)).1 = (E (x,z)).1
  · have ne : (E (x,y)).1 ≠ (E (x,w)).1 := preliminary.resolve_left (not_not_intro eq)
    rw [ite_eq_left eq,run,ite_eq_right (by simpa using ne),run,run]
    exact decide_eq_true (pass w)
  · rw [ite_eq_right eq,run,run]
    exact decide_eq_true (pass z)

/-- The identity bijection violates the preliminary test on the three actual
forward calls. It gives a concrete outsider even without reaching an inverse. -/
theorem outsider_fails (x : a.Boundary) (y z w : b.Boundary) :
    run (Equiv.refl _) (test closed a b x y z w) = false := by
  classical
  simp [test,procedure,run]

end RelationalCrypto.ThreeRoundProbe
