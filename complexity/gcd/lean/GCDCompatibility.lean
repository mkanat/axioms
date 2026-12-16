import ReasonGCD

/-! Joint budgets for GCD. Exact read profiles without imposed placements,
the finite recurrence, and its application to a freely directed helper. -/
noncomputable section
namespace ReasonGCD.Compatibility
open Profiles

def side (a b : ℕ) (i : Fin 3) : ℕ := if i = 0 then a else if i = 1 then b else a+b

def ask (i j : Fin 3) (half : Bool) (a b : ℕ) :=
  compare ((if half then 2 else 1) * side a b i) (side a b j)

-- Even allowing any two of the three distances as operands.
theorem shared_answer : ∀ (i j : Fin 3) (half : Bool),
    ask i j half 2 3 = ask i j half 1 1 ∨
    ask i j half 2 3 = ask i j half 1 2 := by decide

-- 'none' allows an arbitrary further computation. 'some i' returns side i immediately.
theorem impossible (i j : Fin 3) (half : Bool) (next : Ordering → Option (Fin 3))
    (a : next (ask i j half 1 1) ≠ none) (b : next (ask i j half 1 2) ≠ none) :
    ∃ s, next (ask i j half 2 3) = some s ∧ side 2 3 s ≠ Nat.gcd 2 3 := by
  have stop : next (ask i j half 2 3) ≠ none := by
    rcases shared_answer i j half with h|h
    · exact h.symm ▸ a
    · exact h.symm ▸ b
  obtain ⟨s,hs⟩ := Option.ne_none_iff_exists'.mp stop
  exact ⟨s,hs,(by decide : ∀ z, side 2 3 z ≠ Nat.gcd 2 3) s⟩

theorem ties (a b : ℕ) :
    (ask 0 1 false a b = .eq ↔ a = b) ∧
    (ask 0 1 true a b = .eq ↔ 2*a = b) := by simp [ask,side]

theorem correct (a b : ℕ) (h : a = b ∨ 2*a = b) : Nat.gcd a b = a := by
  apply Nat.gcd_eq_left
  rcases h with h|h
  · exact h ▸ dvd_refl _
  · rw [← h]; exact dvd_mul_left _ _

theorem passes : 2 * ((1/3:ℝ)^1 / volume 0 0) = 2/15 ∧ (2/15:ℝ) < 1 := by
  norm_num [volume]

abbrev Key := Fin 3

/-- Left third, midpoint, right third, in order. -/
def cut (i : Key) (a b : ℕ) :=
  if i = 0 then compare (2*a) b else
  if i = 1 then compare a b else compare a (2*b)

theorem read_cut (a b : ℕ) :
    ask 0 1 true a b = cut 0 a b ∧ ask 0 1 false a b = cut 1 a b ∧
    (ask 1 0 true a b).swap = cut 2 a b := by
  simp [ask,side,cut,Nat.compare_eq_ite_lt]
  split_ifs <;> first | rfl | omega

theorem tie_correct (a b : ℕ) :
    (cut 0 a b = .eq → Nat.gcd a b = a) ∧
    (cut 1 a b = .eq → Nat.gcd a b = a) ∧
    (cut 2 a b = .eq → Nat.gcd a b = b) := by
  simp [cut]
  exact ⟨fun e => correct a b (.inr e),fun e => correct a b (.inl e),fun e =>
    by rw [Nat.gcd_comm]; exact correct b a (.inr e.symm)⟩

def pattern (ans : Key → Ordering) (i j : Fin 3) (half : Bool) : Ordering :=
  if half then
    ![![Ordering.gt,ans 0,ans 1], ![(ans 2).swap,.gt,(ans 1).swap], ![.gt,.gt,.gt]] i j
  else
    ![![Ordering.eq,ans 1,.lt], ![(ans 1).swap,.eq,.lt], ![.gt,.gt,.eq]] i j

/-- Every elementary read is constant or a single cut up to reversal. -/
theorem classify {a b : ℕ} (ha : 0 < a) (hb : 0 < b)
    (i j : Fin 3) (half : Bool) :
    ask i j half a b = pattern (fun k => cut k a b) i j half := by
  fin_cases i <;> fin_cases j <;> cases half <;>
    simp [ask, side, pattern, cut, Nat.compare_eq_ite_lt, ha.ne', hb.ne'] <;>
    split_ifs <;> first | rfl | omega

