import GCDSynthesis

/-! Determining the exact minimum of worst total work from a cutoff. -/
noncomputable section
namespace ReasonGCD.Optimum
open Compatibility Profiles

def total (p : Bill) := p.r + p.f + p.c

theorem additive (p q : Bill) : total (p.add q) = total p + total q := by
  simp only [total,Bill.add]
  omega

def cost (w : ℕ) : Bill := ⟨w,0,0⟩

def cap (N w : ℕ) : Limits := fun x => if size x ≤ N then some (cost w) else none

variable {W A O : Type} (g : Rules W A O)

def priced : Rules W A O := {g with fee := fun a => cost (total (g.fee a))}

/-- Execute without a depth limit, tracking the actual three counts.
A report checks their sum. At every tested input the whole prefix must fit. -/
def paid (N w : ℕ) (x : Input) (u : W) (p : Bill) : Plan A O → Prop
  | .resume => N < size x
  | .report o => g.goal x u o ∧ (size x ≤ N → total p ≤ w)
  | .act a next =>
    (size x ≤ N → total (p.add (g.fee a)) ≤ w) ∧
    (∃ i v, g.step u a i v) ∧
    ∀ i v, g.step u a i v → paid N w x v (p.add (g.fee a)) (next i)

theorem report_limit (N w : ℕ) (x : Input) (p : Bill) :
    (∀ t, cap N w x = some t → (cost (total p)).r ≤ t.r) ↔
      (size x ≤ N → total p ≤ w) := by
  by_cases h : size x ≤ N <;> simp [cap,h,cost]

theorem advance (p : Bill) (a : A) :
    (cost (total p)).add ((priced g).fee a) = cost (total (p.add (g.fee a))) := by
  rw [additive]
  rfl

theorem from_tree (N w : ℕ) (x : Input) (u : W) (p : Bill) (d : ℕ) (t : Plan A O)
    (ok : runs (priced g) (cap N w) x u (cost (total p)) d t) :
    paid g N w x u p t ∧ (size x ≤ N → total p ≤ w) := by
  induction t generalizing d u p with
  | resume =>
    simp [runs,cap] at ok
    simp [paid,ok,not_le.mpr ok]
  | report o =>
    rw [runs,report_limit] at ok
    exact ⟨ok,ok.2⟩
  | act a next ih =>
    cases d with
    | zero => simp [runs] at ok
    | succ d =>
      rw [runs,advance] at ok
      obtain ⟨i,v,h⟩ := ok.2.1
      have use := (ih i v _ d (ok.2.2 i v h)).2
      refine ⟨⟨use,ok.2.1,fun j y e => (ih j y _ d (ok.2.2 j y e)).1⟩,?_⟩
      intro hx
      have le := use hx
      rw [additive] at le
      omega

theorem into_tree (positive : ∀ a, 0 < total (g.fee a)) (N w : ℕ)
    (x : Input) (u : W) (p : Bill) (d : ℕ) (t : Plan A O)
    (left : w ≤ total p + d) (ok : paid g N w x u p t) :
    runs (priced g) (cap N w) x u (cost (total p)) d (Synthesis.trim d t) := by
  induction t generalizing d u p with
  | resume =>
    rw [paid] at ok
    simp [Synthesis.trim,runs,cap,not_le.mpr ok]
  | report o =>
    rw [Synthesis.trim,runs,report_limit]
    exact ok
  | act a next ih =>
    rw [paid] at ok
    have pos := positive a
    cases d with
    | zero =>
      have miss : ¬ size x ≤ N := by
        intro h
        have le := ok.1 h
        rw [additive] at le
        omega
      simp [Synthesis.trim,runs,cap,miss]
    | succ d =>
      rw [Synthesis.trim,runs,advance]
      refine ⟨?_,ok.2.1,fun i v e => ih i v _ d ?_ (ok.2.2 i v e)⟩
      · simp [affordable,cost]
      · rw [additive]
        omega

def possible (S : Cases W) (N w : ℕ) :=
  ∃ t, ∀ x u, (x,u) ∈ S → paid g N w x u (cost 0) t

def test (S : Cases W) (N w : ℕ) :=
  value (priced g) (cap N w) (fun _ => 0) w S (cost 0) ≤ ↑w

