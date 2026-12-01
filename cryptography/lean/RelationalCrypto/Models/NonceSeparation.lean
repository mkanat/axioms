import RelationalCrypto.Models.CircleTests
import Mathlib.Topology.UniformSpace.HeineCantor

/-! A ciphertext-only equality certificate for the actual Form IV permutations.
Closed disks compactify the parameter space in the proof. Encryption itself
uses only interior anchors on the generated plane. -/

open RelationalSpace
namespace RelationalCrypto.NonceSeparation
open Intersections CircleCipher ChordSwing
noncomputable section

private abbrev P := Pair ℝ
private abbrev State := P × P × P

private def gap (x y : State) :=
  max (distanceSq x.1 y.1) (max (distanceSq x.2.1 y.2.1) (distanceSq x.2.2 y.2.2))

private theorem gap_pos {x y : State} (h : x ≠ y) : 0 < gap x y := by
  by_contra! bad
  obtain ⟨a,b,c⟩ := (show distanceSq x.1 y.1 ≤ 0 ∧ distanceSq x.2.1 y.2.1 ≤ 0 ∧
      distanceSq x.2.2 y.2.2 ≤ 0 by simpa [gap,max_le_iff] using bad)
  have same {p q : P} (le : distanceSq p q ≤ 0) : p = q := by
    by_contra ne
    exact (dir_pos (Ne.symm ne)).not_ge le
  exact h (Prod.ext (same a) (Prod.ext (same b) (same c)))

inductive Round | a | b | c

variable {S : Set P} (a b c : Circle S)

private def drive (driver target modulator : Circle S) (key x y z : P) :=
  let w := along z (diff driver.center modulator.center) 1
  let opening := distanceSq x (directedPoint key w (1/2))
  let swing (p : P) := result target.center p target.radiusSq opening target.left
  swing (swing y)

private def step (r : Round) (k : P) (p : State) : State :=
  match r with
  | .a => (p.1, drive a b c k p.1 p.2.1 p.2.2, p.2.2)
  | .b => (p.1, p.2.1, drive b c a k p.2.1 p.2.2 p.1)
  | .c => (drive c a b k p.2.2 p.1 p.2.1, p.2.1, p.2.2)

private theorem continuous_drive (d t m : Circle S) :
    Continuous (fun p : P × State => drive d t m p.1 p.2.1 p.2.2.1 p.2.2.2) := by
  have cs (s : P × State → ℝ) (y : P × State → P) (hs : Continuous s) (hy : Continuous y) :
      Continuous (fun v => result t.center (y v) t.radiusSq (s v) t.left) := by
    cases side : t.left <;> dsimp [result,applyTurn,cosine,transverse,diff] <;> fun_prop (disch := positivity)
  let opening (p : P × State) := distanceSq p.2.1
    (directedPoint p.1 (along p.2.2.2 (diff d.center m.center) 1) (1/2))
  have co : Continuous opening := by dsimp [opening,distanceSq,form,directedPoint,along,diff]; fun_prop
  exact cs opening _ co (cs opening _ co continuous_snd.snd.fst)

private theorem continuous_step (r : Round) : Continuous (fun t : P × State => step a b c r t.1 t.2) := by
  cases r
  · exact continuous_snd.fst.prodMk ((continuous_drive a b c).prodMk continuous_snd.snd.snd)
  · have perm : Continuous (fun t : P × State => (t.1,t.2.2.1,t.2.2.2,t.2.1)) := by fun_prop
    have moved := (continuous_drive b c a).comp perm
    dsimp only [Function.comp_def] at moved
    exact continuous_snd.fst.prodMk (continuous_snd.snd.fst.prodMk moved)
  · have perm : Continuous (fun t : P × State => (t.1,t.2.2.2,t.2.1,t.2.2.1)) := by fun_prop
    have moved := (continuous_drive c a b).comp perm
    dsimp only [Function.comp_def] at moved
    exact moved.prodMk continuous_snd.snd

private def run {n : ℕ} (r : Fin n → Round) (keys : Fin n → P) (ids : List (Fin n)) (p : State) :=
  ids.foldl (fun x i => step a b c (r i) (keys i) x) p

