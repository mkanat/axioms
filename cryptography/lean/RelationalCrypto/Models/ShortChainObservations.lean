import RelationalCrypto.Models.ThreeRounds
import RelationalCrypto.Models.CircleTests

/-! When three known pairs determine the anchors of one or two elementary
rounds, or of a single modulated A–B–C block. The references in the tests
depend only on presented positions. -/
open RelationalSpace
namespace RelationalCrypto.ShortChain
open Intersections CircleCipher ChordSwing
noncomputable section

abbrev P := Pair ℝ
def TriangleOf (p : Fin 3 → P) := det (diff (p 2) (p 0)) (diff (p 1) (p 0)) ≠ 0

private theorem three_distances {p : Fin 3 → P} (triangle : TriangleOf p) {k l : P}
    (eq : ∀ i, distanceSq (p i) k = distanceSq (p i) l) : k = l := by
  let u := diff (p 1) (p 0)
  let v := diff (p 2) (p 0)
  let X := 2*(k.1-l.1)+(k.2-l.2)
  let Y := (k.1-l.1)+2*(k.2-l.2)
  have row (i : Fin 3) : (diff (p i) (p 0)).1*X + (diff (p i) (p 0)).2*Y = 0 := by
    dsimp [diff,X,Y]
    have hi := eq i
    have ho := eq 0
    dsimp [distanceSq,form,diff] at hi ho
    linear_combination ho - hi
  have first : u.1*X+u.2*Y = 0 := row 1
  have second : v.1*X+v.2*Y = 0 := row 2
  have nz : det v u ≠ 0 := triangle
  have hx : det v u * X = 0 := by dsimp [det]; linear_combination u.2*second - v.2*first
  have hy : det v u * Y = 0 := by dsimp [det]; linear_combination v.1*first - u.1*second
  have x := (mul_eq_zero.mp hx).resolve_left nz
  have y := (mul_eq_zero.mp hy).resolve_left nz
  apply Prod.ext <;> dsimp [X,Y] at x y <;> linarith

variable {S : Set P} (closed : Closed S)