theorem gap {a b : ℕ} (ha : 0 < a) (hb : 0 < b)
    (miss : ∀ k, cut k a b ≠ .eq) :
    ∃ u v : ℕ, 0 < u ∧ 0 < v ∧ (∀ k, cut k a b = cut k u v) ∧
      (∀ i : Fin 3, side u v i ≠ Nat.gcd u v) := by
  have l := miss 0
  have m := miss 1
  have r := miss 2
  simp [cut] at l m r
  rcases lt_trichotomy (2*a) b with h|h|h
  · refine ⟨2,5,by decide,by decide,?_,by decide⟩
    intro k; fin_cases k <;> simp [cut, Nat.compare_eq_ite_lt] <;> split_ifs <;> omega
  · contradiction
  by_cases p : a < b
  · refine ⟨2,3,by decide,by decide,?_,by decide⟩
    intro k; fin_cases k <;> simp [cut, Nat.compare_eq_ite_lt] <;> split_ifs <;> first | rfl | omega
  by_cases q : a < 2*b
  · refine ⟨3,2,by decide,by decide,?_,by decide⟩
    intro k; fin_cases k <;> simp [cut, Nat.compare_eq_ite_lt] <;> split_ifs <;> first | rfl | omega
  refine ⟨5,2,by decide,by decide,?_,by decide⟩
  intro k; fin_cases k <;> simp [cut, Nat.compare_eq_ite_lt] <;> split_ifs <;> first | rfl | omega

/-- A strict answer continues on the corresponding side. A tie reports
a correct arm immediately. Outside the tested paths we may fall back. -/
inductive Search where
  | fallback
  | ask (pivot : Key) (left right : Search)

def depth : Search → Key → WithTop ℕ
  | .fallback, _ => ⊤
  | .ask j l r, i => if i = j then 1 else 1 + (if i < j then depth l i else depth r i)

def row (i : Fin 5) (k : Key) : ℕ :=
  ![![2,1,2], ![1,2,3], ![1,3,2], ![2,3,1], ![3,2,1]] i k

theorem combine : ∀ (j : Key) (a b : Fin 5), ∃ i : Fin 5, ∀ k : Key,
    row i k ≤ if k = j then 1 else 1 + row (if k < j then a else b) k := by decide

theorem dominates (t : Search) : ∃ i, ∀ k, ↑(row i k) ≤ depth t k := by
  induction t with
  | fallback => exact ⟨0,fun _ => by rw [depth]; exact le_top⟩
  | ask j l r L R =>
    obtain ⟨a,ha⟩ := L
    obtain ⟨b,hb⟩ := R
    obtain ⟨i,hi⟩ := combine j a b
    refine ⟨i,fun k => ?_⟩
    apply (WithTop.coe_le_coe.mpr (hi k)).trans
    rw [depth]
    split
    · simp
    · split <;> simp only [WithTop.coe_add, WithTop.coe_one] <;>
        first | exact add_le_add le_rfl (ha k) | exact add_le_add le_rfl (hb k)

open Search (fallback)
def leaf (k : Key) := Search.ask k fallback fallback

def tree (i : Fin 5) : Search :=
  ![.ask 1 (leaf 0) (leaf 2),
    .ask 0 fallback (.ask 1 fallback (leaf 2)),
    .ask 0 fallback (.ask 2 (leaf 1) fallback),
    .ask 2 (.ask 0 fallback (leaf 1)) fallback,
    .ask 2 (.ask 1 (leaf 0) fallback) fallback] i

theorem attained : ∀ i k, depth (tree i) k = ↑(row i k) := by decide

theorem exact_rows (r : Key → WithTop ℕ) :
    (∃ t, ∀ k, depth t k ≤ r k) ↔ ∃ i, ∀ k, ↑(row i k) ≤ r k := by
  constructor
  · rintro ⟨t,h⟩
    obtain ⟨i,hi⟩ := dominates t
    exact ⟨i,fun k => (hi k).trans (h k)⟩
  · rintro ⟨i,h⟩
    exact ⟨tree i,fun k => by rw [attained]; exact h k⟩

