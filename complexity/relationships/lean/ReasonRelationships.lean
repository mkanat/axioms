import ReasonAlgorithm.Family

/-! Three costs for finite reporting problems. A fixed finite family of
arbitrary Collection questions can be reduced to individual signs on
a suitable family of actual drawings. -/

noncomputable section
namespace ReasonRelationships
open ReasonAlgorithm
open scoped RealInnerProductSpace

private def side (z : ℝ) : Ordering :=
  if z < 0 then .lt else if 0 < z then .gt else .eq

private theorem dominates {x y : ℝ} (h : |y| < |x|) : side (x+y) = side x := by
  have hy := abs_lt.mp h
  unfold side
  rcases le_total 0 x with a|a
  · rw [abs_of_nonneg a] at hy
    split_ifs <;> first | rfl | linarith
  · rw [abs_of_nonpos a] at hy
    split_ifs <;> first | rfl | linarith

private theorem rescale (x a : ℝ) (ha : 0 < a) : side (a*x) = side x := by
  have neg : a*x < 0 ↔ x < 0 := by simpa using mul_lt_mul_iff_right₀ ha (b := x) (c := 0)
  simp [side, neg, mul_pos_iff_of_pos_left ha]

private theorem large {I : Type} [Finite I] (f : I → ℝ) :
    ∃ a : ℝ, 0 < a ∧ ∀ i, f i < a := by
  obtain ⟨b,h⟩ := (Set.finite_range f).bddAbove
  exact ⟨max b 0 + 1,by positivity,fun i =>
    lt_of_le_of_lt (h (Set.mem_range_self i)) (by linarith [le_max_left b (0:ℝ)])⟩

variable {Q : Type}
section Drawings
variable {n : ℕ} [Fintype Q]

private def signed (w : Fin n → ℝ) (x : Fin n → Bool) (i : Fin n) :=
  if x i then w i else -w i

private def value (s : Finset (Fin n)) (f : Q → Fin n → ℝ)
    (w : Fin n → ℝ) (q : Q) (x : Fin n → Bool) :=
  ∑ i ∈ s, signed w x i * f q i

/-- Give a new coordinate enough weight to dominate every form in which
it occurs. All earlier forms with zero coefficient are unchanged. -/
private theorem weights [NeZero n] (f : Q → Fin n → ℝ) (s : Finset (Fin n)) :
    ∃ w : Fin n → ℝ, (∀ i, 0 < w i) ∧ ∀ q, ∃ i, ∀ x y, x i = y i →
      side (value s f w q x) = side (value s f w q y) := by
  induction s using Finset.induction_on with
  | empty => exact ⟨fun _ => 1,fun _ => one_pos,fun _ => ⟨0,by simp [value]⟩⟩
  | @insert i s hi ih =>
    obtain ⟨w,hw,works⟩ := ih
    obtain ⟨a,ha,big⟩ := large (fun z : Q × (Fin n → Bool) =>
      |value s f w z.1 z.2| / |f z.1 i|)
    let v := Function.update w i a
    have expand (q : Q) (x : Fin n → Bool) :
        value (insert i s) f v q x =
        signed v x i * f q i + value s f w q x := by
      unfold value
      rw [Finset.sum_insert hi]
      congr 1
      exact Finset.sum_congr rfl fun j hj => by
        have ne : j ≠ i := by rintro rfl; contradiction
        simp [signed,v,ne]
    refine ⟨v,fun j => ?_,fun q => ?_⟩
    · by_cases h : j = i <;> simp [v,h,ha,hw]
    by_cases h : f q i = 0
    · obtain ⟨j,hj⟩ := works q
      exact ⟨j,fun x y e => by simpa only [expand,h,mul_zero,zero_add] using hj x y e⟩
    have lead (x : Fin n → Bool) :
        side (value (insert i s) f v q x) = side (signed v x i * f q i) := by
      rw [expand]
      apply dominates
      rw [abs_mul,show |signed v x i| = a by
        simp [signed,v]; split <;> simp [abs_of_pos ha]]
      exact (div_lt_iff₀ (abs_pos.mpr h)).mp (big (q,x))
    exact ⟨i,fun x y e => by rw [lead,lead]; simp [signed,e]⟩

private def tilt (t : ℝ) (w : Fin n → ℝ) (x : Fin n → Bool) : Space n :=
  t • base n + ∑ i, signed w x i • axis (some i)