/-- A depth of w suffices when the whole execution costs at most w. -/
theorem exact_test (positive : ∀ a, 0 < total (g.fee a)) (S : Cases W) (N w : ℕ) :
    test g S N w ↔ possible g S N w := by
  have cal : ∀ x t, cap N w x = some t → 0 + t.r = w := by
    intro x t eq
    unfold cap at eq
    split at eq <;> cases eq
    simp [cost]
  unfold test
  rw [value_iff _ _ _ _ cal]
  constructor
  · rintro ⟨t,h⟩
    exact ⟨t,fun x u hx => (from_tree g N w x u (cost 0) w t (h x u hx)).1⟩
  · rintro ⟨t,h⟩
    exact ⟨Synthesis.trim w t,fun x u hx =>
      into_tree g positive N w x u (cost 0) w t (by simp) (h x u hx)⟩

theorem first_success (positive : ∀ a, 0 < total (g.fee a)) (S : Cases W) (N w : ℕ) :
    (test g S N w ∧ ∀ j < w, ¬ test g S N j) ↔
    IsLeast {j | possible g S N j} w := by
  simp_rw [exact_test g positive]
  constructor
  · rintro ⟨ok,lo⟩
    exact ⟨ok,fun j h => le_of_not_gt fun lt => lo j lt h⟩
  · rintro ⟨ok,lo⟩
    exact ⟨ok,fun j lt h => lt.not_ge (lo (show possible g S N j from h))⟩

/-- The same plan works on a smaller test set or with a larger allowance. -/
theorem relax {N M w v : ℕ} (cut : M ≤ N) (budget : w ≤ v)
    (x : Input) (u : W) (p : Bill) (t : Plan A O) (ok : paid g N w x u p t) :
    paid g M v x u p t := by
  induction t generalizing u p with
  | resume => exact lt_of_le_of_lt cut ok
  | report o => exact ⟨ok.1,fun h => (ok.2 (h.trans cut)).trans budget⟩
  | act a next ih =>
    rw [paid] at ok ⊢
    exact ⟨fun h => (ok.1 (h.trans cut)).trans budget,ok.2.1,
      fun i y e => ih i y _ (ok.2.2 i y e)⟩

theorem monotone (S : Cases W) {M N u v : ℕ} (cut : M ≤ N)
    (small : IsLeast {w | possible g S M w} u)
    (large : IsLeast {w | possible g S N w} v) : u ≤ v := by
  obtain ⟨t,h⟩ := large.1
  exact small.2 (show possible g S M v from
    ⟨t,fun x y e => relax g cut le_rfl x y _ _ (h x y e)⟩)

theorem history_bound (p : Bill) (u w : ℕ) (hu : u ≤ p.f) (hp : total p ≤ w) :
    p.r+p.f+2*(p.c+u) ≤ 3*w ∧ 3+p.c ≤ 3+w := by
  unfold total at hp
  omega

/-- Position of the mark for the j+1 digits of N, leading one included. -/
def code (j N : ℕ) : ℝ := ((N:ℝ) + 1/2) / (2^(j+1):ℝ)

/-- Treat the front of the stack as the most significant digit. -/
def binary : List Bool → ℕ
  | [] => 0
  | false :: bs => binary bs
  | true :: bs => 2^bs.length + binary bs

theorem position (bs : List Bool) :
    Synthesis.word bs * 2^bs.length = (binary bs : ℝ) + 1/2 := by
  induction bs with
  | nil => simp [Synthesis.word,binary]
  | cons b bs ih =>
    cases b <;> simp only [Synthesis.word,binary,List.length_cons,Nat.cast_add,Nat.cast_pow,
      Nat.cast_ofNat,pow_succ] <;> linarith

theorem leading_one (bs : List Bool) :
    Synthesis.word (true :: bs) = code bs.length (binary (true :: bs)) :=
  (eq_div_iff (by positivity)).mpr (position (true :: bs))

theorem suffix (j : ℕ) (n : ℕ) (h : n < 2^j) :
    ∃ bs, bs.length = j ∧ binary bs = n := by
  induction j generalizing n with
  | zero =>
    have : n = 0 := by simpa using h
    exact ⟨[],rfl,this.symm⟩
  | succ j ih =>
    rw [pow_succ] at h
    by_cases lo : n < 2^j
    · obtain ⟨bs,eq,rep⟩ := ih n lo
      exact ⟨false :: bs,by simp [eq],rep⟩
    obtain ⟨bs,eq,rep⟩ := ih (n-2^j) (by omega)
    refine ⟨true :: bs,by simp [eq],?_⟩
    rw [binary,eq,rep]; omega