private theorem continuous_run {n : ℕ} (r : Fin n → Round) (ids : List (Fin n)) :
    Continuous (fun t : (Fin n → P) × State => run a b c r t.1 ids t.2) := by
  induction ids with
  | nil => exact continuous_snd
  | cons i ids ih =>
    exact ih.comp (continuous_fst.prodMk ((continuous_step a b c (r i)).comp
      (((continuous_apply i).comp continuous_fst).prodMk continuous_snd)))

def driver : Round → Circle S | .a => a | .b => b | .c => c
abbrev Input := a.Boundary × b.Boundary × c.Boundary
private def raw (x : Input a b c) : State := (x.1.val.val,x.2.1.val.val,x.2.2.val.val)

variable (closed : Closed S) (ab : a.radiusSq = b.radiusSq) (bc : b.radiusSq = c.radiusSq)

def cipherRound (r : Round) : (driver a b c r).Interior → Equiv.Perm (Input a b c) :=
  match r with
  | .a => Circle.typeA closed a b c ab (ab.trans bc).symm
  | .b => Circle.typeB closed a b c bc ab
  | .c => Circle.typeC closed a b c (ab.trans bc).symm bc

def encrypt {n : ℕ} (r : Fin n → Round) (keys : (i : Fin n) → (driver a b c (r i)).Interior)
    (ids : List (Fin n)) := Recovery.run (ids.map fun i => cipherRound a b c closed ab bc (r i) (keys i))

private theorem run_agrees {n : ℕ} (r : Fin n → Round) (keys : (i : Fin n) → (driver a b c (r i)).Interior)
    (ids : List (Fin n)) (x : Input a b c) :
    raw a b c (encrypt a b c closed ab bc r keys ids x) =
      run a b c r (fun i => (keys i).val.val) ids (raw a b c x) := by
  induction ids generalizing x with
  | nil => rfl
  | cons i ids ih =>
    have first (t : Round) (k : (driver a b c t).Interior) :
        raw a b c (cipherRound a b c closed ab bc t k x) = step a b c t k.val.val (raw a b c x) := by
      cases t <;> rfl
    exact (ih _).trans (congrArg (run a b c r _ ids) (first _ _))

private def disk (d : Circle S) := {p : P | distanceSq p d.center ≤ d.radiusSq}

private theorem coord_bound (p q : P) :
    dist p q ≤ 2 * dist (euclidean p) (euclidean q) := by
  rw [Prod.dist_eq,max_le_iff]
  have sq := euclidean_dist_sq p q
  dsimp [distanceSq,form,diff] at sq
  have part (x : ℝ) (h : x^2 ≤ (2*dist (euclidean p) (euclidean q))^2) :
      |x| ≤ 2*dist (euclidean p) (euclidean q) :=
    (sq_le_sq₀ (abs_nonneg _) (by positivity)).mp (by rwa [sq_abs])
  constructor <;> rw [Real.dist_eq] <;> apply part <;>
    nlinarith only [sq,sq_nonneg (p.1-q.1+2*(p.2-q.2)),sq_nonneg (2*(p.1-q.1)+(p.2-q.2))]

private theorem compact_disk (d : Circle S) : IsCompact (disk d) := by
  have cont : Continuous (fun p : P => distanceSq p d.center) := by dsimp [distanceSq,form,diff]; fun_prop
  apply (isCompact_closedBall d.center.val (2 * Real.sqrt d.radiusSq)).of_isClosed_subset
    (isClosed_le cont continuous_const)
  intro p hp
  apply (coord_bound p d.center).trans
  apply mul_le_mul_of_nonneg_left _ (by norm_num)
  exact Real.le_sqrt_of_sq_le (by rw [euclidean_dist_sq]; exact hp)

def separation (x y : Input a b c) := gap (raw a b c x) (raw a b c y)

private theorem at_same_nonce {n : ℕ} (r : Fin n → Round) (keys : (i : Fin n) → (driver a b c (r i)).Interior)
    (ids : List (Fin n)) {u v : a.Boundary × b.Boundary} (ne : u ≠ v) (z : c.Boundary) :
    0 < separation a b c (encrypt a b c closed ab bc r keys ids (u.1,u.2,z))
      (encrypt a b c closed ab bc r keys ids (v.1,v.2,z)) := by
  apply gap_pos
  intro eq
  have same {x y : Input a b c} (h : raw a b c x = raw a b c y) : x = y := by
    obtain ⟨h₁,h₂,h₃⟩ := (show x.1.val.val = y.1.val.val ∧ x.2.1.val.val = y.2.1.val.val ∧ x.2.2.val.val = y.2.2.val.val
      by simpa [raw,Prod.mk.injEq] using h)
    exact Prod.ext (Subtype.ext (Subtype.ext h₁)) (Prod.ext (Subtype.ext (Subtype.ext h₂)) (Subtype.ext (Subtype.ext h₃)))
  have back := congrArg (Recovery.run (Recovery.inverse (ids.map fun i => cipherRound a b c closed ab bc (r i) (keys i)))) (same eq)
  simp only [encrypt,Recovery.inverse_run] at back
  exact ne (congrArg (fun p : Input a b c => (p.1,p.2.1)) back)

