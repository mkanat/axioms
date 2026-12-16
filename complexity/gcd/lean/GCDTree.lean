import Mathlib.Analysis.MeanInequalities
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.IntervalCases

/-! Binary affine comparison trees on a bounded grid of integer inputs.
The indices count rounds and comparisons along a worst path (upper limits),
and leaves and comparison records in the full listing (actual sizes). -/
noncomputable section
namespace ReasonGCD.Tree
open Finset

abbrev Pt := ℕ × ℕ
def g (p : Pt) := Nat.gcd p.1 p.2
def grid (n : ℕ) := Icc 1 n ×ˢ Icc 1 n
def targets (X : Finset Pt) := X.filter fun p => g p = 2

@[simp] theorem box {p : Pt} {n : ℕ} :
    p ∈ grid n ↔ (1 ≤ p.1 ∧ p.1 ≤ n) ∧ 1 ≤ p.2 ∧ p.2 ≤ n := by
  simp [grid]

@[simp] theorem size (n : ℕ) : (grid n).card = n^2 := by simp [grid, sq]

-- Count ordered coprime pairs without asymptotic estimates.
theorem fiber (n k : ℕ) (hk : 0 < k) :
    ((grid n).filter fun p => k ∣ g p).card ≤ (n/k)^2 := by
  rw [← size]
  have divs (p : Pt) (h : p ∈ (grid n).filter fun p => k ∣ g p) :
      k ∣ p.1 ∧ k ∣ p.2 := by
    exact Nat.dvd_gcd_iff.mp (mem_filter.mp h).2
  apply card_le_card_of_injOn (fun p => (p.1/k, p.2/k))
  · intro p h
    obtain ⟨d,e⟩ := divs p h
    obtain ⟨⟨a,b⟩,c,f⟩ := box.mp (mem_filter.mp h).1
    exact box.mpr ⟨⟨Nat.div_pos (Nat.le_of_dvd a d) hk,Nat.div_le_div_right b⟩,
      Nat.div_pos (Nat.le_of_dvd c e) hk,Nat.div_le_div_right f⟩
  · intro p hp q hq h
    obtain ⟨a,b⟩ := divs p hp
    obtain ⟨c,d⟩ := divs q hq
    have h' := congrArg (fun z : Pt => (k*z.1,k*z.2)) h
    simpa [Nat.mul_div_cancel' a,Nat.mul_div_cancel' b,Nat.mul_div_cancel' c,
      Nat.mul_div_cancel' d] using h'

def odds (n : ℕ) := ∑ i ∈ Ico 1 (n/2+1), (n/(2*i+1))^2

theorem tail (n a : ℕ) (ha : 2 ≤ a) :
    (∑ i ∈ Ico 2 a, (n/(2*i+1))^2) + n^2/(4*a) ≤ n^2/8 := by
  induction a, ha using Nat.le_induction with
  | base => simp
  | succ a ha ih =>
    rw [sum_Ico_succ_top ha]
    have t := Nat.pow_le_pow_left (Nat.div_mul_le_self n (2*a+1)) 2
    rw [mul_pow] at t
    have b : (n/(2*a+1))^2*a ≤ n^2/(4*(a+1)) := by
      apply (Nat.le_div_iff_mul_le (by positivity : 0 < 4*(a+1))).mpr
      rw [mul_assoc]
      apply le_trans _ t
      exact Nat.mul_le_mul_left _ (by nlinarith)
    have c : (n/(2*a+1))^2+n^2/(4*(a+1)) ≤ n^2/(4*a) := by
      apply (Nat.le_div_iff_mul_le (by positivity : 0 < 4*a)).mpr
      nlinarith [Nat.div_mul_le_self (n^2) (4*(a+1))]
    omega

theorem density (n : ℕ) :
    n^2 ≤ ((grid n).filter fun p => g p = 1).card + (n/2)^2 + odds n := by
  let mult := fun k : ℕ => (grid n).filter (fun p => k ∣ g p)
  let I := Ico 1 (n/2+1)
  have sub : ((grid n).filter fun p => ¬g p = 1) ⊆
      mult 2 ∪ I.biUnion (fun i => mult (2*i+1)) := by
    intro p hp
    obtain ⟨h,ne⟩ := mem_filter.mp hp
    obtain ⟨a,b⟩ := (box.mp h).1
    have pos : 0 < g p := Nat.gcd_pos_of_pos_left _ a
    have le : g p ≤ n := (Nat.le_of_dvd a (Nat.gcd_dvd_left _ _)).trans b
    by_cases e : 2 ∣ g p
    · exact mem_union.mpr (.inl (mem_filter.mpr ⟨h,e⟩))
    · have eq : 2*(g p/2)+1 = g p := by omega
      exact mem_union.mpr (.inr (mem_biUnion.mpr ⟨g p/2,mem_Ico.mpr (by omega),
        mem_filter.mpr ⟨h,by rw [eq]⟩⟩))
  have ub : (I.biUnion (fun i => mult (2*i+1))).card ≤ odds n :=
    card_biUnion_le.trans (sum_le_sum fun i _ => fiber n _ (by omega))
  have le := (card_le_card sub).trans (card_union_le _ _)
  have e : (mult 2).card ≤ (n/2)^2 := fiber _ 2 (by decide)
  have eq := card_filter_add_card_filter_not (s := grid n) (fun p => g p = 1)
  rw [size] at eq
  rw [← eq]
  rw [add_assoc]
  exact Nat.add_le_add (le_refl _) (le.trans (Nat.add_le_add e ub))

theorem estimate (n : ℕ) (hn : 63 ≤ n) (ho : n%2=1) :
    (n+1)^2 + 2*(n/2)^2 + 2*odds n < 2*n^2 := by
  unfold odds
  rw [← sum_Ico_consecutive _ (by decide : 1 ≤ 2) (by omega : 2 ≤ n/2+1),
    show Ico 1 2 = ({1} : Finset ℕ) by decide,sum_singleton]
  have h := tail n (n/2+1) (by omega)
  have a : 2*(n/2)+1 = n := by omega
  have e := Nat.pow_le_pow_left (Nat.div_mul_le_self n 3) 2
  rw [mul_pow] at e
  norm_num at e ⊢
  have h1 := Nat.div_mul_le_self (n^2) 8
  have h2 : 4*(n/2)^2+2*n = n^2+1 := by nlinarith [congrArg (· ^ 2) a]
  nlinarith [Nat.mul_le_mul_right n hn, Nat.zero_le (n^2/(4*(n/2+1)))]

theorem populate (n m : ℕ) (hm : 2*n ≤ m) :
    n^2 ≤ (targets (grid m)).card + (n/2)^2 + odds n := by
  apply (density n).trans
  refine Nat.add_le_add (Nat.add_le_add ?_ (le_refl _)) (le_refl _)
  apply card_le_card_of_injOn (fun p => (2*p.1,2*p.2))
  · intro p hp
    obtain ⟨h,eq⟩ := mem_filter.mp hp
    have := box.mp h
    refine mem_filter.mpr ⟨box.mpr (by dsimp;omega),?_⟩
    unfold g at *
    simp [Nat.gcd_mul_left,eq]
  · intro p _ q _ h
    simp only [Prod.mk.injEq] at h
    exact Prod.ext (by omega) (by omega)

theorem many (b : ℕ) (hb : 4 ≤ b) :
    2^(2*b-3) < (targets (grid (2^b-1))).card := by
  let z := 2^(b-4)
  have hz : 1 ≤ z := Nat.one_le_pow _ _ (by decide)
  have a : 2^b = 16*z := by
    calc
      _ = 2^(4+(b-4)) := by congr 1; omega
      _ = 16*z := by rw [pow_add]; rfl
  have e : 2^(2*b-3) = 32*z^2 := by
    rw [show 2*b-3 = 5+(b-4)*2 by omega, pow_add,pow_mul]
    rfl
  rw [e]
  let n := 8*z-1
  have p := populate n (2^b-1) (by unfold n;omega)
  have e' : (n+1)^2 + 2*(n/2)^2 + 2*odds n < 2*n^2 := by
    by_cases big : 7 ≤ b
    · have h : 2^3 ≤ z := Nat.pow_le_pow_right (by decide) (by omega)
      exact estimate n (by unfold n;omega) (by unfold n;omega)
    · unfold n z; interval_cases b <;> decide
  have eq : n+1=8*z := by unfold n;omega
  rw [eq] at e'
  nlinarith

structure Form where
  a : ℝ
  b : ℝ
  c : ℝ

def Form.val (f : Form) (p : Pt) := f.a*p.1+f.b*p.2+f.c
def Form.bit (f : Form) (p : Pt) := decide (f.val p ≤ 0)
def Half (p q m : Pt) := 2*m.1 = p.1+q.1 ∧ 2*m.2 = p.2+q.2
def Closed (X : Finset Pt) := ∀ p ∈ X, ∀ q ∈ X, ∀ m, Half p q m → m ∈ X

theorem linear (f : Form) {p q m : Pt} (h : Half p q m) :
    2*f.val m = f.val p + f.val q := by
  have a : (2:ℝ)*m.1 = p.1+q.1 := by exact_mod_cast h.1
  have b : (2:ℝ)*m.2 = p.2+q.2 := by exact_mod_cast h.2
  unfold Form.val
  linear_combination f.a*a + f.b*b

theorem bit_half (f : Form) {p q m : Pt} (h : Half p q m) (e : f.bit p = f.bit q) :
    f.bit m = f.bit p := by
  have eq := linear f h
  simp [Form.bit] at e ⊢
  constructor <;> intro <;> by_contra bad
  · have := mt e.mpr bad
    linarith
  · have := e.mp (by assumption)
    linarith

theorem single {X : Finset Pt} (cl : Closed X) (f : Form)
    (hf : ∀ p ∈ X, f.val p = 2 ↔ g p = 2) : (targets X).card ≤ 1 := by
  have aux (n : ℕ) (p q : Pt) (hp : p ∈ targets X) (hq : q ∈ targets X)
      (hn : p.1 ≤ q.1+n ∧ q.1 ≤ p.1+n ∧ p.2 ≤ q.2+n ∧ q.2 ≤ p.2+n) : p = q := by
    induction n generalizing q with
    | zero => exact Prod.ext (by omega) (by omega)
    | succ n ih =>
      obtain ⟨a,b⟩ := mem_filter.mp hp
      obtain ⟨c,d⟩ := mem_filter.mp hq
      have even (u : Pt) (e : g u = 2) : 2 ∣ u.1 ∧ 2 ∣ u.2 :=
        Nat.dvd_gcd_iff.mp (by change 2 ∣ g u;rw [e])
      have := even p b
      have := even q d
      let m : Pt := ((p.1+q.1)/2,(p.2+q.2)/2)
      have mid : Half p q m := by unfold Half; dsimp [m]; omega
      have u := cl p a q c m mid
      have z := linear f mid
      have v := (hf p a).mpr b
      have w := (hf q c).mpr d
      have hit : m ∈ targets X := mem_filter.mpr ⟨u,(hf m u).mp (by linarith)⟩
      have hm := ih m hit (by unfold Half at mid;omega)
      unfold Half at mid
      have aa := congrArg Prod.fst hm
      have bb := congrArg Prod.snd hm
      exact Prod.ext (by omega) (by omega)
  exact card_le_one.mpr fun p hp q hq => aux (p.1+p.2+q.1+q.2) p q hp hq (by omega)

/-- The children are indexed by distinct answer strings, with one subtree
per listed string. Empty grid regions may be omitted. -/
inductive Plan (v : Pt → ℝ) : Finset Pt → ℕ → ℕ → ℕ → ℕ → Prop where
  | stop {X d w} (out : Form) (ok : ∀ p ∈ X, out.val p = v p) : Plan v X d w 1 0
  | ask {X : Finset Pt} {d w : ℕ} {I J : Type} [Fintype I] [Fintype J] [DecidableEq J]
      (q : I → Form) (code : J → I → Bool) (inj : Function.Injective code)
      (f : Pt → J) (answers : ∀ p ∈ X, ∀ i, code (f p) i = (q i).bit p)
      (l t : J → ℕ) (sub : ∀ j, Plan v (X.filter (fun p => f p = j)) d w (l j) (t j)) :
      Plan v X (d+1) (Fintype.card I+w) (∑ j, l j) (Fintype.card I + ∑ j, t j)

variable {v : Pt → ℝ} {X : Finset Pt} {d w l t : ℕ}

def Recognizes (v : Pt → ℝ) := ∀ p, v p = 2 ↔ g p = 2
def solve (p : Pt) : ℝ := g p
def verify (p : Pt) : ℝ := if g p = 2 then 2 else 0
theorem solves : Recognizes solve := by intro p; unfold solve; norm_cast
theorem verifies : Recognizes verify := by intro p; simp [verify]

theorem sub_closed {I J : Type} [DecidableEq J] {q : I → Form}
    {code : J → I → Bool} (inj : Function.Injective code)
    {f : Pt → J} (ans : ∀ p ∈ X, ∀ i, code (f p) i = (q i).bit p)
    (cl : Closed X) (j : J) : Closed (X.filter (fun p => f p = j)) := by
  intro p hp r hr m h
  obtain ⟨a,b⟩ := mem_filter.mp hp
  obtain ⟨c,e⟩ := mem_filter.mp hr
  have u := cl p a r c m h
  refine mem_filter.mpr ⟨u,inj (funext fun i => ?_)⟩
  rw [ans m u, ← b, ans p a]
  apply bit_half _ h
  rw [← ans p a,← ans r c,b,e]

theorem counts (tr : Plan v X d w l t) (goal : Recognizes v) (cl : Closed X) :
    (targets X).card ≤ l ∧ l ≤ 2^w := by
  induction tr with
  | stop out ok =>
    exact ⟨single cl out (fun p hp => by rw [ok p hp]; exact goal p),Nat.one_le_pow _ _ (by decide)⟩
  | @ask X d w I J _ _ _ q code inj f ans l t sub ih =>
    have h j := ih j (sub_closed inj ans cl j)
    constructor
    · rw [card_eq_sum_card_fiberwise (f := f) (t := univ) (by simp [Set.MapsTo])]
      exact sum_le_sum fun j _ => by
        simpa [targets,filter_filter,and_comm] using (h j).1
    · classical
      have sizeJ := Fintype.card_le_of_injective code inj
      simp only [Fintype.card_fun,Fintype.card_bool] at sizeJ
      apply (sum_le_sum (s := univ) (fun j _ => (h j).2)).trans
      simpa [pow_add] using Nat.mul_le_mul_right (2^w) sizeJ

-- The listing stores each comparison once at its node and one record
-- per leaf, regardless of how many inputs traverse that node.
theorem listing (tr : Plan v X d w l t) : l+t+1 ≤ 2^(w+1) := by
  induction tr with
  | @stop X d w out ok =>
    exact Nat.pow_le_pow_right (by decide : 0 < 2) (by omega : 1 ≤ w+1)
  | @ask X d w I J _ _ _ q code inj f ans l t sub ih =>
    classical
    have j := Fintype.card_le_of_injective code inj
    simp only [Fintype.card_fun,Fintype.card_bool] at j
    have u := sum_le_sum (s := univ) (fun i _ => ih i)
    simp only [sum_add_distrib,sum_const,card_univ,smul_eq_mul,mul_one] at u
    have power (n : ℕ) : n+1 ≤ 2^n := by
      induction n with
      | zero => decide
      | succ n h => rw [pow_succ]; omega
    have a := power (Fintype.card I)
    have b := Nat.one_le_pow (w+1) 2 (by decide)
    have z := Nat.mul_le_mul j (show 2^(w+1)-1 ≤ 2^(w+1)-1 from le_rfl)
    rw [Nat.mul_sub_left_distrib, Nat.mul_sub_left_distrib,mul_one,mul_one] at z
    rw [Nat.add_assoc (Fintype.card I) w 1,pow_add]
    have y := Nat.mul_le_mul_left (Fintype.card J) b
    have x := Nat.mul_le_mul_left (2^Fintype.card I) b
    omega

theorem grid_closed (m : ℕ) : Closed (grid m) := by
  intro p hp q hq r mid
  rw [box] at hp hq ⊢
  unfold Half at mid
  omega

theorem sequential {b : ℕ} (hb : 4 ≤ b)
    (tr : Plan v (grid (2^b-1)) d w l t) (goal : Recognizes v) :
    2^(2*b-3) < l ∧ l ≤ 2^w ∧ 2*b ≤ w+2 := by
  obtain ⟨a,c⟩ := counts tr goal (grid_closed _)
  have hi := (many b hb).trans_le a
  have j := (Nat.pow_lt_pow_iff_right (by decide : 1 < 2)).mp (hi.trans_le c)
  exact ⟨hi,c,by omega⟩

theorem space_work {b : ℕ} (hb : 4 ≤ b)
    (tr : Plan v (grid (2^b-1)) d w l t) (goal : Recognizes v) :
    2^(2*b-3) < l+t ∧ l+t+1 ≤ 2^(w+1) :=
  ⟨(sequential hb tr goal).1.trans_le (Nat.le_add_right _ _),listing tr⟩

def row (X : Finset Pt) := (targets X).filter fun p => p.2 = 2

theorem row_size {b : ℕ} (hb : 2 ≤ b) :
    2^(b-1)-1 ≤ (row (grid (2^b-1))).card := by
  have e : 2^b = 2^(b-1)*2 := by rw [← pow_succ, Nat.sub_add_cancel (by omega)]
  have h := Nat.pow_le_pow_right (by decide : 0 < 2) hb
  rw [← show (Icc 1 (2^(b-1)-1)).card = 2^(b-1)-1 by simp]
  apply card_le_card_of_injOn (fun i => (2*i,2))
  · intro i hi
    have := mem_Icc.mp hi
    exact mem_filter.mpr ⟨mem_filter.mpr ⟨box.mpr (by dsimp;omega),
      Nat.gcd_eq_right (dvd_mul_right _ _)⟩, rfl⟩
  · intro i _ j _ eq
    simp at eq
    exact eq

section Row
variable {I J : Type} [Fintype I] [DecidableEq J]
def flags (q : I → Form) (p : Pt) := univ.filter fun i =>
  (q i).bit p = decide ((q i).a ≤ 0)

theorem nested (q : I → Form) {p r : Pt} (a : p.1 ≤ r.1) (b : p.2 = r.2) :
    flags q p ⊆ flags q r := by
  intro i hi
  refine mem_filter.mpr ⟨mem_univ _,?_⟩
  simp [flags, Form.bit, Form.val, b] at hi ⊢
  apply decide_eq_decide.mpr
  have t : (p.1 : ℝ) ≤ r.1 := by exact_mod_cast a
  by_cases h : (q i).a ≤ 0
  · have := hi.mpr h
    constructor
    · exact fun _ => h
    · intro; linarith [mul_le_mul_of_nonpos_left t h]
  · have := mt hi.mp h
    constructor
    · intro; linarith [mul_le_mul_of_nonneg_left t (le_of_not_ge h)]
    · exact fun z => (h z).elim

theorem few {q : I → Form} {code : J → I → Bool} (inj : Function.Injective code)
    {f : Pt → J} (ans : ∀ p ∈ X, ∀ i, code (f p) i = (q i).bit p) :
    ((row X).image f).card ≤ Fintype.card I + 1 := by
  classical
  let act := fun j => univ.filter (fun i => code j i = decide ((q i).a ≤ 0))
  have same (p : Pt) (e : p ∈ row X) : act (f p) = flags q p := by
    have a := (mem_filter.mp (mem_filter.mp e).1).1
    ext i
    simp [act,flags,ans p a]
  rw [← card_range (Fintype.card I+1)]
  apply card_le_card_of_injOn (fun j => (act j).card)
  · intro j _
    exact mem_range.mpr (Nat.lt_succ_of_le (card_le_univ _))
  · intro j hj k hk eq
    obtain ⟨p,hp,rfl⟩ := mem_image.mp hj
    obtain ⟨r,hr,rfl⟩ := mem_image.mp hk
    have a : p.2 = r.2 := (mem_filter.mp hp).2.trans (mem_filter.mp hr).2.symm
    have e : act (f p) = act (f r) := by
      change (act (f p)).card = (act (f r)).card at eq
      rw [same p hp,same r hr] at eq ⊢
      rcases le_total p.1 r.1 with s|s
      · exact eq_of_subset_of_card_le (nested q s a) eq.ge
      · exact (eq_of_subset_of_card_le (nested q s a.symm) eq.le).symm
    apply inj
    funext i
    have z : i ∈ act (f p) ↔ i ∈ act (f r) := by rw [e]
    simp only [act,mem_filter,mem_univ,true_and] at z
    cases a : code (f p) i <;> cases b : code (f r) i <;> grind
end Row

theorem path (tr : Plan v X d w l t) (goal : Recognizes v) (cl : Closed X) :
    ∃ k : Fin d → ℕ, (∑ i, k i) ≤ w ∧ (row X).card ≤ ∏ i, (k i+1) := by
  induction tr with
  | stop out ok =>
    have s := single cl out (fun p hp => by rw [ok p hp]; exact goal p)
    exact ⟨fun _ => 0,by simp, by simp only [zero_add,prod_const_one]; unfold row; exact (card_filter_le _ _).trans s⟩
  | @ask X d w I J _ _ _ q code inj f ans l t sub ih =>
    let a := fun j => (row (X.filter fun p => f p = j)).card
    obtain ⟨j,_,best⟩ := exists_max_image univ a ⟨f (1,2),mem_univ _⟩
    obtain ⟨k,hk,hj⟩ := ih j (sub_closed inj ans cl j)
    refine ⟨Fin.cons (α := fun _ => ℕ) (Fintype.card I) k, ?_, ?_⟩
    · simpa [Fin.sum_univ_succ] using Nat.add_le_add_left hk (Fintype.card I)
    simp only [Fin.prod_univ_succ, Fin.cons_zero, Fin.cons_succ]
    let S := (row X).image f
    have onS : Set.MapsTo f ↑(row X) ↑S := fun p hp => mem_image_of_mem f hp
    rw [card_eq_sum_card_fiberwise onS]
    calc
      _ ≤ ∑ _i ∈ S, a j := by
        apply sum_le_sum
        intro i _
        have h := best i (mem_univ _)
        simpa [a,row,targets,filter_filter,and_assoc,and_left_comm,and_comm] using h
      _ = S.card * a j := by simp
      _ ≤ _ := Nat.mul_le_mul (few inj ans) hj

theorem amgm {d : ℕ} (hd : 0 < d) (x : Fin d → ℕ) :
    (∏ i, x i)*d^d ≤ (∑ i, x i)^d := by
  have dp : (0:ℝ) < d := by exact_mod_cast hd
  have h := Real.geom_mean_le_arith_mean_weighted univ (fun _ : Fin d => (d:ℝ)⁻¹)
    (fun i => (x i : ℝ)) (fun _ _ => by positivity)
    (by simp [dp.ne']) (fun _ _ => by positivity)
  have hh := pow_le_pow_left₀ (by positivity) h d
  rw [← prod_pow, ← mul_sum, mul_pow, inv_pow] at hh
  have e (i : Fin d) : ((x i : ℝ) ^ (d:ℝ)⁻¹)^d = x i := by
    rw [← Real.rpow_mul_natCast (by positivity), inv_mul_cancel₀ dp.ne',Real.rpow_one]
  simp_rw [e] at hh
  rw [← div_eq_inv_mul,le_div_iff₀ (by positivity)] at hh
  exact_mod_cast hh

theorem parallel {b : ℕ} (hb : 2 ≤ b) (hd : 0 < d)
    (tr : Plan v (grid (2^b-1)) d w l t) (goal : Recognizes v) :
    (2^(b-1)-1)*d^d ≤ (w+d)^d := by
  obtain ⟨k,s,p⟩ := path tr goal (grid_closed _)
  refine (Nat.mul_le_mul_right _ ((row_size hb).trans p)).trans ?_
  refine (amgm hd (fun i => k i+1)).trans (Nat.pow_le_pow_left ?_ _)
  simpa [sum_add_distrib] using Nat.add_le_add_right s d

-- Explicit construction. The number of intervals at one node is r+1 per axis.
def digit (r h a x : ℕ) : Fin (r+1) :=
  ⟨min ((x-a-1)/h) r, Nat.lt_succ_of_le (min_le_right _ _)⟩

theorem locate {r h a x : ℕ} (ph : 0 < h) (lo : a < x) (hi : x ≤ a+(r+1)*h) :
    a + (digit r h a x).val*h < x ∧ x ≤ a + (digit r h a x).val*h + h := by
  have t := (Nat.div_lt_iff_lt_mul ph).mpr (show x-a-1 < (r+1)*h by omega)
  have a1 := Nat.div_mul_le_self (x-a-1) h
  have a2 := Nat.div_add_mod (x-a-1) h
  have a3 := Nat.mod_lt (x-a-1) ph
  rw [mul_comm h] at a2
  simp only [digit,min_eq_left (Nat.le_of_lt_succ t)]
  omega

theorem limit {r h a x : ℕ} (ph : 0 < h) (lo : a < x) (hi : x ≤ a+(r+1)*h)
    (i : Fin r) : (digit r h a x).val ≤ i.val ↔ x ≤ a+(i.val+1)*h := by
  obtain ⟨u,z⟩ := locate ph lo hi
  constructor
  · intro e
    have := Nat.mul_le_mul_right h e
    rw [add_mul,one_mul]
    omega
  · intro e
    by_contra bad
    have := Nat.mul_le_mul_right h (show i.val+1 ≤ (digit r h a x).val by omega)
    omega

def bits {r : ℕ} (j : Fin (r+1)) (i : Fin r) := decide (j.val ≤ i.val)

theorem bits_inj {r : ℕ} : Function.Injective (@bits r) := by
  have lt (x y : Fin (r+1)) (h : x.val < y.val) : bits x ≠ bits y := by
    intro e
    have t := congrFun e ⟨x.val,by omega⟩
    simp [bits] at t
    omega
  intro x y e
  apply Fin.ext
  exact le_antisymm (le_of_not_gt (fun h => lt y x h e.symm))
    (le_of_not_gt (fun h => lt x y h e))

def cut (r h a b : ℕ) : Fin r ⊕ Fin r → Form
  | .inl i => ⟨1,0,-((a+(i.val+1)*h : ℕ) : ℝ)⟩
  | .inr i => ⟨0,1,-((b+(i.val+1)*h : ℕ) : ℝ)⟩

def address {r : ℕ} (j : Fin (r+1) × Fin (r+1)) : Fin r ⊕ Fin r → Bool
  | .inl i => bits j.1 i
  | .inr i => bits j.2 i

theorem address_inj {r : ℕ} : Function.Injective (@address r) := by
  intro x y e
  exact Prod.ext (bits_inj (funext fun i => congrFun e (.inl i)))
    (bits_inj (funext fun i => congrFun e (.inr i)))

def cell (X : Finset Pt) (a b h : ℕ) :=
  ∀ p ∈ X, (a < p.1 ∧ p.1 ≤ a+h) ∧ b < p.2 ∧ p.2 ≤ b+h

def chooseCell (r h a b : ℕ) (p : Pt) := (digit r h a p.1, digit r h b p.2)

theorem test_cell {r h a b : ℕ} (ph : 0 < h) (hx : cell X a b ((r+1)*h)) :
    ∀ p ∈ X, ∀ i, address (chooseCell r h a b p) i = (cut r h a b i).bit p := by
  intro p hp i
  obtain ⟨⟨u,v⟩,y,z⟩ := hx p hp
  cases i with
  | inl i =>
    simp only [address,bits,chooseCell,cut,Form.bit,Form.val,one_mul,zero_mul,
      add_zero,← sub_eq_add_neg,sub_nonpos]
    apply decide_eq_decide.mpr
    exact_mod_cast limit ph u v i
  | inr i =>
    simp only [address,bits,chooseCell,cut,Form.bit,Form.val,one_mul,zero_mul,
      zero_add,← sub_eq_add_neg,sub_nonpos]
    apply decide_eq_decide.mpr
    exact_mod_cast limit ph y z i

theorem next_cell {r h a b : ℕ} (ph : 0 < h) (hx : cell X a b ((r+1)*h))
    (j : Fin (r+1) × Fin (r+1)) :
    cell (X.filter fun p => chooseCell r h a b p = j)
      (a+j.1.val*h) (b+j.2.val*h) h := by
  intro p hp
  obtain ⟨u,rfl⟩ := mem_filter.mp hp
  obtain ⟨⟨w,x⟩,y,z⟩ := hx p u
  exact ⟨locate ph w x,locate ph y z⟩

/-- Cut both axes into the same number of intervals. Pad to a power of
two once, then distribute the bits over the available rounds. -/
theorem build (v : Pt → ℝ) (d m b w a c : ℕ) (hb : b ≤ d*m)
    (hw : d*(2*(2^m-1)) ≤ w) (X : Finset Pt) (hx : cell X a c (2^b)) :
    ∃ t, Plan v X d w ((2^b)^2) t ∧ t+1 ≤ (2^b)^2 ∧
      (b = d*m → t*(2^m+1)+2 = 2*(2^b)^2) := by
  induction d generalizing b w a c X with
  | zero =>
    have : b = 0 := by omega
    subst b
    norm_num at hx ⊢
    refine Plan.stop ⟨0,0,v (a+1,c+1)⟩ ?_
    intro p hp
    obtain ⟨⟨u,x⟩,y,z⟩ := hx p hp
    have e : p = (a+1,c+1) := Prod.ext (by dsimp;omega) (by dsimp;omega)
    simp [Form.val,e]
  | succ d ih =>
    let k := min m b
    let h := 2^(b-k)
    let r := 2^k-1
    have ph : 0 < h := by unfold h; positivity
    have pr : r+1 = 2^k := Nat.sub_add_cancel (Nat.one_le_pow _ _ (by decide))
    have split : 2^b = (r+1)*h := by
      rw [pr, ← pow_add]; congr 1; unfold k;omega
    have kr : r ≤ 2^m-1 :=
      Nat.sub_le_sub_right (Nat.pow_le_pow_right (by decide) (min_le_left m b)) _
    rw [Nat.succ_mul] at hb hw
    rw [split] at hx ⊢
    let J := Fin (r+1) × Fin (r+1)
    have jc : Fintype.card J = (r+1)^2 := by simp [J,sq]
    have sub (j : J) := ih (b-k) (w-2*r) (a+j.1.val*h) (c+j.2.val*h)
      (by unfold k;omega) (by omega) _ (next_cell ph hx j)
    choose t ht st exactt using sub
    refine ⟨2*r+∑ j, t j,?_,?_,?_⟩
    · have tr := Plan.ask (cut r h a c) address address_inj (chooseCell r h a c)
        (test_cell ph hx) (fun _ => h^2) t ht
      have eq : r+r+(w-2*r) = w := by omega
      simp only [Fintype.card_sum,Fintype.card_fin,sum_const,card_univ,
        smul_eq_mul,eq] at tr
      rw [mul_pow, ← jc, two_mul r]
      exact tr
    · have hsum := sum_le_sum (s := univ) (fun i _ => st i)
      simp only [sum_add_distrib,sum_const,card_univ,smul_eq_mul,mul_one,jc] at hsum
      rw [mul_pow]
      change (∑ j, t j) + (r+1)^2 ≤ (r+1)^2*h^2 at hsum
      nlinarith
    · intro full
      rw [Nat.succ_mul] at full
      have km : k = m := by unfold k; omega
      have eqs := sum_congr (s₁ := univ) (s₂ := univ) (f := fun j => t j*(2^m+1)+2)
        (g := fun _ => 2*h^2) rfl (fun i _ => exactt i (by omega))
      simp only [sum_add_distrib,← sum_mul,sum_const,card_univ,smul_eq_mul,jc] at eqs
      rw [km] at pr
      rw [← pr] at eqs ⊢
      nlinarith only [eqs]

theorem construction (v : Pt → ℝ) (b d m : ℕ) (h : b ≤ d*m) :
    ∃ t, Plan v (grid (2^b-1)) d (d*(2*(2^m-1))) (4^b) t ∧ t+4^b < 2*4^b := by
  obtain ⟨t,tr,e,_⟩ := build v d m b _ 0 0 h (le_refl _) (grid (2^b-1))
    (by intro p hp; have := box.mp hp;omega)
  rw [show (2^b)^2 = 4^b by rw [← pow_mul,mul_comm, pow_mul]; rfl] at tr e
  exact ⟨t,tr,by omega⟩

theorem two_per_round (v : Pt → ℝ) (b : ℕ) :
    ∃ t, Plan v (grid (2^b-1)) b (2*b) (4^b) t ∧ t+4^b < 2*4^b := by
  simpa [Nat.mul_comm b 2] using construction v b b 1 (by simp)

/-- For the equal-radix tree t is the number of comparison records.
Each run asks w comparisons. No rounding terms occur when d divides b. -/
theorem uniform_listing (v : Pt → ℝ) (b d m : ℕ) (h : b = d*m) :
    let w := d*(2*(2^m-1))
    ∃ t, Plan v (grid (2^b-1)) d w (4^b) t ∧ t*(w+4*d)+4*d = 4*d*4^b := by
  obtain ⟨t,tr,_,e⟩ := build v d m b _ 0 0 h.le (le_refl _) (grid (2^b-1))
    (by intro p hp; have := box.mp hp;omega)
  rw [show (2^b)^2 = 4^b by rw [← pow_mul,mul_comm, pow_mul]; rfl] at tr e
  refine ⟨t,tr,?_⟩
  have a : 2^m-1+1 = 2^m := Nat.sub_add_cancel (Nat.one_le_pow _ _ (by decide))
  have eq : 2*(2^m-1)+4 = 2*(2^m+1) := by omega
  nlinarith only [congrArg (fun n => 2*d*n) (e h), congrArg (fun n => t*d*n) eq]

/-- With m = ceil(b/d), the lower and upper bounds use the same
integer scale. This avoids taking roots or limits in the estimate. -/
theorem scale {b m : ℕ} (hb : 4 ≤ b) (hd : 0 < d) (db : d ≤ b)
    (hm : d*m < b+d) (tr : Plan v (grid (2^b-1)) d w l t) (goal : Recognizes v) :
    d*2^m ≤ 8*w := by
  have hw := (sequential hb tr goal).2.2
  have p := parallel (by omega : 2 ≤ b) hd tr goal
  have h : 2^(b-2) ≤ 2^(b-1)-1 := by
    have a := Nat.one_le_pow (b-2) 2 (by decide)
    rw [show b-1 = b-2+1 by omega,pow_succ]
    omega
  have e : (2^m)^d ≤ 4^d * (2^(b-1)-1) := by
    apply le_trans _ (Nat.mul_le_mul_left (4^d) h)
    rw [← pow_mul,show (4:ℕ) = 2^2 by decide,← pow_mul,← pow_add,mul_comm m d]
    apply Nat.pow_le_pow_right (by decide)
    omega
  have z : (d*2^m)^d ≤ (4*(w+d))^d := by
    rw [mul_comm d, mul_pow,mul_pow]
    exact (Nat.mul_le_mul_right (d^d) e).trans (by
      rw [mul_assoc]; exact Nat.mul_le_mul_left _ p)
  have := (Nat.pow_le_pow_iff_left hd.ne').mp z
  omega

def charge (l t K w : ℕ) := l+t+K*w
def budget (b d m K : ℕ) := 4^b+K*(d*2^m)

theorem joint_lower {b m : ℕ} (hb : 4 ≤ b) (hd : 0 < d) (db : d ≤ b)
    (hm : d*m < b+d) (tr : Plan v (grid (2^b-1)) d w l t) (goal : Recognizes v)
    (K : ℕ) : budget b d m K ≤ 8 * charge l t K w := by
  have h := Nat.mul_le_mul_left K (scale hb hd db hm tr goal)
  have x := (space_work hb tr goal).1
  have e : 4^b = 8*2^(2*b-3) := by
    rw [show (4:ℕ) = 2^2 by decide, ← pow_mul, show (8:ℕ) = 2^3 by decide,← pow_add]
    congr 1;omega
  unfold budget charge
  nlinarith

theorem joint_upper (v : Pt → ℝ) (b d m K : ℕ) (h : b ≤ d*m) :
    let w := d*(2*(2^m-1))
    ∃ t, Plan v (grid (2^b-1)) d w (4^b) t ∧
      charge (4^b) t K w ≤ 2 * budget b d m K := by
  obtain ⟨t,tr,e⟩ := construction v b d m h
  refine ⟨t,tr,?_⟩
  have a := Nat.mul_le_mul_left (K*d*2) (Nat.sub_le (2^m) 1)
  unfold charge budget
  nlinarith

end ReasonGCD.Tree