theorem represented (j N : ℕ) (lo : 2^j ≤ N) (hi : N < 2^(j+1)) :
    ∃ bs, bs.length = j ∧ binary (true :: bs) = N ∧
      Synthesis.word (true :: bs) = code j N := by
  rw [pow_succ] at hi
  obtain ⟨bs,eq,rep⟩ := suffix j (N-2^j) (by omega)
  have e : binary (true :: bs) = N := by rw [binary,eq,rep]; omega
  exact ⟨bs,eq,e,by rw [leading_one,eq,e]⟩

theorem distinct (j : ℕ) : Function.Injective (code j) := by
  intro a b eq
  have h := (div_left_inj₀ (by positivity : (2:ℝ)^(j+1) ≠ 0)).mp eq
  exact_mod_cast add_right_cancel h

theorem grid (j N : ℕ) (lo : 2^j ≤ N) (hi : N < 2^(j+1)) :
    code j N ∈ Set.Ioo (1/2:ℝ) 1 := by
  have lb : (2:ℝ)^j ≤ N := by exact_mod_cast lo
  have ub : (N:ℝ)+1 ≤ (2:ℝ)^(j+1) := by exact_mod_cast hi
  unfold code
  rw [Set.mem_Ioo,lt_div_iff₀ (by positivity),div_lt_iff₀ (by positivity)]
  rw [pow_succ] at ub ⊢
  constructor <;> linarith