private theorem tilt_coord (t : ℝ) (w : Fin n → ℝ) (x : Fin n → Bool)
    (i : Option (Fin n)) :
    tilt t w x i = i.elim t (signed w x) := by
  rw [show tilt t w x i = ⟪axis i,tilt t w x⟫ from by
    simp [axis,EuclideanSpace.inner_single_left]]
  unfold tilt
  rw [inner_add_right,inner_sum]
  cases i <;> simp [axis,base,EuclideanSpace.inner_single_left,
    Finset.sum_ite_eq]

/-- All sign patterns are realized simultaneously. Each question in the
finite list reads at most one sign, possibly none. -/
theorem one_sign [NeZero n] (qs : Q → Question n) :
    ∃ u : (Fin n → Bool) → Space n, (∀ x, Valid (u x)) ∧
    (∀ x i, answer (individual i) (u x) = if x i then .lt else .gt) ∧
    ∀ q, ∃ i, ∀ x y, x i = y i → answer (qs q) (u x) = answer (qs q) (u y) := by
  let f (q : Q) (i : Fin n) := ⟪(qs q).vector,axis (some i)⟫
  let b (q : Q) := (qs q).gap (base n)
  obtain ⟨w,hw,works⟩ := weights f Finset.univ
  let v := value Finset.univ f w
  obtain ⟨t,ht,big⟩ := large (fun z : Q × (Fin n → Bool) => |v z.1 z.2| / |b z.1|)
  let z := tilt t w
  let u (x) := ‖z x‖⁻¹ • z x
  have bound (x) : t ≤ ‖z x‖ := by
    have h := PiLp.norm_apply_le (z x) none
    rw [Real.norm_eq_abs,show z x none = t from tilt_coord ..,abs_of_pos ht] at h
    exact h
  have nz (x) : 0 < ‖z x‖ := ht.trans_le (bound x)
  have valid (x) : Valid (u x) := by
    refine ⟨?_,norm_smul_inv_norm (𝕜 := ℝ) (norm_pos_iff.mp (nz x))⟩
    simpa [u,z,tilt_coord] using mul_pos (inv_pos.mpr (nz x)) ht
  refine ⟨u,valid,fun x i => ?_,fun q => ?_⟩
  · have hi : u x (some i) = ‖z x‖⁻¹ * signed w x i := by
      simp [u,z,tilt_coord]
    have g : (individual i).gap (u x) = -4 * u x (some i) := by
      simp only [Question.gap,individual,ReasonSpace.Paper.mark_atom,draw,
        dist_eq_norm,norm_sub_sq_real,norm_neg,inner_neg_right]
      simp [axis,EuclideanSpace.inner_single_left]
      ring
    unfold answer
    rw [g,hi]
    have hp := mul_pos (inv_pos.mpr (nz x)) (hw i)
    cases e : x i <;> simp only [signed,e,Bool.false_eq_true,↓reduceIte,mul_neg]
    all_goals split_ifs <;> first | rfl | linarith
  · have gap (x) : (qs q).gap (u x) = b q + ‖z x‖⁻¹ * v q x := by
      rw [Question.affine _ _ (valid x).2]
      have ort : ⟪(qs q).vector,base n⟫ = 0 := by
        simp only [Question.vector,direction,inner_sub_left,real_inner_smul_left,base,orthogonal]
        ring
      simp only [u,real_inner_smul_right]
      have innerEq : ⟪(qs q).vector,z x⟫ = v q x := by
        simp only [z,tilt,inner_add_right,inner_sum,real_inner_smul_right,ort,mul_zero,
          zero_add,v,value,f]
      rw [innerEq]
      rfl
    obtain ⟨i,h⟩ := works q
    refine ⟨i,fun x y e => ?_⟩
    change side ((qs q).gap (u x)) = side ((qs q).gap (u y))
    rw [gap,gap]
    by_cases hb : b q = 0
    · rw [hb,zero_add,zero_add,rescale _ _ (inv_pos.mpr (nz x)),rescale _ _ (inv_pos.mpr (nz y))]
      exact h x y e
    have dom (x) : |‖z x‖⁻¹ * v q x| < |b q| := by
      rw [abs_mul,abs_of_pos (inv_pos.mpr (nz x)),inv_mul_lt_iff₀ (nz x)]
      exact (div_lt_iff₀ (abs_pos.mpr hb)).mp ((big (q,x)).trans_le (bound x))
    rw [dominates (dom x),dominates (dom y)]

