import PartitionHandoff

/-! Fixed binary layouts. Coordinates are used only in proofs. A cell index
names a path of midpoint comparisons and a label is fixed at that path. -/
noncomputable section
namespace ReasonPartition.Ratios

/-- Each level asks which half contains z, taking the right half on a tie. -/
def cell (z : ℝ) : ℕ → ℕ
  | 0 => 0
  | j+1 => let a := 2 * cell z j
           if z < ((a:ℝ)+1)/2^(j+1) then a else a+1

theorem encloses {z : ℝ} (lo : 0 ≤ z) (hi : z < 1) (j : ℕ) :
    (cell z j : ℝ) ≤ 2^j*z ∧ 2^j*z < (cell z j : ℝ)+1 := by
  induction j with
  | zero => simp [cell,lo,hi]
  | succ j ih =>
    simp only [cell]
    split <;> rename_i h
    · rw [lt_div_iff₀ (by positivity)] at h
      push_cast at *
      rw [pow_succ] at *
      constructor <;> linarith
    · rw [not_lt,div_le_iff₀ (by positivity)] at h
      push_cast at *
      rw [pow_succ] at *
      constructor <;> linarith

variable {w d : ℕ}
abbrev Pair (w d : ℕ) := Fin (2^w) × Fin (2^d)
def Good (p : Pair w d) : Prop := 0 < p.1.val ∧ 0 < p.2.val
def ratio (p : Pair w d) : ℝ := (p.1.val:ℝ) / p.2.val
def code (w d : ℕ) (r : ℝ) := cell (r/2^w) (w+2*d)

theorem interval {p : Pair w d} (ok : Good p) :
    let i : ℝ := code w d (ratio p)
    i ≤ 2^(2*d)*ratio p ∧ 2^(2*d)*ratio p < i+1 := by
  have pos : 0 < (p.2.val:ℝ) := by exact_mod_cast ok.2
  have one : 1 ≤ (p.2.val:ℝ) := by exact_mod_cast ok.2
  have up : (p.1.val:ℝ) < 2^w := by exact_mod_cast p.1.isLt
  have small : ratio p / 2^w < 1 := by
    rw [div_lt_iff₀ (by positivity),one_mul,ratio,div_lt_iff₀ pos]
    exact up.trans_le (le_mul_of_one_le_right (by positivity) one)
  have h := encloses (by unfold ratio; positivity) small (w+2*d)
  rw [pow_add, mul_comm ((2:ℝ)^w), mul_assoc, mul_div_cancel₀ _ (by positivity)] at h
  exact h