/-- Every open subinterval in the upper half has valid requests
above any prescribed cutoff, even with a fixed leading digit. -/
theorem dense_tail (a b : ℝ) (ha : 1/2 ≤ a) (lt : a < b) (hb : b ≤ 1) (K : ℕ) :
    ∃ j N : ℕ, K < N ∧ 2^j ≤ N ∧ N < 2^(j+1) ∧ code j N ∈ Set.Ioo a b := by
  obtain ⟨j,hj⟩ := exists_nat_gt (max (K:ℝ) (2/(b-a)))
  have hj' : (j:ℝ) < (2:ℝ)^j := by exact_mod_cast (Nat.lt_two_pow_self (n := j))
  obtain ⟨large,h⟩ := max_lt_iff.mp (hj.trans hj')
  have big : K < 2^j := by exact_mod_cast large
  have gap := (div_lt_iff₀ (sub_pos.mpr lt)).mp h
  let n := ⌊a * 2^(j+1)⌋₊ + 1
  have lower : 2^j ≤ ⌊a * 2^(j+1)⌋₊ := by
    apply Nat.le_floor
    push_cast
    rw [pow_succ]
    nlinarith [show 0 < (2:ℝ)^j by positivity]
  have lo : a * 2^(j+1) < (n:ℝ) := by simpa [n] using Nat.lt_floor_add_one (a * 2^(j+1))
  have hi : (n:ℝ)+1/2 < b * 2^(j+1) := by
    have f := Nat.floor_le (show 0 ≤ a * 2^(j+1) by
      have : 0 ≤ a := by linarith
      positivity)
    simp only [n,Nat.cast_add,Nat.cast_one]
    rw [pow_succ] at f ⊢
    linarith
  refine ⟨j,n,big.trans_le (lower.trans (Nat.le_succ _)),lower.trans (Nat.le_succ _),?_,?_⟩
  · have : (n:ℝ) < 2^(j+1) := by nlinarith [show 0 < (2:ℝ)^(j+1) by positivity]
    exact_mod_cast this
  · unfold code
    rw [Set.mem_Ioo,lt_div_iff₀ (by positivity),div_lt_iff₀ (by positivity)]
    exact ⟨by linarith,hi⟩

def allows (f : ℕ → ℕ) (answer : ℕ) (t : ℝ) :=
  ∀ j N : ℕ, 2 ≤ N → 2^j ≤ N → N < 2^(j+1) → t = code j N → f N = answer

theorem single_label (f : ℕ → ℕ) (answer K : ℕ)
    (bounded : ∀ N ≥ 2, f N = answer → N ≤ K)
    {E : Type} [TopologicalSpace E] {s : Set E} (conn : IsPreconnected s)
    {t : E → ℝ} (ct : ContinuousOn t s)
    (valid : ∀ z ∈ s, t z ∈ Set.Icc (1/2:ℝ) 1 ∧ allows f answer (t z))
    {p q : E} (hp : p ∈ s) (hq : q ∈ s) : t p = t q := by
  apply ReasonBounds.fixed_answer conn ct _ _ valid hp hq
  intro a b ha lt hb
  obtain ⟨j,N,big,lo,hi,h⟩ := dense_tail _ _ ha lt hb (K+1)
  exact ⟨_,h,fun ok => by have := bounded N (by omega) (ok j N (by omega) lo hi rfl); omega⟩

theorem grid_count (j r k d B : ℕ) (cert : (Fin r → Fin 3) → Fin (B+1) → Polynomial ℝ)
    (ne : ∀ i q, cert i q ≠ 0) (deg : ∀ i q, (cert i q).natDegree ≤ 5^(1+d*k))
    (hit : ∀ N, 2^j ≤ N → N < 2^(j+1) → ∃ i q, (cert i q).IsRoot (code j N)) :
    2^j ≤ 3^r * ((B+1) * 5^(1+d*k)) := by
  let t (x : Fin (2^j)) := code j (2^j+x.val)
  have inj : Function.Injective t := fun _ _ e => Fin.ext (Nat.add_left_cancel (distinct j e))
  exact ReasonBounds.count_labels t inj cert ne deg fun x =>
    hit _ (by omega) (by rw [pow_succ]; omega)

section Certificates
variable {V : Type} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
open scoped InnerProductSpace

/-- In lifted coordinates every linear combination with nonnegative
multipliers of nonnegative constraints is itself nonnegative. -/
theorem combine_nonneg {I : Type} [Fintype I] (f c : I → ℝ)
    (hf : ∀ i, 0 ≤ f i) (hc : ∀ i, 0 ≤ c i) :
    0 ≤ ∑ i, c i * f i := Finset.sum_nonneg fun i _ => mul_nonneg (hc i) (hf i)

theorem combine_strict {I : Type} [Fintype I] (f c : I → ℝ)
    (hf : ∀ i, 0 ≤ f i) (hc : ∀ i, 0 ≤ c i)
    (j : I) (pos : 0 < f j) (used : 0 < c j) :
    0 < ∑ i, c i * f i :=
  Finset.sum_pos' (fun i _ => mul_nonneg (hc i) (hf i))
    ⟨j,Finset.mem_univ _,mul_pos used pos⟩

/-- A supporting affine inequality either excludes the epigraph
or forces its only possible point. -/
theorem tangent (u y : V) (t m : ℝ) (lift : ‖y‖^2 ≤ t) (gap : 0 ≤ m)
    (support : 0 ≤ 2 * inner ℝ u y - t - ‖u‖^2 - m) :
    m = 0 ∧ y = u ∧ t = ‖u‖^2 := by
  have eq := norm_sub_sq_real u y
  have pos := sq_nonneg ‖u-y‖
  have h : ‖u-y‖ = 0 := by nlinarith
  have same := sub_eq_zero.mp (norm_eq_zero.mp h)
  refine ⟨by linarith,same.symm,?_⟩
  rw [same]
  linarith

theorem forced_distances {I J : Type} [Fintype I] (ties : I → ℝ)
    (delta : J → ℝ) (coeff : J → I → ℝ)
    (vanish : ∀ i, ties i = 0)
    (linear : ∀ j, delta j = ∑ i, coeff j i * ties i) :
    ∀ j, delta j = 0 := fun j => by simp [linear j,vanish]

end Certificates

namespace Small
/-- The three initial cuts, with fallback on all unbudgeted inputs. -/
def game : Rules Input Key Key where
  fee _ := cost 1
  step x i a y := y = x ∧ a = match cut i x.left x.right with
    | .lt => 0 | .eq => 1 | .gt => 2
  goal x _ o := side x.left x.right o = Nat.gcd x.left x.right

def start : Cases Input := {z | z.2 = z.1}

def tie (i o : Key) : Plan Key Key :=
  .act i fun a => if a = 1 then .report o else .resume

def three : Plan Key Key :=
  .act 1 fun a => if a = 1 then .report 0 else if a = 0 then tie 0 0 else tie 2 1

theorem good (N w : ℕ) (x : Input) (p : Bill) (i : Key) (next : Fin 3 → Plan Key Key)
    (bound : total p + 1 ≤ w)
    (cont : ∀ a, game.step x i a x → paid game N w x x (p.add (cost 1)) (next a)) :
    paid game N w x x p (.act i next) := by
  rw [paid]
  refine ⟨fun _ => by rw [additive]; exact bound,⟨_,x,rfl,rfl⟩,?_⟩
  rintro a y ⟨rfl,e⟩
  exact cont a ⟨rfl,e⟩

theorem first_two : test game start 2 1 ∧ test game start 3 2 := by
  have pos : ∀ i, 0 < total (game.fee i) := fun _ => Nat.zero_lt_one
  rw [exact_test game pos,exact_test game pos]
  constructor
  · refine ⟨tie 1 0,?_⟩
    rintro x u (hu : u = x)
    subst u
    refine good _ _ _ _ _ _ (by decide) ?_
    intro a e
    have l := x.posL
    have r := x.posR
    simp [game,cut,Nat.compare_eq_ite_lt] at e
    split
    · have eq : x.left = x.right := by split_ifs at e <;> simp at e <;> omega
      simp [paid,game,side,cost,total,Bill.add,eq]
    · rw [paid,size]
      split_ifs at e <;> simp at e <;> omega
  · refine ⟨three,?_⟩
    rintro x u (hu : u = x)
    subst u
    refine good _ _ _ _ _ _ (by decide) ?_
    intro a e
    have l := x.posL
    have r := x.posR
    simp [game,cut,Nat.compare_eq_ite_lt] at e
    split
    · have eq : x.left = x.right := by split_ifs at e <;> simp at e <;> omega
      simp [paid,game,side,cost,total,Bill.add,eq]
    split
    · have lt : x.left < x.right := by split_ifs at e <;> simp at e <;> omega
      refine good _ _ _ _ _ _ (by decide) ?_
      intro b f
      simp [game,cut,Nat.compare_eq_ite_lt] at f
      split
      · have eq : 2*x.left = x.right := by split_ifs at f <;> simp at f <;> omega
        simp [paid,game,side,cost,total,Bill.add,correct _ _ (.inr eq)]
      · rw [paid,size]
        split_ifs at f <;> simp at f <;> omega
    · have gt : x.right < x.left := by split_ifs at e <;> simp at e <;> omega
      refine good _ _ _ _ _ _ (by decide) ?_
      intro b f
      simp [game,cut,Nat.compare_eq_ite_lt] at f
      split
      · have eq : 2*x.right = x.left := by split_ifs at f <;> simp at f <;> omega
        simp [paid,game,side,cost,total,Bill.add,Nat.gcd_comm x.left x.right,
          correct _ _ (.inr eq)]
      · rw [paid,size]
        split_ifs at f <;> simp at f <;> omega

def gapInput : Input := ⟨2,3,by decide,by decide,by decide⟩

theorem no_report : ∀ o, ¬ game.goal gapInput gapInput o := by simp only [game]; decide

theorem forced_stop (x : Input) (hx : size x ≤ 3) (t : Plan Key Key)
    (h : paid game 3 1 x x (cost 1) t) : ∃ o, t = .report o := by
  cases t with
  | report o => exact ⟨o,rfl⟩
  | resume => exact False.elim (hx.not_gt h)
  | act i next =>
    rw [paid] at h
    exact False.elim ((by decide : ¬ 1+1 ≤ 1) (h.1 hx))

theorem overlap : ∀ i, ∃ a, game.step gapInput i a gapInput ∧
    (game.step (unitArm 0) i a (unitArm 0) ∨ game.step (unitArm 1) i a (unitArm 1)) :=
  by simp only [game]; decide

theorem too_small : (¬ test game start 2 0) ∧ (¬ test game start 3 1) := by
  have pos : ∀ i, 0 < total (game.fee i) := fun _ => Nat.zero_lt_one
  rw [exact_test game pos,exact_test game pos]
  constructor
  · rintro ⟨t,h⟩
    have m := h (unitArm 0) _ rfl
    cases t with
    | resume => exact (by decide : ¬ 2 < size (unitArm 0)) m
    | report o => exact no_report o (h gapInput _ rfl).1
    | act i next =>
      rw [paid] at m
      exact (by decide : ¬ 1 ≤ 0) (m.1 (by decide))
  · rintro ⟨t,h⟩
    cases t with
    | resume => exact (by decide : ¬ 3 < size (unitArm 0)) (h (unitArm 0) _ rfl)
    | report o => exact no_report o (h gapInput _ rfl).1
    | act i next =>
      obtain ⟨a,hg,hm⟩ := overlap i
      have stop : ∃ o, next a = .report o := by
        rcases hm with e|e
        · exact forced_stop (unitArm 0) (by decide) _ ((h (unitArm 0) _ rfl).2.2 _ _ e)
        · exact forced_stop (unitArm 1) (by decide) _ ((h (unitArm 1) _ rfl).2.2 _ _ e)
      obtain ⟨o,eq⟩ := stop
      have wrong := (h gapInput _ rfl).2.2 a _ hg
      rw [eq,paid] at wrong
      exact no_report o wrong.1

end Small
end ReasonGCD.Optimum