end Drawings

/-- The type Q indexes the available questions. An input supplies their
answers. Branches select fixed continuations. -/
inductive Tree (Q Y : Type) where
  | stop (y : Y)
  | ask (q : Q) (next : Ordering → Tree Q Y)

namespace Tree
variable {Y Z : Type}

def run (x : Q → Ordering) : Tree Q Y → Y
  | .stop y => y
  | .ask q f => run x (f (x q))

def reads (x : Q → Ordering) : Tree Q Y → ℕ
  | .stop _ => 0
  | .ask q f => reads x (f (x q)) + 1

def bind (k : Y → Tree Q Z) : Tree Q Y → Tree Q Z
  | .stop y => k y
  | .ask q f => .ask q fun a => bind k (f a)

theorem bind_laws (x : Q → Ordering) (t : Tree Q Y) (k : Y → Tree Q Z) :
    run x (bind k t) = run x (k (run x t)) ∧
    reads x (bind k t) = reads x t + reads x (k (run x t)) := by
  induction t with
  | stop => simp [bind,run,reads]
  | ask q f ih =>
    simp only [bind,run,reads,(ih (x q)).1,(ih (x q)).2]
    exact ⟨trivial,by omega⟩

/-- Compare fixed terminal labels by redirecting leaves. -/
theorem verify [DecidableEq Y] (x : Q → Ordering) (t : Tree Q Y) (i : Y) :
    let v := bind (fun j => stop (decide (j = i))) t
    run x v = decide (run x t = i) ∧ reads x v = reads x t := by
  simpa [run,reads] using bind_laws x t (fun j => stop (decide (j = i)))

def search (v : Y → Tree Q Bool) (last : Y) : List Y → Tree Q Y
  | [] => stop last
  | i :: is => bind (fun b => if b then stop i else search v last is) (v i)

theorem search_ok (v : Y → Tree Q Bool) (last target : Y) (l : List Y)
    (x : Q → Ordering) (cap : Y → ℕ)
    (ok : ∀ i, run x (v i) = true ↔ target = i)
    (cost : ∀ i, reads x (v i) ≤ cap i)
    (cover : target ∈ l ∨ target = last) :
    run x (search v last l) = target ∧ reads x (search v last l) ≤ (l.map cap).sum := by
  induction l with
  | nil => simp [search,run,reads,show target = last by simpa using cover]
  | cons i l ih =>
    rw [search,(bind_laws ..).1,(bind_laws ..).2,List.map_cons,List.sum_cons]
    by_cases h : target = i
    · simp [ (ok i).mpr h,run,reads,h]
      exact (cost i).trans (Nat.le_add_right ..)
    have b : run x (v i) = false := Bool.eq_false_iff.mpr (mt (ok i).mp h)
    obtain ⟨e,c⟩ := ih (by simpa [h] using cover)
    simp [b,e]
    exact Nat.add_le_add (cost i) c

/-- Any label can be left to the end. In particular we may save the
largest individual budget. -/
theorem skip_label [Fintype Y] [DecidableEq Y] (v : Y → Tree Q Bool) (last target : Y)
    (x : Q → Ordering) (cap : Y → ℕ)
    (ok : ∀ i, run x (v i) = true ↔ target = i)
    (cost : ∀ i, reads x (v i) ≤ cap i) :
    let t := search v last (Finset.univ.erase last).toList
    run x t = target ∧ reads x t + cap last ≤ ∑ i, cap i := by
  obtain ⟨e,h⟩ := search_ok v last target (Finset.univ.erase last).toList x cap ok cost
    (by simp; tauto)
  rw [Finset.sum_map_toList] at h
  exact ⟨e,(Nat.add_le_add_right h _).trans_eq
    (Finset.sum_erase_add _ cap (Finset.mem_univ last))⟩

end Tree

namespace Independent

/-! At one construction cutoff X indexes all measured requests. P and V
range over procedures correct on the whole family. The costs are worst
work on a single request. Only the correct report is charged in joint. -/
variable {X P V : Type}

def joint (build : X → ℕ) (solve : P → X → ℕ) (check : V → X → Bool → ℕ)
    (answer : X → Bool) : Set ℕ :=
  {w | ∃ p v, ∀ x, build x + solve p x + check v x (answer x) ≤ w}