theorem separate {p q : Pair w d} (hp : Good p) (hq : Good q)
    (lt : ratio p < ratio q) : 1 ≤ 2^(2*d)*ratio q - 2^(2*d)*ratio p := by
  have b : 0 < (p.2.val:ℝ) := by exact_mod_cast hp.2
  have e : 0 < (q.2.val:ℝ) := by exact_mod_cast hq.2
  unfold ratio at *
  rw [div_lt_div_iff₀ b e] at lt
  have gap : p.1.val*q.2.val+1 ≤ q.1.val*p.2.val := by
    exact Nat.succ_le_of_lt (by exact_mod_cast lt)
  have gap' : (p.1.val:ℝ)*q.2.val+1 ≤ (q.1.val:ℝ)*p.2.val := by exact_mod_cast gap
  have cap : (p.2.val:ℝ)*q.2.val ≤ 2^(2*d) := by
    rw [two_mul,pow_add]
    exact mul_le_mul (by exact_mod_cast p.2.isLt.le) (by exact_mod_cast q.2.isLt.le)
      e.le (by positivity)
  field_simp
  linarith [mul_le_mul_of_nonneg_left gap' (show (0:ℝ) ≤ 2^(2*d) by positivity)]

theorem unique {p q : Pair w d} (hp : Good p) (hq : Good q)
    (same : code w d (ratio p) = code w d (ratio q)) : ratio p = ratio q := by
  have i := interval hp
  rw [same] at i
  rcases lt_trichotomy (ratio p) (ratio q) with h|h|h
  · linarith [i.1,i.2,(interval hq).1,(interval hq).2,separate hp hq h]
  · exact h
  · linarith [i.1,i.2,(interval hq).1,(interval hq).2,separate hq hp h]

/-- A finite label for each comparison history. No input lengths are
arguments of the choice. Several pairs may represent one and the same ratio. -/
def label (w d i : ℕ) : Option (Pair w d) := by
  classical
  exact if h : ∃ p : Pair w d, Good p ∧ code w d (ratio p) = i then some h.choose else none

/-- Check p by comparing two dyadic multiples of actual lengths. -/
def passes (p : Pair w d) (x y : ℝ) : Prop :=
  (p.2.val:ℝ)/2^w*x = (p.1.val:ℝ)/2^w*y

theorem certified {p : Pair w d} (hp : Good p) {x y : ℝ} (hy : 0 < y) :
    passes p x y ↔ ratio p = x/y := by
  have pos : 0 < (p.2.val:ℝ) := by exact_mod_cast hp.2
  unfold passes ratio
  rw [div_eq_div_iff pos.ne' hy.ne']
  field_simp
  constructor <;> intro h <;> linarith

def readRatio (w d : ℕ) (x y : ℝ) : Option ℝ := by
  classical
  exact (label w d (code w d (x/y))).bind fun p =>
    if Good p ∧ passes p x y then some (ratio p) else none

theorem sound {x y r : ℝ} (hy : 0 < y) (h : readRatio w d x y = some r) : r = x/y := by
  simp only [readRatio,Option.bind_eq_some_iff] at h
  obtain ⟨p,_,h⟩ := h
  split at h
  · rename_i ok
    exact (Option.some.inj h) ▸ (certified ok.1 hy).mp ok.2
  · contradiction

theorem complete {x y : ℝ} (hy : 0 < y) {p : Pair w d} (hp : Good p)
    (rep : ratio p = x/y) : readRatio w d x y = some (x/y) := by
  classical
  have ex : ∃ q : Pair w d, Good q ∧ code w d (ratio q) = code w d (x/y) :=
    ⟨p,hp,by rw [rep]⟩
  obtain ⟨good,same⟩ := ex.choose_spec
  have r := (unique good hp (same.trans (by rw [rep]))).trans rep
  rw [readRatio,label,dite_eq_left ex]
  simp [good,(certified good hy).mpr r,r]

variable {n : ℕ}

/-- PARTITION on actual pieces, with no promise about a proposed split. -/
def Balanced (x : Fin n → ℝ) :=
  ∃ s : Finset (Fin n), 2*(∑ i ∈ s, x i) = ∑ i, x i

theorem rescale {x : Fin n → ℝ} {y : ℝ} (hy : 0 < y) :
    Balanced (fun i => x i/y) ↔ Balanced x := by
  unfold Balanced
  simp only [← Finset.sum_div,← mul_div_assoc,div_left_inj₀ hy.ne']

/-- The successful branches are labelled on the finite set of candidate
vectors. Failure dispatches to the exact check of all assignments. -/
def Fast (w : Fin n → ℕ) (j : Fin n) (x r : Fin n → ℝ) :=
  ∀ i, readRatio (w i) (w j) (x i) (x j) = some (r i)

theorem fast_correct {w : Fin n → ℕ} {j : Fin n} {x r : Fin n → ℝ}
    (hy : 0 < x j) (h : Fast w j x r) : Balanced r ↔ Balanced x := by
  have e : r = fun i => x i/x j := funext fun i => sound hy (h i)
  rw [e, rescale hy]

theorem all_inputs (w a : Fin n → ℕ) (j : Fin n) (pos : ∀ i, 0 < a i)
    (fits : ∀ i, a i < 2^w i) {u : ℝ} (hu : 0 < u) :
    let x := fun i => (a i:ℝ)*u
    ∃ r, Fast w j x r ∧ (Balanced r ↔ Balanced x) := by
  intro x
  have hy : 0 < x j := mul_pos (by exact_mod_cast pos j) hu
  have h : Fast w j x (fun i => x i/x j) := by
    intro i
    let p : Pair (w i) (w j) := (⟨a i,fits i⟩,⟨a j,fits j⟩)
    apply complete hy (p:=p) ⟨pos i,pos j⟩
    simp [ratio,p,x,mul_div_mul_right _ _ hu.ne']
  exact ⟨_,h,fast_correct hy h⟩

/-- Halve x w times, bisect y w+2d times, then form two dyadic
multiples with at most w bisections each for the exact check. -/
theorem budget (w : Fin n → ℕ) (j : Fin n) (narrow : ∀ i, w j ≤ w i)
    (pos : ∀ i, 0 < w i) :
    (∑ i, (w i+2*w j+1)) ≤ 4*∑ i, w i ∧
    (∑ i, (w i+(w i+2*w j)+2*w i)) ≤ 6*∑ i, w i := by
  constructor <;> rw [Finset.mul_sum] <;> apply Finset.sum_le_sum <;>
    intro i _ <;> have := narrow i <;> have := pos i <;> omega

/-- One step of the dyadic comparison on the two exterior segments. -/
theorem bisect (x y a b : ℝ) (hx : 0 ≤ x) (hy : 0 < y) (ab : a < b) (ha : 0 ≤ a) :
    let l := -2-a*y
    let r := -2-b*y
    let mid := (l+r)/2
    r < mid ∧ mid < l ∧ mid = -2-((a+b)/2)*y ∧
      (|2+x| < |mid| ↔ x/y < (a+b)/2) := by
  intro l r mid
  have lt : r < l := sub_lt_sub_left (mul_lt_mul_of_pos_right ab hy) _
  have neg : l ≤ -2 := sub_le_self _ (mul_nonneg ha hy.le)
  have eq : mid = -2-((a+b)/2)*y := by unfold mid l r; ring
  refine ⟨by unfold mid; linarith,by unfold mid; linarith,eq,?_⟩
  rw [abs_of_neg (show mid < 0 by unfold mid; linarith),div_lt_iff₀ hy]
  rw [abs_of_nonneg (by linarith)]
  constructor <;> intro h <;> linarith

/-- Place an interior point by taking successive midpoints, choosing
the next interval in advance. The last index is a placement budget. -/
inductive Dyadic : ℝ → ℝ → ℝ → ℕ → Prop
  | middle {a b : ℝ} {k : ℕ} : a ≠ b → Dyadic a b ((a+b)/2) (k+1)
  | near {a b z : ℝ} {k : ℕ} :
      a ≠ b → Dyadic a ((a+b)/2) z k → Dyadic a b z (k+1)
  | far {a b z : ℝ} {k : ℕ} :
      a ≠ b → Dyadic ((a+b)/2) b z k → Dyadic a b z (k+1)

theorem multiple (k p : ℕ) (lo : 0 < p) (hi : p < 2^k) (a b : ℝ) (ne : a ≠ b) :
    Dyadic a b (a + (p:ℝ)/2^k*(b-a)) k := by
  induction k generalizing a b p with
  | zero => simp at hi; omega
  | succ k ih =>
    rw [pow_succ] at hi ⊢
    rcases lt_trichotomy p (2^k) with lt|eq|gt
    · convert Dyadic.near ne (ih p lo lt a ((a+b)/2) (by intro h; apply ne; linarith)) using 1
      ring
    · subst p
      push_cast
      convert Dyadic.middle (k:=k) ne using 1
      field_simp
      ring
    · have e : ((p-2^k:ℕ):ℝ) = p-(2:ℝ)^k := by
        rw [Nat.cast_sub gt.le,Nat.cast_pow,Nat.cast_ofNat]
      convert Dyadic.far ne (ih (p-2^k) (by omega) (by omega) ((a+b)/2) b
        (by intro h; apply ne; linarith)) using 1
      rw [e]
      field_simp
      ring

/-- The path index is obtained only by comparing actual distances from
A to the stationary copy and the midpoint of the current interval. Each
successor costs one midpoint and one read. -/
inductive Search (X y : ℝ) : ℕ → ℕ → ℝ → ℝ → Prop
  | start : Search X y 0 0 (-2) (-2-y)
  | step {k i : ℕ} {a b : ℝ} : Search X y k i a b → b < a →
      Search X y (k+1) (if |X| < |((a+b)/2)| then 2*i else 2*i+1)
        (if |X| < |((a+b)/2)| then a else ((a+b)/2)) (if |X| < |((a+b)/2)| then ((a+b)/2) else b)

theorem follow (x y : ℝ) (hx : 0 ≤ x) (hy : 0 < y) (k : ℕ) :
    let i := cell (x/y) k
    Search (2+x) y k i (-2-(i:ℝ)/2^k*y) (-2-((i:ℝ)+1)/2^k*y) := by
  induction k with
  | zero => simpa [cell] using Search.start (X:=2+x) (y:=y)
  | succ k ih =>
    let i := cell (x/y) k
    let a := (i:ℝ)/2^k
    let b := ((i:ℝ)+1)/2^k
    have lt : a < b := (div_lt_div_iff_of_pos_right (by positivity)).mpr (by linarith)
    obtain ⟨l,r,mid,cmp⟩ := bisect x y a b hx hy lt (by unfold a; positivity)
    have half : (a+b)/2 = ((↑(2*i:ℕ):ℝ)+1)/2^(k+1) := by
      unfold a b
      push_cast
      rw [pow_succ]
      ring
    rw [half] at cmp
    have step := Search.step ih (lt_trans l r)
    change Search (2+x) y (k+1)
      (if |2+x| < |((-2-a*y)+(-2-b*y))/2| then 2*i else 2*i+1)
      (if |2+x| < |((-2-a*y)+(-2-b*y))/2| then -2-a*y else ((-2-a*y)+(-2-b*y))/2)
      (if |2+x| < |((-2-a*y)+(-2-b*y))/2| then ((-2-a*y)+(-2-b*y))/2 else -2-b*y) at step
    simp only [cmp] at step
    simp only [cell,← show i = cell (x/y) k from rfl]
    split <;> rename_i ans <;> simp only [ans, ite_true, ite_false] at step <;>
      convert step using 1 <;> simp only [a,b] <;> push_cast <;> rw [pow_succ] <;> ring

def Measured (w d : ℕ) (x y r : ℝ) : Prop :=
    let X := 2+x/2^w
    let i := code w d (x/y)
    Dyadic 2 (2+x) X w ∧ (∃ a b, Search X y (w+2*d) i a b) ∧
    ∃ p : Pair w d, label w d i = some p ∧ ratio p = r ∧
      ∃ u v, Dyadic 2 (2+x) u w ∧ Dyadic (-2) (-2-y) v w ∧ |u| = |v|

/-- Every fitting piece admits a path of the physical comparisons,
including both exact dyadic multiples, with the correct ratio at its leaf. -/
theorem measurements {x y : ℝ} (hx : 0 < x) (hy : 0 < y) (le : d ≤ w) (dw : 0 < d)
    {r : ℝ} (ok : readRatio w d x y = some r) :
    Measured w d x y r := by
  unfold Measured
  intro X i
  have big : 1 < (2:ℕ)^w := one_lt_pow₀ (by decide) (by omega)
  have base := multiple w 1 (by decide) big 2 (2+x) (by linarith)
  have tracePath := follow (x/2^w) y (by positivity) hy (w+2*d)
  rw [div_right_comm] at tracePath
  refine ⟨?_,⟨_,_,tracePath⟩,?_⟩
  · convert base using 1
    unfold X
    push_cast
    ring
  simp only [readRatio,Option.bind_eq_some_iff] at ok
  obtain ⟨p,path,h⟩ := ok
  split at h
  · rename_i valid
    have u := multiple w p.2.val valid.1.2 (p.2.isLt.trans_le
      (Nat.pow_le_pow_right (by decide) le)) 2 (2+x) (by linarith)
    have v := multiple w p.1.val valid.1.1 p.1.isLt (-2) (-2-y) (by linarith)
    refine ⟨p,path,Option.some.inj h,_,_,u,v,?_⟩
    have eq := valid.2
    unfold passes at eq
    apply abs_eq_abs.mpr
    right
    linarith
  · contradiction

/-- Existence of a correct comparison path for every field of every
fitting list, at arbitrary positive scale. No path is assumed as input. -/
theorem solve_layout (w a : Fin n → ℕ) (j : Fin n) (narrow : ∀ i, w j ≤ w i)
    (pos : ∀ i, 0 < a i) (fits : ∀ i, a i < 2^w i) {u : ℝ} (hu : 0 < u) :
    let x := fun i => (a i:ℝ)*u
    ∃ r, Fast w j x r ∧ (Balanced r ↔ Balanced x) ∧
      ∀ i, Measured (w i) (w j) (x i) (x j) (r i) := by
  intro x
  obtain ⟨r,fast,correct⟩ := all_inputs w a j pos fits hu
  have positive (i : Fin n) : 0 < x i := mul_pos (by exact_mod_cast pos i) hu
  have width : 0 < w j := by
    by_contra! h
    have f := fits j
    rw [show w j = 0 by omega,pow_zero] at f
    have := pos j
    omega
  exact ⟨r,fast,correct,fun i =>
    measurements (positive i) (positive j) (narrow i) width (fast i)⟩

open Handoff
variable {s : Finset ℕ} {c : ℕ}

/-- Build twice a known length, reusing its role if already constructed.
All equalities of positions here are resolved in the prescribed leaf. -/
theorem twice (h : Build s c) (z : 0 ∈ s) {a : ℕ} (ha : a ∈ s) :
    ∃ t k, Build t k ∧ s ⊆ t ∧ 2*a ∈ t ∧ k ≤ c+1 := by
  by_cases e : 2*a ∈ s
  · exact ⟨s,c,h,Finset.Subset.refl _,e,by omega⟩
  have ne : 0 ≠ a := by rintro rfl; simp [z] at e
  exact ⟨_,_,h.step z ha ne e (.inl (by omega)),Finset.subset_insert _ _,by simp,le_rfl⟩

theorem add (h : Build s c) (z : 0 ∈ s) {a b : ℕ} (ha : a ∈ s) (hb : b ∈ s) :
    ∃ t k, Build t k ∧ s ⊆ t ∧ a+b ∈ t ∧ k ≤ c+3 := by
  obtain ⟨u,l,hu,su,da,cl⟩ := twice h z ha
  obtain ⟨v,r,hv,uv,db,lr⟩ := twice hu (su z) (su hb)
  have sv := Finset.Subset.trans su uv
  by_cases e : a+b ∈ v
  · exact ⟨v,r,hv,sv,e,by omega⟩
  have ne : 2*a ≠ 2*b := by
    intro eq
    exact e ((show 2*b = a+b by omega) ▸ db)
  exact ⟨_,_,hv.step (uv da) db ne e (.inr (by omega)),
    Finset.Subset.trans sv (Finset.subset_insert _ _),by simp,by omega⟩

theorem digits (h : Build s c) (z : 0 ∈ s) (one : 1 ∈ s) (a w : ℕ) (fits : a < 2^w) :
    ∃ t k, Build t k ∧ s ⊆ t ∧ a ∈ t ∧ k ≤ c+4*w := by
  induction w generalizing a with
  | zero =>
    have eq : a = 0 := by simp at fits; omega
    exact ⟨s,c,h,Finset.Subset.refl _,eq.symm ▸ z,by omega⟩
  | succ w ih =>
    rw [pow_succ] at fits
    obtain ⟨t,k,ht,st,half,ck⟩ := ih (a/2) (by omega)
    obtain ⟨u,l,hu,tu,dbl,kl⟩ := twice ht (st z) half
    have su := Finset.Subset.trans st tu
    rcases Nat.mod_two_eq_zero_or_one a with e|e
    · exact ⟨u,l,hu,su,by rwa [show 2*(a/2) = a by omega] at dbl,by omega⟩
    obtain ⟨v,r,hv,uv,extra,lr⟩ := add hu (su z) dbl (su one)
    exact ⟨v,r,hv,Finset.Subset.trans su uv,
      by rwa [show 2*(a/2)+1 = a by omega] at extra,by omega⟩

/-- Each entry is (length, field width). Every prefix endpoint must persist. -/
def Cuts (s : Finset ℕ) (a : ℕ) : List (ℕ × ℕ) → Prop
  | [] => a ∈ s
  | (x,_)::xs => a ∈ s ∧ Cuts s (a+x) xs

theorem prefixes (h : Build s c) (z : 0 ∈ s) (one : 1 ∈ s) {a : ℕ} (ha : a ∈ s)
    (xs : List (ℕ × ℕ)) (ok : ∀ p ∈ xs, 0 < p.1 ∧ p.1 < 2^p.2) :
    ∃ t k, Build t k ∧ s ⊆ t ∧ Cuts t a xs ∧ k ≤ c+7*(xs.map Prod.snd).sum := by
  induction xs generalizing s c a with
  | nil => exact ⟨s,c,h,Finset.Subset.refl _,ha,by simp⟩
  | cons p xs ih =>
    obtain ⟨x,w⟩ := p
    obtain ⟨pos,fit⟩ := ok (x,w) (by simp)
    change 0 < x at pos
    change x < 2^w at fit
    have width : 0 < w := Nat.pos_of_ne_zero (by rintro rfl; simp at fit; omega)
    obtain ⟨u,l,hu,su,hx,cl⟩ := digits h z one x w fit
    obtain ⟨v,r,hv,uv,sum,lr⟩ := add hu (su z) (su ha) hx
    have sv := Finset.Subset.trans su uv
    obtain ⟨t,k,ht,vt,cuts,rk⟩ := ih hv (sv z) (sv one) sum (fun q hq => ok q (by simp [hq]))
    exact ⟨t,k,ht,Finset.Subset.trans sv vt,⟨vt (sv ha),cuts⟩,by simp; omega⟩

def bits (p : ℕ × ℕ) := List.ofFn fun i : Fin p.2 => p.1.testBit i.val
def Valid (xs : List (ℕ × ℕ)) := ∀ p ∈ xs, 0 < p.1 ∧ p.1 < 2^p.2

/-- A path through the flags in a fixed layout specifies at most one list. -/
theorem identify {xs ys : List (ℕ × ℕ)} (hx : Valid xs) (hy : Valid ys)
    (layout : xs.map Prod.snd = ys.map Prod.snd) (path : xs.flatMap bits = ys.flatMap bits) :
    xs = ys := by
  induction xs generalizing ys with
  | nil => cases ys <;> simp_all
  | cons p xs ih =>
    cases ys with
    | nil => simp at layout
    | cons q ys =>
      obtain ⟨x,w⟩ := p
      obtain ⟨y,v⟩ := q
      simp only [List.map_cons,List.cons.injEq] at layout
      obtain ⟨rfl,rest⟩ := layout
      simp only [List.flatMap_cons] at path
      obtain ⟨first,last⟩ := List.append_inj path (by simp [bits])
      have eq : x = y := by
        apply Nat.eq_of_testBit_eq
        intro i
        by_cases lt : i < w
        · exact congrFun (List.ofFn_injective first) ⟨i,lt⟩
        have cap : 2^w ≤ (2:ℕ)^i := Nat.pow_le_pow_right (by decide) (by omega)
        rw [Nat.testBit_lt_two_pow (((hx (x,w) (by simp)).2).trans_le cap),
            Nat.testBit_lt_two_pow (((hy (y,w) (by simp)).2).trans_le cap)]
      rw [eq,ih (fun r hr => hx r (by simp [hr])) (fun r hr => hy r (by simp [hr])) rest last]

theorem requests (xs : List (ℕ × ℕ)) :
    ∃ f : Request (xs.map Prod.snd).sum, List.ofFn f = xs.flatMap bits ∧
      ∃ p, Flags f p := by
  have len : (xs.flatMap bits).length = (xs.map Prod.snd).sum := by
    simp [List.length_flatMap,bits]
  generalize (xs.map Prod.snd).sum = m at *
  subst m
  exact ⟨_, List.ofFn_get _, feasible _⟩

theorem construct_all (xs : List (ℕ × ℕ)) (ok : Valid xs)
    {f : Request n} {p : Fin n → ℝ} (flags : Flags f p) (data : List.ofFn f = xs.flatMap bits) :
    List.ofFn (flagsRead p) = xs.flatMap bits ∧
    ∃ s c, Realized p s c ∧ Cuts s 0 xs ∧ n+3*c ≤ 22*n := by
  have size := congrArg List.length data
  simp [List.length_flatMap,bits] at size
  change n = (xs.map Prod.snd).sum at size
  obtain ⟨s,c,h,_,cuts,cap⟩ :=
    prefixes Build.start (by simp) (by simp) (a:=0) (by simp) xs ok
  exact ⟨by rw [show flagsRead p = f from funext (read_flags flags),data],
    s,c,realize flags h,cuts,by omega⟩

theorem write_note (h : Build s c) (z : 0 ∈ s) {a b : ℕ} (ha : a ∈ s) (hb : b ∈ s)
    (pos : 0 < a) (lt : a < b) (yes : Prop) [Decidable yes] :
    ∃ t k u, Build t k ∧ s ⊆ t ∧ u ∈ t ∧ b < u ∧ (u = 2*b ↔ yes) ∧ k ≤ c+1 := by
  by_cases ans : yes
  · obtain ⟨t,k,ht,st,mem,cap⟩ := twice h z hb
    exact ⟨t,k,_,ht,st,mem,by omega,by simp [ans],cap⟩
  by_cases mem : 2*b-a ∈ s
  · exact ⟨s,c,_,h,Finset.Subset.refl _,mem,by omega,by simp [ans]; omega,by omega⟩
  exact ⟨_,_,2*b-a,h.step ha hb lt.ne mem (.inl (by omega)),Finset.subset_insert _ _,
    by simp,by omega,by simp [ans]; omega,le_rfl⟩

/-- The pair example fits this layout even on the alternatives. -/
theorem hard_layout (m : ℕ) :
    2 < (2:ℕ)^2 ∧ 3 < (2:ℕ)^2 ∧ 4*m < 2^(m+2) ∧ 2+2*m*2+(m+2) = 5*m+4 := by
  rw [pow_add]
  have := Nat.lt_two_pow_self (n:=m)
  omega

end ReasonPartition.Ratios