/-- The intermediate point can be identified using only the start, end and
public orientation. Its distance from the start gives the private opening. -/
theorem opening_from_transition {a b : Circle S} (ab : a.radiusSq = b.radiusSq)
    (k : a.Interior) (x : a.Boundary) (y : b.Boundary) :
    let out := Circle.driven closed a b ab k x y
    let fits := fun z : b.Boundary =>
      distanceSq z.val y.val = distanceSq z.val out.val ∧
      (0 < det (diff y.val b.center) (diff z.val b.center) ↔ b.left = true)
    ∃ z, fits z ∧ distanceSq z.val y.val = distanceSq x.val k.val ∧
      ∀ w, fits w → w = z := by
  intro out fits
  have op : Opening b.radiusSq (distanceSq x.val k.val) := ab ▸ anchor_opening x.property k.property
  let z := Circle.rotation closed b x.val k.val op y
  have swap (u v : P) : distanceSq u v = distanceSq v u := by dsimp [distanceSq,form,diff]; ring
  have first := result_spec op y.property b.left
  have last : distanceSq out.val z.val = distanceSq x.val k.val := (result_spec op z.property b.left).2.1
  have tie : distanceSq z.val y.val = distanceSq z.val out.val :=
    first.2.1.trans (last.symm.trans (swap _ _))
  have away := Circle.driven_ne_start closed a b ab k x y
  have distinct : y.val.val ≠ out.val.val := fun eq => away (Subtype.ext (Subtype.ext eq.symm))
  let turn := det (diff y.val b.center) (diff z.val b.center)
  have turn_ne : turn ≠ 0 := by
    change det _ (diff (result _ _ _ _ _) _) ≠ 0
    rw [result,orientation_turn,y.property]
    apply mul_ne_zero
    · exact mul_ne_zero (by norm_num) op.components.1.ne'
    · split <;> simp [op.components.2.1.ne']
  refine ⟨z,⟨tie,first.2.2⟩,first.2.1,?_⟩
  intro w hw
  have col : ¬TriangleOf ![b.center.val,z.val.val,w.val.val] := by
    intro triangle
    apply distinct
    apply three_distances triangle
    intro i
    fin_cases i
    · exact (swap _ _).trans (y.property.trans (out.property.symm.trans (swap _ _)))
    · exact tie
    · exact hw.1
  have nz : diff z.val b.center ≠ (0,0) := by
    intro zero
    have eq := (diff_zero_iff _ _).mp zero
    have pos := z.property.trans_gt op.components.1
    simp [eq,distanceSq,form,diff] at pos
  have line : det (diff w.val b.center) (diff z.val b.center) = 0 := by simpa [TriangleOf] using col
  obtain ⟨t,at_t⟩ := (line_param nz b.center w.val).mp line
  have scale : distanceSq (along b.center (diff z.val b.center) t) b.center =
      t^2 * distanceSq z.val b.center := by dsimp [distanceSq,form,along,diff]; ring
  have unit : t^2 = 1 := by
    have radius := w.property
    rw [at_t,scale,z.property] at radius
    exact mul_right_cancel₀ op.components.1.ne' (radius.trans (one_mul _).symm)
  rcases sq_eq_one_iff.mp unit with one|neg
  · apply Subtype.ext; apply Subtype.ext
    rw [at_t,one]; ext <;> simp [along,diff]
  · have flipped : det (diff y.val b.center) (diff w.val b.center) = -turn := by
      rw [at_t,neg]; dsimp [turn,det,along,diff]; ring
    have side := hw.2.trans first.2.2.symm
    change _ ↔ 0 < turn at side
    rw [flipped] at side
    rcases lt_or_gt_of_ne turn_ne with lt|gt
    · linarith [side.mp (neg_pos.mpr lt)]
    · linarith [side.mpr gt]

private theorem opening_eq {a b : Circle S} (ab : a.radiusSq = b.radiusSq)
    {k l : a.Interior} (x : a.Boundary) (y : b.Boundary)
    (eq : Circle.driven closed a b ab k x y = Circle.driven closed a b ab l x y) :
    distanceSq x.val k.val = distanceSq x.val l.val :=
  Circle.double_opening y (ab ▸ anchor_opening x.property k.property)
    (ab ▸ anchor_opening x.property l.property) (congrArg (fun z : b.Boundary => z.val.val) eq)

theorem anchor_determined {a b : Circle S} (ab : a.radiusSq = b.radiusSq)
    (x : Fin 3 → a.Boundary) (y : Fin 3 → b.Boundary) (triangle : TriangleOf (fun i => (x i).val.val))
    {k l : a.Interior} (observed : ∀ i, Circle.driven closed a b ab k (x i) (y i) =
      Circle.driven closed a b ab l (x i) (y i)) : k = l :=
  Subtype.ext (Subtype.ext (three_distances triangle fun i => opening_eq closed ab _ _ (observed i)))

theorem two_round_anchors {a b : Circle S} (ab : a.radiusSq = b.radiusSq)
    (p : Fin 3 → a.Boundary × b.Boundary) (k k' : a.Interior) (l l' : b.Interior) :
    let run := fun j h => (Circle.typeI closed a b ab j).trans (Circle.typeII closed a b ab.symm h)
    let out := fun i => run k l (p i)
    TriangleOf (fun i => (p i).1.val.val) → TriangleOf (fun i => (out i).2.val.val) →
    (∀ i, out i = run k' l' (p i)) → k = k' ∧ l = l' := by
  intro run out hx hy same
  have first := anchor_determined closed ab (fun i => (p i).1) (fun i => (p i).2) hx
    (fun i => congrArg Prod.snd (same i))
  subst k'
  exact ⟨rfl,anchor_determined closed ab.symm (fun i => (out i).2) (fun i => (p i).1) hy
    (fun i => congrArg Prod.fst (same i))⟩

/-- Reflect the transported modulator across the driver. This is a public
geometric construction once both positions have been presented. -/
def reference {d m : Circle S} (md : m.radiusSq = d.radiusSq) (x : d.Boundary) (z : m.Boundary) :=
  directedPoint (Circle.transport closed m d md z).val x.val 2

private theorem modulated_anchor {d t m : Circle S} (dt : d.radiusSq = t.radiusSq) (md : m.radiusSq = d.radiusSq)
    (x : Fin 3 → d.Boundary) (y : Fin 3 → t.Boundary) (z : Fin 3 → m.Boundary)
    {k l : d.Interior} (noncol : TriangleOf (fun i => reference closed md (x i) (z i)))
    (same : ∀ i, Circle.driven closed d t dt (Circle.modulate closed d k (Circle.transport closed m d md (z i))) (x i) (y i) =
      Circle.driven closed d t dt (Circle.modulate closed d l (Circle.transport closed m d md (z i))) (x i) (y i)) : k = l := by
  apply Subtype.ext; apply Subtype.ext; apply three_distances noncol
  intro i
  have lengths := opening_eq closed dt _ _ (same i)
  let w := (Circle.transport closed m d md (z i)).val.val
  have mid (h : d.Interior) :
      distanceSq (reference closed md (x i) (z i)) h.val = 4 * distanceSq (x i).val (directedPoint h.val w (1/2)) := by
    dsimp [reference,w,directedPoint,along,diff,distanceSq,form]; ring
  rw [mid k,mid l]
  exact congrArg (4 * ·) lengths

variable {a b c : Circle S} (ab : a.radiusSq = b.radiusSq) (bc : b.radiusSq = c.radiusSq)
abbrev Keys (a b c : Circle S) := a.Interior × b.Interior × c.Interior
abbrev State (a b c : Circle S) := a.Boundary × b.Boundary × c.Boundary

def block (k : Keys a b c) : Equiv.Perm (State a b c) :=
  let ca := (ab.trans bc).symm
  ((Circle.typeA closed a b c ab ca k.1).trans (Circle.typeB closed a b c bc ab k.2.1)).trans
    (Circle.typeC closed a b c ca bc k.2.2)

def Spanning (p q : Fin 3 → State a b c) :=
  TriangleOf (fun i => reference closed (ab.trans bc).symm (p i).1 (p i).2.2) ∧
  TriangleOf (fun i => reference closed ab (q i).2.1 (p i).1) ∧
  TriangleOf (fun i => reference closed bc (q i).2.2 (q i).2.1)

theorem block_determined (p : Fin 3 → State a b c) (k l : Keys a b c)
    (span : Spanning closed ab bc p (fun i => block closed ab bc k (p i)))
    (same : ∀ i, block closed ab bc k (p i) = block closed ab bc l (p i)) : k = l := by
  rcases k with ⟨ka,kb,kc⟩
  rcases l with ⟨la,lb,lc⟩
  let q := fun i => block closed ab bc (ka,kb,kc) (p i)
  obtain ⟨ha,hb,hc⟩ := span
  have ea := modulated_anchor closed ab (ab.trans bc).symm (fun i => (p i).1) (fun i => (p i).2.1)
    (fun i => (p i).2.2) ha (fun i => congrArg (fun z : State a b c => z.2.1) (same i))
  change ka = la at ea
  subst la
  have eb := modulated_anchor closed bc ab (fun i => (q i).2.1) (fun i => (p i).2.2)
    (fun i => (p i).1) hb (fun i => congrArg (fun z : State a b c => z.2.2) (same i))
  change kb = lb at eb
  subst lb
  have ec := modulated_anchor closed (ab.trans bc).symm bc (fun i => (q i).2.2) (fun i => (p i).1)
    (fun i => (q i).2.1) hc (fun i => congrArg Prod.fst (same i))
  exact Prod.ext rfl (Prod.ext rfl ec)

private theorem circle_triangle (d : Circle S) (p : Fin 3 → d.Boundary)
    (distinct : Function.Injective p) : TriangleOf (fun i => (p i).val.val) := by
  let x := (p 0).val.val
  let y := (p 1).val.val
  let z := (p 2).val.val
  have inj : Function.Injective (fun i => (p i).val.val) :=
    fun _ _ eq => distinct (Subtype.ext (Subtype.ext eq))
  have xy : x ≠ y := inj.ne (by decide : (0:Fin 3) ≠ 1)
  have xz : z ≠ x := inj.ne (by decide : (2:Fin 3) ≠ 0)
  have yz : z ≠ y := inj.ne (by decide : (2:Fin 3) ≠ 1)
  intro col
  obtain ⟨t,hit⟩ := (line_param (fun h => xy ((diff_zero_iff _ _).mp h).symm) x z).mp col
  have quadratic : distanceSq (along x (diff y x) t) d.center =
      (1-t)*distanceSq x d.center+t*distanceSq y d.center+t*(t-1)*distanceSq x y := by
    dsimp [distanceSq,form,along,diff]; ring
  have onZ : distanceSq z d.center = d.radiusSq := (p 2).property
  rw [hit,quadratic,(show distanceSq x d.center = _ from (p 0).property),
    (show distanceSq y d.center = _ from (p 1).property)] at onZ
  have zero : t*(t-1)*distanceSq x y = 0 := by linarith
  have pos : 0 < distanceSq x y := dir_pos xy.symm
  rcases mul_eq_zero.mp ((mul_eq_zero.mp zero).resolve_right pos.ne') with h|h
  · exact xz (by rw [hit,h]; simp [along])
  · exact yz (by rw [hit,sub_eq_zero.mp h]; simp [along,diff])

private theorem outside (setup : Set P) (d : Circle (generated (Frame.seed.domain ∪ setup)))
    (forbidden : Finset d.Boundary) : ∃ x, x ∉ forbidden := by
  classical
  let base : d.Boundary := ⟨d.base,AngularSwing.circle_radius d⟩
  let distTo (x : d.Boundary) := dist (euclidean x.val) (euclidean base.val)
  have lower (f : Finset d.Boundary) : ∃ ε : ℝ, 0 < ε ∧ ∀ x ∈ f, x ≠ base → ε ≤ distTo x := by
    induction f using Finset.induction_on with
    | empty => exact ⟨1,by norm_num,by simp⟩
    | @insert x f _ ih =>
      obtain ⟨ε,hε,le⟩ := ih
      by_cases eq : x = base
      · exact ⟨ε,hε,by simpa [eq] using le⟩
      · have pos : 0 < distTo x := dist_pos.mpr fun h => eq (Subtype.ext (Subtype.ext (euclidean_injective h)))
        refine ⟨min ε (distTo x),lt_min hε pos,fun y hy ne => ?_⟩
        rcases Finset.mem_insert.mp hy with rfl|mem
        · exact min_le_right _ _
        · exact (min_le_left _ _).trans (le y mem ne)
  obtain ⟨ε,pos,le⟩ := lower forbidden
  obtain ⟨w,ne,near⟩ := AngularSwing.nearby_boundary setup d base pos
  exact ⟨w,fun hw => near.not_ge (le w hw ne)⟩

private theorem distinct_openings (setup : Set P) (d : Circle (generated (Frame.seed.domain ∪ setup)))
    (k : d.Interior) (off : k.val ≠ d.center) :
    ∃ y : Fin 3 → d.Boundary, Function.Injective (fun i => distanceSq (y i).val k.val) := by
  classical
  let f (x : d.Boundary) := distanceSq x.val k.val
  have finite (x : d.Boundary) : Set.Finite {w | f w = f x} := by
    by_cases second : ∃ y, y ≠ x ∧ f y = f x
    · obtain ⟨y,ne,tie⟩ := second
      apply ((Set.finite_singleton y).insert x).subset
      intro w hw
      rcases d.anchor_fiber k off x y w tie.symm (Eq.symm hw) with h|h|h
      · exact False.elim (ne h.symm)
      · simp [← h]
      · simp [← h]
    · apply (Set.finite_singleton x).subset
      exact fun w hw => by by_contra ne; exact second ⟨w,ne,hw⟩
  let a : d.Boundary := ⟨d.base,AngularSwing.circle_radius d⟩
  obtain ⟨b,hb⟩ := outside setup d (finite a).toFinset
  obtain ⟨c,hc⟩ := outside setup d ((finite a).union (finite b)).toFinset
  have ba : f b ≠ f a := by simpa using hb
  have bottom : f c ≠ f a ∧ f c ≠ f b := by simpa [not_or] using hc
  refine ⟨![a,b,c],?_⟩
  change Function.Injective (fun i : Fin 3 => f (![a,b,c] i))
  intro i j eq
  fin_cases i <;> fin_cases j <;> simp_all [Ne.symm]

/-- The two triangles required at depth two can occur together for every key.
Choose each second input by undoing its first round at the desired second output. -/
theorem two_round_transcript (setup : Set P) (a b : Circle (generated (Frame.seed.domain ∪ setup)))
    (ab : a.radiusSq = b.radiusSq) (k : a.Interior) (l : b.Interior) :
    let cl := generated_closed (Frame.seed.domain ∪ setup)
    let run := (Circle.typeI cl a b ab k).trans (Circle.typeII cl a b ab.symm l)
    ∃ p : Fin 3 → a.Boundary × b.Boundary,
      TriangleOf (fun i => (p i).1.val.val) ∧ TriangleOf (fun i => (run (p i)).2.val.val) := by
  intro cl run
  have triple (d : Circle (generated (Frame.seed.domain ∪ setup))) :
      ∃ v : Fin 3 → d.Boundary, Function.Injective v := by
    classical
    let first : d.Boundary := ⟨d.base,AngularSwing.circle_radius d⟩
    obtain ⟨second,fresh⟩ := outside setup d {first}
    obtain ⟨third,newest⟩ := outside setup d {first,second}
    simp only [Finset.mem_insert,Finset.mem_singleton,not_or] at fresh newest
    refine ⟨![first,second,third],?_⟩
    intro i j eq
    fin_cases i <;> fin_cases j <;> simp_all [Ne.symm]
  obtain ⟨x,hx⟩ := triple a
  obtain ⟨y,hy⟩ := triple b
  let first i := Circle.driven cl a b ab k (x i)
  refine ⟨fun i => (x i,(first i).symm (y i)),circle_triangle a x hx,?_⟩
  change TriangleOf (fun i => ((first i) ((first i).symm (y i))).val.val)
  simpa only [Equiv.apply_symm_apply] using circle_triangle b y hy

/-- All three spanning tests can hold in one constructible transcript, with
distinct nonces, for *each* fixed key. The witness uses inverse permutations to
choose inputs in the existence proof. It gives no prior selection guarantee. -/
theorem spanning_transcript (setup : Set P) (a b c : Circle (generated (Frame.seed.domain ∪ setup)))
    (ab : a.radiusSq = b.radiusSq) (bc : b.radiusSq = c.radiusSq) (k : Keys a b c) :
    let closed := generated_closed (Frame.seed.domain ∪ setup)
    ∃ p : Fin 3 → State a b c, Function.Injective (fun i => (p i).2.2) ∧
      Spanning closed ab bc p (fun i => block closed ab bc k (p i)) := by
  intro cl
  let x : a.Boundary := ⟨a.base,AngularSwing.circle_radius a⟩
  let last : c.Boundary := ⟨c.base,AngularSwing.circle_radius c⟩
  let w := Circle.transport cl a b ab x
  let key := Circle.modulate cl b k.2.1 w
  obtain ⟨y,opens⟩ := distinct_openings setup b key (Circle.modulate_noncentral cl b k.2.1 w)
  let second i := Circle.driven cl b c bc key (y i)
  let n i := (second i).symm last
  let first i := Circle.driven cl a b ab (Circle.modulate cl a k.1 (Circle.transport cl c a (ab.trans bc).symm (n i))) x
  let p i : State a b c := (x,(first i).symm (y i),n i)
  have yout i : (block cl ab bc k (p i)).2.1 = y i := (first i).apply_symm_apply _
  have zout i : (block cl ab bc k (p i)).2.2 = last := by
    change Circle.driven cl b c bc key ((first i) ((first i).symm (y i))) (n i) = last
    rw [Equiv.apply_symm_apply]; exact (second i).apply_symm_apply _
  have ninj : Function.Injective n := by
    intro i j eq
    apply opens
    have hit : second i (n i) = second j (n i) := by
      calc
        _ = last := (second i).apply_symm_apply _
        _ = second j (n j) := ((second j).apply_symm_apply _).symm
        _ = _ := congrArg (second j) eq.symm
    exact Circle.double_opening (n i) (bc ▸ anchor_opening (y i).property key.property)
      (bc ▸ anchor_opening (y j).property key.property) (congrArg (fun s : c.Boundary => s.val.val) hit)
  have yinj : Function.Injective y := fun _ _ eq => opens (congrArg (fun v : b.Boundary => distanceSq v.val key.val) eq)
  have affine (g : Fin 3 → P) (off : TriangleOf g) (v : P) (s : ℝ) (ns : s ≠ 0) :
      TriangleOf (fun i => (v.1+s*(g i).1,v.2+s*(g i).2)) := by
    have detEq : det (diff (v.1+s*(g 2).1,v.2+s*(g 2).2) (v.1+s*(g 0).1,v.2+s*(g 0).2))
        (diff (v.1+s*(g 1).1,v.2+s*(g 1).2) (v.1+s*(g 0).1,v.2+s*(g 0).2)) =
        s^2*det (diff (g 2) (g 0)) (diff (g 1) (g 0)) := by dsimp [det,diff]; ring
    unfold TriangleOf; rw [detEq]; exact mul_ne_zero (pow_ne_zero _ ns) off
  have fixed_driver {d m : Circle (generated (Frame.seed.domain ∪ setup))} (md : m.radiusSq = d.radiusSq)
      (u : d.Boundary) (v : Fin 3 → m.Boundary) (inj : Function.Injective v) :
      TriangleOf (fun i => reference cl md u (v i)) := by
    let t i := Circle.transport cl m d md (v i)
    have off := circle_triangle d t ((Circle.transport_injective cl m d md).comp inj)
    convert affine _ off (2*u.val.val.1,2*u.val.val.2) (-1) (by norm_num) using 1
    funext i; ext <;> dsimp [reference,t,directedPoint,along,diff] <;> ring
  have fixed_mod : TriangleOf (fun i => reference cl ab (y i) x) := by
    convert affine _ (circle_triangle b y yinj) (-w.val.val.1,-w.val.val.2) 2 (by norm_num) using 1
    funext i; ext <;> dsimp [reference,w,directedPoint,along,diff] <;> ring
  refine ⟨p,ninj,fixed_driver _ x n ninj,?_,?_⟩
  · simpa only [yout] using fixed_mod
  · simp only [yout,zout]
    exact fixed_driver _ last y yinj

end
end RelationalCrypto.ShortChain