/-- Project a joint budget to each of the first two jobs. For the upper
bound use independent minimizers, checking even incorrect reports. -/
theorem combined (build : X → ℕ) (solve : P → X → ℕ) (check : V → X → Bool → ℕ)
    (answer : X → Bool) {m e v j : ℕ}
    (hm : IsLeast {w | ∀ x, build x ≤ w} m)
    (he : IsLeast {w | ∃ p, ∀ x, solve p x ≤ w} e)
    (hv : IsLeast {w | ∃ q, ∀ x y, check q x y ≤ w} v)
    (hj : IsLeast (joint build solve check answer) j)
    (same : v = e) :
    max m e ≤ j ∧ j ≤ m + 2*e := by
  obtain ⟨p,q,cap⟩ := hj.1
  constructor
  · apply max_le
    · exact hm.2 (show ∀ x, build x ≤ j from fun x => by have := cap x; omega)
    · exact he.2 ⟨p, fun x => by have := cap x; omega⟩
  · obtain ⟨s,hs⟩ := he.1
    obtain ⟨t,ht⟩ := hv.1
    refine hj.2 ⟨s,t,fun x => ?_⟩
    have hi : build x ≤ m := hm.1 x
    have := hs x
    have := ht x (answer x)
    omega

/-- Big O for natural-valued work functions, using an integer multiplier. -/
def Within (f g : ℕ → ℕ) : Prop :=
  ∃ k n, ∀ b ≥ n, f b ≤ k * g b

theorem same_order_iff {m e j : ℕ → ℕ}
    (bounds : ∀ b, max (m b) (e b) ≤ j b ∧ j b ≤ m b + 2 * e b) :
    (Within j e ∧ Within e j) ↔ Within m e := by
  constructor
  · rintro ⟨⟨k,n,h⟩,_⟩
    exact ⟨k,n,fun b hb => (le_max_left ..).trans ((bounds b).1.trans (h b hb))⟩
  · rintro ⟨k,n,h⟩
    refine ⟨⟨k+2,n,fun b hb => ?_⟩,⟨1,0,fun b _ => ?_⟩⟩
    · rw [add_mul]
      exact (bounds b).2.trans (Nat.add_le_add_right (h b hb) _)
    · rw [one_mul]
      exact (le_max_right ..).trans (bounds b).1

end Independent

namespace Groups
variable {g d : ℕ}
abbrev Cell (g d : ℕ) := Fin g × Fin d
abbrev Seen (g d : ℕ) := Finset (Cell g d)
abbrev Picks (g d : ℕ) := Fin g → Fin d

def free (s : Seen g d) (i : Fin g) := ∃ j, (i,j) ∉ s

/-- A complete row has a fixed exception. An incomplete row can hide
its exception in any unexamined position, or be the winner. -/
def possible (s : Seen g d) (a : Picks g d) (w : Fin g) (f : Picks g d) :=
  free s w ∧ ∀ i, (i,f i) ∉ s ∨ (¬free s i ∧ f i = a i)

abbrev defect (w : Fin g) (f : Picks g d) (p : Cell g d) :=
  w ≠ p.1 ∧ f p.1 = p.2

theorem complete {s : Seen g d} (a : Picks g d) {w : Fin g} (h : free s w) :
    ∃ f, possible s a w f := by
  have pick (i : Fin g) : ∃ j, (i,j) ∉ s ∨ (¬free s i ∧ j = a i) := by
    by_cases e : free s i
    · obtain ⟨j,hj⟩ := e
      exact ⟨j,Or.inl hj⟩
    exact ⟨a i,Or.inr ⟨e,rfl⟩⟩
  choose f hf using pick
  exact ⟨f,h,hf⟩

private theorem determined {s : Seen g d} {a f : Picks g d} {w : Fin g}
    (h : possible s a w f) {i : Fin g} {j : Fin d} (hit : (i,j) ∈ s) :
    defect w f (i,j) ↔ ¬free s i ∧ a i = j := by
  change w ≠ i ∧ f i = j ↔ _
  rcases h.2 i with e|⟨e,r⟩
  · have ne : f i ≠ j := by rintro eq; exact e (eq.symm ▸ hit)
    simp [ne,show free s i from ⟨f i,e⟩]
  have ne : w ≠ i := by rintro rfl; exact e h.1
  simp [ne,r,e]