/-- An unplaced helper can be put beyond all current positions. For
any ordered triple that uses a helper, the right gap then exceeds
twice the left gap. All such triples give the same answer table. -/
theorem distant (a b : ℕ) (ha : 0 < a) (hb : 2*a < b) (i j : Fin 3) (half : Bool) :
    ask i j half a b = ask i j half 1 3 := by
  have eq : ∀ k, cut k a b = cut k 1 3 := by
    intro k
    fin_cases k <;> simp [cut,Nat.compare_eq_ite_lt] <;> split_ifs <;> omega
  rw [classify ha (by omega) i j half, classify (by decide : 0 < 1) (by decide : 0 < 3)]
  simp only [eq]

theorem place_far (n v w : ℕ) (lo : v < w) (hi : w ≤ n) :
    n < 10*n ∧ 2*(w-v) < 10*n-w ∧ n < 10*n-w := by omega

def arms (i : Key) := ![(1,2),(1,1),(2,1)] i
def neighborArms (i : Key) := ![(2,5),(2,3),(3,2)] i

theorem must_test : ∀ i : Key, (∀ j : Key, i ≠ j →
    cut j (arms i).1 (arms i).2 = cut j (neighborArms i).1 (neighborArms i).2) ∧
    (∀ k, side (neighborArms i).1 (neighborArms i).2 k ≠
      Nat.gcd (neighborArms i).1 (neighborArms i).2) ∧
    (∀ j : Key, cut j (arms i).1 (arms i).2 = compare i.val j.val) := by decide

theorem incomparable : ∀ i j : Fin 5, (∀ k, row i k ≤ row j k) → i = j := by decide
theorem all_three (r : ℕ) :
    (∃ t, ∀ k, depth t k ≤ ↑r) ↔ 2 ≤ r := by
  rw [exact_rows]
  constructor
  · rintro ⟨i,h⟩
    have high : ∀ j : Fin 5, ∃ k, 2 ≤ row j k := by decide
    obtain ⟨k,le⟩ := high i
    exact le.trans (WithTop.coe_le_coe.mp (h k))
  · intro le
    have low : ∀ k, row 0 k ≤ 2 := by decide
    exact ⟨0,fun k => WithTop.coe_le_coe.mpr ((low k).trans le)⟩

/-- The two permutations have identical sums at every price on a
read count, but only the second read budget is attainable. -/
theorem permutation :
    (¬ ∃ t, ∀ k, depth t k ≤ ↑(row 0 (![1,0,2] k))) ∧
    (∃ t, ∀ k, depth t k ≤ ↑(row 0 k)) := by
  rw [exact_rows, exact_rows]
  decide

theorem no_sum {M : Type} [AddCommMonoid M] [Preorder M] (price : ℕ → M) (cap : M) :
    ¬ ∀ r : Key → ℕ, (∃ t, ∀ k, depth t k ≤ ↑(r k)) ↔
      price (r 0) + price (r 1) + price (r 2) ≤ cap := by
  intro h
  have good := (h (row 0)).mp permutation.2
  apply permutation.1
  apply (h (fun i => row 0 (![1,0,2] i))).mpr
  change price 1 + price 2 + price 2 ≤ cap
  rw [add_comm (price 1)]
  exact good

theorem fourth_misses : ∀ k, cut k 1 4 ≠ .eq := by decide

open scoped Classical

structure Bill where
  r : ℕ
  f : ℕ
  c : ℕ
  deriving DecidableEq

def Bill.add (a b : Bill) : Bill := ⟨a.r+b.r,a.f+b.f,a.c+b.c⟩

abbrev Limits := Input → Option Bill

/-- An instruction can have many results even at one actual configuration.
Only the answer, never the resulting configuration, selects the continuation.
Placements use a single answer. -/
structure Rules (W A O : Type) where
  fee : A → Bill
  step : W → A → Fin 3 → W → Prop
  goal : Input → W → O → Prop

inductive Plan (A O : Type) where
  | resume
  | report (out : O)
  | act (a : A) (branch : Fin 3 → Plan A O)