set_option maxHeartbeats 1800000 in
/-- A rational public length separates a realizable unequal pair from all equal
pairs. Separation is the squared maximum component chord. -/
theorem close_nonce_certificate {n : ℕ} (r : Fin n → Round) (ids : List (Fin n))
    (key₀ : (i : Fin n) → (driver a b c (r i)).Interior)
    {u v : a.Boundary × b.Boundary} (ne : u ≠ v) (z : c.Boundary) :
    ∃ t : ℚ, 0 < t ∧ ∃ δ : ℝ, 0 < δ ∧ ∀ w : c.Boundary,
      dist (euclidean w.val) (euclidean z.val) < δ →
      let E := encrypt a b c closed ab bc r
      (∀ k (m : a.Boundary × b.Boundary),
        separation a b c (E k ids (m.1,m.2,z)) (E k ids (m.1,m.2,w)) < (t:ℝ)^2) ∧
      (t:ℝ)^2 < separation a b c (E key₀ ids (u.1,u.2,z)) (E key₀ ids (v.1,v.2,w)) := by
  let region := disk a ∪ disk b ∪ disk c
  have compact : IsCompact region := ((compact_disk a).union (compact_disk b)).union (compact_disk c)
  let _ : CompactSpace region := isCompact_iff_compactSpace.mp compact
  let packA (x : a.Boundary) : region := ⟨x.val,Or.inl (Or.inl x.property.le)⟩
  let packB (x : b.Boundary) : region := ⟨x.val,Or.inl (Or.inr x.property.le)⟩
  let packC (x : c.Boundary) : region := ⟨x.val,Or.inr x.property.le⟩
  let packK (tag : Round) (k : (driver a b c tag).Interior) : region := ⟨k.val,by
    cases tag with
    | a => exact Or.inl (Or.inl k.property.le)
    | b => exact Or.inl (Or.inr k.property.le)
    | c => exact Or.inr k.property.le⟩
  let X := (Fin n → region) × (region × region) × (region × region) × region × region
  let F (s : X) :=
    let eval (m : region × region) (nonce : region) := run a b c r (fun i => (s.1 i).val) ids (m.1.val,m.2.val,nonce.val)
    gap (eval s.2.1 s.2.2.2.1) (eval s.2.2.1 s.2.2.2.2)
  have cont : Continuous F := by
    have eval (m : X → region × region) (z' : X → region) (cm : Continuous m) (cz : Continuous z') :
        Continuous (fun s : X => run a b c r (fun i => (s.1 i).val) ids ((m s).1.val,(m s).2.val,(z' s).val)) := by
      have args : Continuous (fun s : X => ((fun i => (s.1 i).val), (m s).1.val,(m s).2.val,(z' s).val)) :=
        (continuous_pi fun i => continuous_subtype_val.comp ((continuous_apply i).comp continuous_fst)).prodMk
          ((continuous_subtype_val.comp cm.fst).prodMk ((continuous_subtype_val.comp cm.snd).prodMk (continuous_subtype_val.comp cz)))
      have ok := (continuous_run a b c r ids).comp args
      exact ok
    have left := eval (fun s => s.2.1) (fun s => s.2.2.2.1) (by fun_prop) (by fun_prop)
    have right := eval (fun s => s.2.2.1) (fun s => s.2.2.2.2) (by fun_prop) (by fun_prop)
    have cg : Continuous (fun p : State × State => gap p.1 p.2) := by dsimp [gap,distanceSq,form,diff]; fun_prop
    have ok := cg.comp (left.prodMk right)
    exact ok
  let E := encrypt a b c closed ab bc r
  let D := separation a b c (E key₀ ids (u.1,u.2,z)) (E key₀ ids (v.1,v.2,z))
  have pos : 0 < D := at_same_nonce a b c closed ab bc r key₀ ids ne z
  obtain ⟨t,ht,hs⟩ := exists_rat_btwn (Real.sqrt_pos.mpr pos)
  have small : (t:ℝ)^2 < D := by nlinarith [Real.sq_sqrt pos.le, mul_pos (sub_pos.mpr hs) (show 0 < Real.sqrt D + t by positivity)]
  let ε := min ((t:ℝ)^2) (D-(t:ℝ)^2)
  have hp : 0 < ε := lt_min (sq_pos_of_pos ht) (sub_pos.mpr small)
  obtain ⟨η,hη,uniform⟩ := Metric.uniformContinuous_iff.mp (CompactSpace.uniformContinuous_of_continuous cont) ε hp
  refine ⟨t,by exact_mod_cast ht,η/2,by positivity,fun w hw => ?_⟩
  have near : dist (packC w) (packC z) < η := (coord_bound w.val z.val).trans_lt (by linarith)
  have compare (k : (i : Fin n) → (driver a b c (r i)).Interior) (m m' : a.Boundary × b.Boundary) :
      |separation a b c (E k ids (m.1,m.2,z)) (E k ids (m'.1,m'.2,w)) -
       separation a b c (E k ids (m.1,m.2,z)) (E k ids (m'.1,m'.2,z))| < ε := by
    let arg (q : c.Boundary) : X := (fun i => packK (r i) (k i),(packA m.1,packB m.2),(packA m'.1,packB m'.2),packC z,packC q)
    have adjacent : dist (arg w) (arg z) < η := by
      change max (dist _ _) (max (dist _ _) (max (dist _ _) (max (dist _ _) (dist (packC w) (packC z))))) < η
      simpa only [arg,dist_self,max_lt_iff,and_iff_right hη] using near
    have h := uniform adjacent
    rw [Real.dist_eq] at h
    dsimp only [E,separation]
    rw [run_agrees,run_agrees,run_agrees]
    exact h
  constructor
  · intro k m
    have h := (abs_lt.mp (compare k m m)).2
    have zero (p : Input a b c) : separation a b c p p = 0 := by simp [separation,gap,distanceSq,diff,form,raw]
    rw [zero,sub_zero] at h
    exact h.trans_le (min_le_left _ _)
  · have h := (abs_lt.mp (compare key₀ u v)).1
    change -ε < _ - D at h
    linarith only [h,min_le_right ((t:ℝ)^2) (D-(t:ℝ)^2)]

/-- An actual constructible transcript on distinct nonces. Under every key,
two equal messages are incompatible with these very same public outputs. -/
theorem unequal_transcript (setup : Set P)
    (a b c : Circle (generated (Frame.seed.domain ∪ setup)))
    (ab : a.radiusSq = b.radiusSq) (bc : b.radiusSq = c.radiusSq)
    {n : ℕ} (r : Fin n → Round) (ids : List (Fin n))
    (key₀ : (i : Fin n) → (driver a b c (r i)).Interior)
    {u v : a.Boundary × b.Boundary} (ne : u ≠ v) (z : c.Boundary) {ε : ℝ} (hp : 0 < ε) :
    let E := encrypt a b c (generated_closed _) ab bc r
    ∃ w : c.Boundary, w ≠ z ∧ dist (euclidean w.val) (euclidean z.val) < ε ∧
      ∀ k (m m' : a.Boundary × b.Boundary),
        E k ids (m.1,m.2,z) = E key₀ ids (u.1,u.2,z) →
        E k ids (m'.1,m'.2,w) = E key₀ ids (v.1,v.2,w) → m ≠ m' := by
  intro E
  obtain ⟨t,_,δ,hδ,cert⟩ := close_nonce_certificate a b c (generated_closed _) ab bc r ids key₀ ne z
  obtain ⟨w,distinct,near⟩ := AngularSwing.nearby_boundary setup c z (lt_min hp hδ)
  have both := cert w (near.trans_le (min_le_right _ _))
  refine ⟨w,distinct,near.trans_le (min_le_left _ _),fun k m m' left right same => ?_⟩
  subst m'
  have small := both.1 k m
  change separation a b c (E k ids (m.1,m.2,z)) (E k ids (m.1,m.2,w)) < (t:ℝ)^2 at small
  rw [left,right] at small
  exact small.not_gt both.2

end
end RelationalCrypto.NonceSeparation