private theorem advance (s : Seen g d) (a : Picks g d) (p : Cell g d) :
    ∃ b : Picks g d, ∀ w f, possible (insert p s) b w f → possible s a w f := by
  obtain ⟨i,j⟩ := p
  by_cases h : (i,j) ∈ s
  · exact ⟨a,by simp [h]⟩
  refine ⟨Function.update a i j,fun w f ok => ?_⟩
  obtain ⟨k,hk⟩ := ok.1
  refine ⟨⟨k,fun m => hk (Finset.mem_insert_of_mem m)⟩,fun l => ?_⟩
  rcases ok.2 l with e|⟨e,r⟩
  · exact Or.inl fun m => e (Finset.mem_insert_of_mem m)
  by_cases eq : l = i
  · subst l
    simp only [Function.update_self] at r
    exact Or.inl (by rwa [r])
  refine Or.inr ⟨?_,by simpa [eq] using r⟩
  rintro ⟨k,m⟩
  exact e ⟨k,by simp [eq,m]⟩

/-- There is a common path for every remaining completion. Its number
of distinct examined positions never exceeds its length. -/
theorem walk {Y : Type} (t : Tree Q Y)
    (ans : Fin g → Picks g d → Q → Ordering)
    (locality : ∀ q, ∃ p, ∀ w f z h, (defect w f p ↔ defect z h p) →
      ans w f q = ans z h q)
    (s : Seen g d) (a : Picks g d) (live : ∃ i, free s i) :
    ∃ (u : Seen g d) (b : Picks g d) (r : ℕ) (y : Y), (∃ i, free u i) ∧ u.card ≤ s.card + r ∧
      ∀ w f, possible u b w f → possible s a w f ∧
        Tree.run (ans w f) t = y ∧ Tree.reads (ans w f) t = r := by
  induction t generalizing s a with
  | stop y => exact ⟨s,a,0,y,live,by simp,fun _ _ m => ⟨m,rfl,rfl⟩⟩
  | ask q next ih =>
    obtain ⟨⟨i,j⟩,loc⟩ := locality q
    by_cases left : ∃ z, free (insert (i,j) s) z
    case neg =>
      have only (w) (h : free s w) : w = i := by
        by_contra ne
        obtain ⟨k,hk⟩ := h
        exact left ⟨w,k,by simp [ne,hk]⟩
      obtain ⟨z,hz⟩ := live
      obtain ⟨h,ok⟩ := complete a hz
      let o := ans z h q
      obtain ⟨v,c,r,y,lv,le,agree⟩ := ih o s a ⟨z,hz⟩
      refine ⟨v,c,r+1,y,lv,by omega,fun w f m => ?_⟩
      obtain ⟨m',out,cost⟩ := agree w f m
      have eq : ans w f q = o :=
        loc w f z h (by simp [defect,only w m'.1,only z ok.1])
      exact ⟨m',by rw [Tree.run,eq,out],by rw [Tree.reads,eq,cost]⟩
    let u := insert (i,j) s
    obtain ⟨b,back⟩ := advance s a (i,j)
    have fixed : ∃ o, ∀ w f, possible u b w f → ans w f q = o := by
      by_cases e : ∃ w f, possible u b w f
      · obtain ⟨z,h,ok⟩ := e
        have hit : (i,j) ∈ u := Finset.mem_insert_self ..
        exact ⟨ans z h q, fun w f m =>
          loc w f z h ((determined m hit).trans (determined ok hit).symm)⟩
      exact ⟨.eq,fun w f m => (e ⟨w,f,m⟩).elim⟩
    obtain ⟨o,ho⟩ := fixed
    obtain ⟨v,c,r,y,lv,le,agree⟩ := ih o u b left
    refine ⟨v,c,r+1,y,lv,?_,fun w f m => ?_⟩
    · have : u.card ≤ s.card + 1 := Finset.card_insert_le ..
      omega
    obtain ⟨m',out,cost⟩ := agree w f m
    exact ⟨back w f m',by rw [Tree.run,ho w f m',out],by rw [Tree.reads,ho w f m',cost]⟩

/-- Convert any finite vocabulary of geometric questions to an answer
table satisfying the locality hypothesis of the adaptive lower bounds.
The equivalence only enumerates the given positions in the proof. -/
theorem group_drawings [Fintype Q] [NeZero n] (e : Fin n ≃ Cell g d)
    (qs : Q → Question n) :
    ∃ u : Fin g → Picks g d → Space n,
      (∀ w f, Valid (u w f)) ∧
      (∀ w f i, answer (individual i) (u w f) =
        if defect w f (e i) then .gt else .lt) ∧
      ∀ q, ∃ p, ∀ w f z h, (defect w f p ↔ defect z h p) →
        answer (qs q) (u w f) = answer (qs q) (u z h) := by
  obtain ⟨v,hv,ind,locality⟩ := one_sign qs
  let x (w : Fin g) (f : Picks g d) (i : Fin n) := decide (¬defect w f (e i))
  refine ⟨fun w f => v (x w f),fun w f => hv _,fun w f i => ?_,fun q => ?_⟩
  · by_cases h : defect w f (e i) <;> simp [ind,x,h]
  obtain ⟨i,hi⟩ := locality q
  exact ⟨e i,fun w f z h eq => hi _ _ (by simp only [x,eq])⟩

variable [NeZero d]

/-- A correct solver can be forced to inspect every member of g-1 groups. -/
theorem solve_lower [NeZero g] (t : Tree Q (Fin g))
    (ans : Fin g → Picks g d → Q → Ordering)
    (locality : ∀ q, ∃ p, ∀ w f z h, (defect w f p ↔ defect z h p) →
      ans w f q = ans z h q)
    (correct : ∀ w f, Tree.run (ans w f) t = w) :
    ∃ w f, (g-1)*d ≤ Tree.reads (ans w f) t := by
  obtain ⟨s,a,r,y,⟨w,hw⟩,le,agree⟩ :=
    walk t ans locality ∅ (fun _ => 0) ⟨0,0,by simp⟩
  have sub : (Finset.univ.erase y) ×ˢ (Finset.univ : Finset (Fin d)) ⊆ s := by
    rintro ⟨i,j⟩ h
    have ne : i ≠ y := (Finset.mem_erase.mp (Finset.mem_product.mp h).1).1
    by_contra e
    obtain ⟨f,hf⟩ := complete a (w := i) ⟨j,e⟩
    exact ne ((correct i f).symm.trans (agree i f hf).2.1)
  obtain ⟨f,hf⟩ := complete a hw
  refine ⟨w,f,?_⟩
  rw [(agree w f hf).2.2]
  simpa [Finset.card_product] using (Finset.card_le_card sub).trans le

/-- A verifier must separate the proposed winner from any rival. -/
theorem verify_lower (t : Tree Q Bool)
    (ans : Fin g → Picks g d → Q → Ordering)
    (locality : ∀ q, ∃ p, ∀ w f z h, (defect w f p ↔ defect z h p) →
      ans w f q = ans z h q)
    (i j : Fin g) (ne : j ≠ i)
    (correct : ∀ w f, Tree.run (ans w f) t = true ↔ w = i) :
    ∃ w f, d ≤ Tree.reads (ans w f) t := by
  obtain ⟨s,a,r,y,⟨w,hw⟩,le,agree⟩ :=
    walk t ans locality ∅ (fun _ => 0) ⟨i,0,by simp⟩
  obtain ⟨f,hf⟩ := complete a hw
  refine ⟨w,f,?_⟩
  rw [(agree w f hf).2.2]
  by_contra! small
  have avail (l : Fin g) : free s l := by
    by_contra h
    have sub : ({l} : Finset (Fin g)) ×ˢ (Finset.univ : Finset (Fin d)) ⊆ s := by
      rintro ⟨k,m⟩ e
      have eq : k = l := Finset.mem_singleton.mp (Finset.mem_product.mp e).1
      subst k
      by_contra miss
      exact h ⟨m,miss⟩
    have : d ≤ r := by simpa [Finset.card_product] using (Finset.card_le_card sub).trans le
    omega
  obtain ⟨u,hu⟩ := complete a (avail i)
  obtain ⟨v,hv⟩ := complete a (avail j)
  apply ne
  apply (correct j v).mp
  rw [(agree j v hv).2.1,← (agree i u hu).2.1]
  exact (correct i u).mpr rfl

theorem costs (g d : ℕ) (hg : 1 ≤ g) :
    2*g*d = 2*((g-1)*d+d) ∧ 2*g*d + (g-1)*d + d = 3*g*d := by
  obtain ⟨k,rfl⟩ := Nat.exists_eq_succ_of_ne_zero (by omega : g ≠ 0)
  rw [Nat.succ_sub_one,Nat.succ_eq_add_one]
  constructor <;> ring

end Groups
end ReasonRelationships