variable {W A O : Type} (g : Rules W A O) (b : Limits)

def affordable (x : Input) (p : Bill) :=
  ∀ t, b x = some t → p.f ≤ t.f ∧ p.c ≤ t.c

/-- Independent check on each actual configuration. 'resume' invokes
the ordinary GCD fallback only on inputs without a budget. -/
def runs (x : Input) (w : W) (p : Bill) : ℕ → Plan A O → Prop
  | _, .resume => b x = none
  | _, .report o => g.goal x w o ∧ ∀ t, b x = some t → p.r ≤ t.r
  | 0, .act .. => False
  | d+1, .act a next => affordable b x (p.add (g.fee a)) ∧
      (∃ i v, g.step w a i v) ∧
      ∀ i v, g.step w a i v → runs x v (p.add (g.fee a)) d (next i)

abbrev Cases (W : Type) := Set (Input × W)

def follow (s : Cases W) (a : A) (i : Fin 3) : Cases W :=
  {z | ∃ w, (z.1,w) ∈ s ∧ g.step w a i z.2}

def legal (s : Cases W) (p : Bill) (a : A) :=
  ∀ x w, (x,w) ∈ s → affordable b x (p.add (g.fee a)) ∧ ∃ i v, g.step w a i v

def live (s : Cases W) (x : Input) (t : Bill) :=
  b x = some t ∧ ∃ w, (x,w) ∈ s

/-- 'shift' is zero for the least uniform read limit. For varying read
limits put shift x = B - R(x), where B bounds all the R(x). -/
def finish (shift : Input → ℕ) (s : Cases W) (p : Bill) : WithTop ℕ :=
  if ∀ x w, (x,w) ∈ s → b x = none then 0
  else if ∃ o, ∀ x w, (x,w) ∈ s → g.goal x w o then
    ⨆ x, ⨆ t, ⨆ (_ : live b s x t), (↑(p.r + shift x) : WithTop ℕ)
  else ⊤

def value (shift : Input → ℕ) : ℕ → Cases W → Bill → WithTop ℕ
  | 0, s, p => finish g b shift s p
  | d+1, s, p => min (finish g b shift s p)
      (⨅ a : {a // legal g b s p a}, ⨆ i : Fin 3,
        value shift d (follow g s a.val i) (p.add (g.fee a.val)))

theorem choose_min {I : Type} (v : I → WithTop ℕ) (B : ℕ) :
    (⨅ i, v i) ≤ ↑B ↔ ∃ i, v i ≤ ↑B := by
  constructor
  · intro le
    by_contra! h
    have big : (↑(B+1) : WithTop ℕ) ≤ ⨅ i, v i := by
      apply le_iInf
      intro i
      cases e : v i with
      | top => exact le_top
      | coe n =>
        have lt := h i
        rw [e] at lt
        exact WithTop.coe_le_coe.mpr (WithTop.coe_lt_coe.mp lt)
    exact (Nat.not_succ_le_self B) (WithTop.coe_le_coe.mp (big.trans le))
  · rintro ⟨i,h⟩
    exact iInf_le_of_le i h

variable (shift : Input → ℕ) (B : ℕ)
  (calibrate : ∀ x t, b x = some t → shift x + t.r = B)

include calibrate in
theorem finish_iff (s : Cases W) (p : Bill) :
    finish g b shift s p ≤ ↑B ↔
    (∀ x w, (x,w) ∈ s → b x = none) ∨
    (∃ o, ∀ x w, (x,w) ∈ s → g.goal x w o ∧ ∀ t, b x = some t → p.r ≤ t.r) := by
  unfold finish
  split
  · rename_i no
    exact iff_of_true (by simp) (.inl no)
  rename_i active
  rw [or_iff_right active]
  split
  · rename_i out
    simp only [iSup_le_iff]
    constructor
    · intro h
      obtain ⟨o,ho⟩ := out
      refine ⟨o,fun x w mem => ⟨ho x w mem,fun t e => ?_⟩⟩
      have pr := h x t ⟨e,w,mem⟩
      have := calibrate x t e
      have cost : p.r + shift x ≤ B := WithTop.coe_le_coe.mp pr
      omega
    · rintro ⟨o,ho⟩ x t ⟨e,w,mem⟩
      have pr := (ho x w mem).2 t e
      have := calibrate x t e
      exact WithTop.coe_le_coe.mpr (show p.r + shift x ≤ B by omega)
  · rename_i bad
    refine iff_of_false (WithTop.not_top_le_coe _) ?_
    rintro ⟨o,h⟩
    exact bad ⟨o,fun x w mem => (h x w mem).1⟩

/- The numerical test constructs a single finite tree. Every possible
result with a given answer must pass the SAME subtree. -/
include calibrate in
theorem value_iff (d : ℕ) (s : Cases W) (p : Bill) :
    value g b shift d s p ≤ ↑B ↔
      ∃ plan, ∀ x w, (x,w) ∈ s → runs g b x w p d plan := by
  induction d generalizing s p with
  | zero =>
    rw [value, finish_iff g b shift B calibrate]
    constructor
    · rintro (h|⟨o,h⟩)
      · exact ⟨.resume,fun x w m => by rw [runs]; exact h x w m⟩
      · exact ⟨.report o,fun x w m => by rw [runs]; exact h x w m⟩
    · rintro ⟨t,h⟩
      cases t with
      | resume => exact .inl fun x w m => by simpa [runs] using h x w m
      | report o => exact .inr ⟨o,fun x w m => by simpa [runs] using h x w m⟩
      | act => exact .inl fun x w m => by have := h x w m; simp [runs] at this
  | succ d ih =>
    rw [value,min_le_iff,finish_iff g b shift B calibrate,choose_min]
    simp only [iSup_le_iff, ih]
    constructor
    · rintro ((h|⟨o,h⟩)|⟨a,h⟩)
      · exact ⟨.resume,fun x w m => by rw [runs]; exact h x w m⟩
      · exact ⟨.report o,fun x w m => by rw [runs]; exact h x w m⟩
      · choose next hn using h
        refine ⟨.act a.val next,?_⟩
        intro x w m
        rw [runs]
        exact ⟨(a.property x w m).1,(a.property x w m).2,
          fun i v e => hn i x v ⟨w,m,e⟩⟩
    · rintro ⟨t,h⟩
      cases t with
      | resume => exact .inl (.inl fun x w m => by simpa [runs] using h x w m)
      | report o => exact .inl (.inr ⟨o,fun x w m => by simpa [runs] using h x w m⟩)
      | act a next =>
        simp only [runs] at h
        refine .inr ⟨⟨a,fun x w m => ⟨(h x w m).1,(h x w m).2.1⟩⟩,?_⟩
        intro i
        refine ⟨next i,?_⟩
        rintro x v ⟨w,m,e⟩
        exact (h x w m).2.2 i v e


/-- At most b placement instructions separate b+1 blocks of reads.
No block needs to repeat one of the questions on s roles. -/
def horizon (b s : ℕ) := (b+1) * (2*s^3+1)

theorem horizon_bound (b s : ℕ) (blocks : List ℕ)
    (many : blocks.length ≤ b+1) (short : ∀ j ∈ blocks, j ≤ 2*s^3) :
    b + blocks.sum < horizon b s := by
  have h : blocks.sum ≤ blocks.length * (2*s^3) := by
    clear many
    induction blocks with
    | nil => simp
    | cons a l ih =>
      simp only [List.forall_mem_cons] at short
      simp only [List.sum_cons,List.length_cons, Nat.add_mul,one_mul]
      have := ih short.2
      omega
  have := h.trans (Nat.mul_le_mul_right (2*s^3) many)
  unfold horizon
  rw [Nat.mul_add, Nat.mul_one]
  omega

/-- Each subtraction can reuse the unique occupied target or create
at a vacant one. The tests on the old helpers are made by the two
midpoint comparisons. The original roles and past retired endpoints
are already excluded by the strict interior condition. -/
theorem vacancy {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (old : Finset V) (p q : V) :
    (∃ y ∈ old, midpoint ℝ p y = q) ↔ (2:ℝ) • q - p ∈ old := by
  have test (y : V) : midpoint ℝ p y = q ↔ (2:ℝ) • q - p = y := by
    rw [midpoint_eq_smul_add]
    constructor
    · rintro rfl
      rw [smul_smul,mul_invOf_self, one_smul]
      abel
    · rintro rfl
      rw [add_sub_cancel,smul_smul,invOf_mul_self,one_smul]
  simp_rw [test]
  simp

/-- The description bound is uniform in the cutoff. No global
correctness filter is needed on the candidate listings here. -/
theorem uniform {P : Type} (decode : List Bool → Option P) (check : P → Input → Prop) :
    (∃ l, ∀ N : ℕ, ∃ p, ReasonAlgorithm.Description.Fits decode l p ∧
      ∀ x, size x ≤ N → check p x) ↔
    (∃ l p, ReasonAlgorithm.Description.Fits decode l p ∧ ∀ x, check p x) := by
  constructor
  · rintro ⟨l,h⟩
    obtain ⟨p,hp,hx⟩ := (ReasonAlgorithm.Description.fixed_budget
      (fun p n => ∀ x, size x = n → check p x) decode l).mp (by
        intro n
        obtain ⟨p,hp,ok⟩ := h n
        exact ⟨p,hp,fun i hi x e => ok x (e.trans_le hi)⟩)
    exact ⟨l,p,hp,fun x => hx _ x rfl⟩
  · rintro ⟨l,p,hp,hx⟩
    exact ⟨l,fun _ => ⟨p,hp,fun x _ => hx x⟩⟩

namespace Fourth
/-- Only the radius XY is used after the placement. All directions
yield the same first answer. The point opposite B witnesses vacancy. -/
def target := unitArm 3

theorem vacant (x : Input) :
    let y := -2*(x.left:ℤ)
    y < -(x.left:ℤ) ∧ y < 0 ∧ y < x.right ∧ |y| = 2*(x.left:ℤ) := by
  have l := x.posL
  have r := x.posR
  dsimp
  rw [abs_of_neg (by omega : -2*(x.left:ℤ) < 0)]
  omega

def response (x : Input) : Fin 3 :=
  if 2*(2*x.left) = x.right then 0 else if 2*(2*x.left) < x.right then 1 else 2

theorem identify (x : Input) : response x = 0 ↔ x = target := by
  have h : x = target ↔ 4*x.left = x.right := by
    rw [← test target x]
    unfold target unitArm ray
    norm_num
    omega
  rw [h]
  unfold response
  split_ifs <;> omega

/-- The two actions are a creation with one imposed tie, then a read.
The only immediate report needed is AX. -/
def game : Rules (Input × Bool) Bool Unit where
  fee a := if a then ⟨1,0,0⟩ else ⟨0,1,1⟩
  step w a i v := if a then w.2 = true ∧ i = response w.1 ∧ v = w
    else w.2 = false ∧ i = 0 ∧ v = (w.1,true)
  goal x _ _ := x.left = 1

def limits (x : Input) : Option Bill := if x = target then some ⟨1,1,1⟩ else none
def start : Cases (Input × Bool) := {z | z.2 = (z.1,false)}

def probe : Plan Bool Unit :=
  .act false (fun _ => .act true (fun i => if i = 0 then .report () else .resume))

theorem probe_ok (x : Input) : runs game limits x (x,false) ⟨0,0,0⟩ 2 probe := by
  by_cases h : x = target
  · subst x
    simp [probe,runs,affordable,game,limits,Bill.add,target,unitArm,response]
  · have miss := (identify x).not.mpr h
    simp [probe,runs,affordable,game,limits,Bill.add,h,miss]

theorem sufficient :
    value game limits (fun _ => 0) 2 start ⟨0,0,0⟩ ≤ ↑(1:ℕ) := by
  apply (value_iff game limits (fun _ => 0) 1 ?_ 2 start ⟨0,0,0⟩).mpr
  · refine ⟨probe,?_⟩
    rintro x w (hw : w = (x,false))
    rw [hw]
    exact probe_ok x
  · intro x t e
    unfold limits at e
    split at e <;> cases e
    rfl

end Fourth
end ReasonGCD.Compatibility
