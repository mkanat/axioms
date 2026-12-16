import GCDTree

/-! Execution semantics and the public bounds for GCD by Linear Comparisons.
A tree contains no input-dependent choice of tests or outputs at a node.
The evaluator chooses a child from its answer string alone. -/
noncomputable section
namespace ReasonGCD.Tree
open Finset

inductive Program : Type 1 where
  | leaf (out : Form)
  | batch {I J : Type} [Fintype I] [Fintype J] [Nonempty J] [DecidableEq J]
      (tests : I → Form) (code : J → I → Bool) (unique : Function.Injective code)
      (child : J → Program)

namespace Program

/-- Only the answer string is used to look up a child. On a missing
string invFun is arbitrary, so Legal separately rules out such a run. -/
def route {I J : Type} [Nonempty J] (q : I → Form) (code : J → I → Bool) (p : Pt) : J :=
  Function.invFun code (fun i => (q i).bit p)

structure Result where
  value : ℝ
  rounds : ℕ
  work : ℕ

def run : Program → Pt → Result
  | .leaf out, p => ⟨out.val p, 0, 0⟩
  | @batch I _ _ _ _ _ q code _ child, p =>
    let r := (child (route q code p)).run p
    ⟨r.value, r.rounds+1, Fintype.card I + r.work⟩

def leaves : Program → ℕ
  | .leaf _ => 1
  | @batch _ _ _ _ _ _ _ _ _ child => ∑ j, (child j).leaves

def tests : Program → ℕ
  | .leaf _ => 0
  | @batch I _ _ _ _ _ _ _ _ child => Fintype.card I + ∑ j, (child j).tests

def records (P : Program) := P.leaves + P.tests

/-- A missing answer is allowed only off the current input set.
An unreachable child, if listed, must be a leaf. -/
def Legal : Program → Finset Pt → Prop
  | .leaf _, _ => True
  | @batch _ _ _ _ _ _ q code _ child, X =>
    X.Nonempty ∧ (∀ p ∈ X, ∀ i, code (route q code p) i = (q i).bit p) ∧
      ∀ j, (child j).Legal (X.filter fun p => route q code p = j)

def worst (P : Program) (X : Finset Pt) := X.sup fun p => (P.run p).work
def depth (P : Program) (X : Finset Pt) := X.sup fun p => (P.run p).rounds

variable {P : Program} {X : Finset Pt} {d w : ℕ} {v : Pt → ℝ}

theorem toPlan (legal : P.Legal X) (answers : ∀ p ∈ X, (P.run p).value = v p)
    (time : ∀ p ∈ X, (P.run p).rounds ≤ d) (cost : ∀ p ∈ X, (P.run p).work ≤ w) :
    Plan v X d w P.leaves P.tests := by
  induction P generalizing X d w with
  | leaf out => exact Plan.stop out answers
  | @batch I J _ _ _ _ q code inj child ih =>
    obtain ⟨⟨p,hp⟩,bits,all⟩ := legal
    simp only [run] at answers time cost
    have td := time p hp
    have cw := cost p hp
    have sub (j : J) : Plan v (X.filter fun u => route q code u = j) (d-1)
        (w-Fintype.card I) (child j).leaves (child j).tests := by
      apply ih j (all j)
      · intro u hu
        obtain ⟨h,rfl⟩ := mem_filter.mp hu
        exact answers u h
      · intro u hu
        obtain ⟨h,rfl⟩ := mem_filter.mp hu
        have := time u h
        omega
      · intro u hu
        obtain ⟨h,rfl⟩ := mem_filter.mp hu
        have := cost u h
        omega
    have tr := Plan.ask q code inj (route q code) bits _ _ sub
    rw [show d-1+1=d by omega, show Fintype.card I + (w-Fintype.card I)=w by omega] at tr
    exact tr

end Program

/-- Testing equality with 2 permits arbitrary affine rejection values. -/
inductive Task where
  | finding
  | checking

def Task.answer : Task → Pt → ℝ
  | .finding => solve
  | .checking => verify

def Task.accepts : Task → Pt → ℝ → Prop
  | .finding, p, z => z = (g p : ℝ)
  | .checking, p, z => (z = 2 ↔ g p = 2)

abbrev inputs (b : ℕ) := grid (2^b-1)

def Correct (P : Program) (a : Task) (b : ℕ) :=
  P.Legal (inputs b) ∧ ∀ p ∈ inputs b, a.accepts p (P.run p).value

variable {P : Program} {b d m : ℕ} {a : Task}

theorem certificate (ok : Correct P a b) :
    ∃ v, Recognizes v ∧
      Plan v (inputs b) (P.depth (inputs b)) (P.worst (inputs b)) P.leaves P.tests := by
  let v := fun p => if p ∈ inputs b then (P.run p).value else solve p
  refine ⟨v,?_,Program.toPlan ok.1 (fun p hp => by simp only [v,ite_eq_left hp])
    (fun p hp => le_sup (f := fun x => (P.run x).rounds) hp)
    (fun p hp => le_sup (f := fun x => (P.run x).work) hp)⟩
  intro p
  by_cases h : p ∈ inputs b
  · simp only [v, ite_eq_left h]
    have yes := ok.2 p h
    cases a with
    | checking => exact yes
    | finding =>
      change (P.run p).value = solve p at yes
      rw [yes]
      exact solves p
  · simp only [v,ite_eq_right h]
    exact solves p

theorem worst_input (hb : 1 ≤ b) (P : Program) :
    ∃ p ∈ inputs b, (P.run p).work = P.worst (inputs b) := by
  have z : 2^1 ≤ 2^b := Nat.pow_le_pow_right (by decide) hb
  exact exists_mem_eq_sup (s := inputs b) ⟨(1,1),box.mpr (by dsimp; omega)⟩
    (fun p => (P.run p).work) |>.imp (fun _ h => ⟨h.1,h.2.symm⟩)

/-- Cost of writing the listing once and executing K arbitrary requests. -/
def expense (P : Program) {K : ℕ} (requests : Fin K → Pt) :=
  P.records + ∑ i, (P.run (requests i)).work

theorem repeated (hb : 1 ≤ b) (P : Program) (K : ℕ) :
    IsGreatest {z | ∃ xs : Fin K → Pt, (∀ i, xs i ∈ inputs b) ∧ expense P xs = z}
      (P.records + K * P.worst (inputs b)) := by
  obtain ⟨p,hp,h⟩ := worst_input hb P
  constructor
  · exact ⟨fun _ => p,fun _ => hp,by simp [expense,h]⟩
  · rintro z ⟨xs,ok,rfl⟩
    have le (i : Fin K) : (P.run (xs i)).work ≤ P.worst (inputs b) :=
      le_sup (f := fun u => (P.run u).work) (ok i)
    exact Nat.add_le_add_left (by simpa using sum_le_sum (s := univ) (fun i _ => le i)) _

theorem all_trees (hb : 4 ≤ b) (ok : Correct P a b) :
    let Q := P.worst (inputs b)
    2^(2*b-3) < P.leaves ∧ P.leaves ≤ P.records ∧ P.records+1 ≤ 2^(Q+1) ∧
      2*b ≤ Q+2 := by
  obtain ⟨_,hv,tr⟩ := certificate ok
  exact ⟨(sequential hb tr hv).1,Nat.le_add_right _ _,listing tr,(sequential hb tr hv).2.2⟩

/-- Use a round limit D even if the tree stops strictly earlier. -/
theorem bounded (ok : Correct P a b) (hd : P.depth (inputs b) ≤ d) :
    ∃ v, Recognizes v ∧ Plan v (inputs b) d (P.worst (inputs b)) P.leaves P.tests := by
  obtain ⟨v,hv,tr⟩ := certificate ok
  have weaken {X : Finset Pt} {d w l t : ℕ} (h : Plan v X d w l t) (n : ℕ) :
      Plan v X (d+n) w l t := by
    induction h with
    | stop out ok => exact Plan.stop out ok
    | @ask X d w I J _ _ _ q code inj f ans l t sub ih =>
      rw [Nat.succ_add]
      exact Plan.ask q code inj f ans l t ih
  exact ⟨v,hv,by simpa only [Nat.add_sub_of_le hd] using weaken tr (d-P.depth (inputs b))⟩

/-- Write the digits from most to least significant, at most m per axis
in a round. Stop as soon as there is a single position on each axis. -/
def intervals (v : Pt → ℝ) (m : ℕ) : ℕ → ℕ → ℕ → ℕ → Program
  | 0, _, x, y => .leaf ⟨0,0,v (x+1,y+1)⟩
  | d+1, b, x, y =>
    if b = 0 then .leaf ⟨0,0,v (x+1,y+1)⟩ else
    let k := min m b
    let h := 2^(b-k)
    let r := 2^k-1
    .batch (cut r h x y) address address_inj fun j =>
      intervals v m d (b-k) (x+j.1.val*h) (y+j.2.val*h)

/-- The padded square may be missing its upper edges only.
In particular every nonterminal square contains a real input. -/
def interior (X : Finset Pt) (x y n : ℕ) :=
  ∀ p : Pt, x < p.1 → p.1 < x+n → y < p.2 → p.2 < y+n → p ∈ X

theorem interior_child {X : Finset Pt} {x y r h : ℕ} (ph : 0 < h)
    (hx : cell X x y ((r+1)*h)) (ix : interior X x y ((r+1)*h))
    (j : Fin (r+1) × Fin (r+1)) :
    interior (X.filter fun p => chooseCell r h x y p = j)
      (x+j.1.val*h) (y+j.2.val*h) h := by
  intro p a b c e
  have sx := Nat.mul_le_mul_right h j.1.isLt
  have sy := Nat.mul_le_mul_right h j.2.isLt
  rw [Nat.succ_mul] at sx sy
  have hp := ix p (by omega) (by omega) (by omega) (by omega)
  have eq {z u i : ℕ} (lo : z < u) (hi : u ≤ z+(r+1)*h)
      (s : z+i*h < u) (t : u < z+i*h+h) : (digit r h z u).val = i := by
    obtain ⟨l,g⟩ := locate ph lo hi
    rcases lt_trichotomy (digit r h z u).val i with w|w|w
    · have le := Nat.mul_le_mul_right h w
      rw [Nat.succ_mul] at le
      omega
    · exact w
    · have le := Nat.mul_le_mul_right h w
      rw [Nat.succ_mul] at le
      omega
  obtain ⟨⟨l1,u1⟩,l2,u2⟩ := hx p hp
  exact mem_filter.mpr ⟨hp,Prod.ext (Fin.ext (eq l1 u1 a b)) (Fin.ext (eq l2 u2 c e))⟩

structure Built (P : Program) (v : Pt → ℝ) (X : Finset Pt) (b d m : ℕ) : Prop where
  legal : P.Legal X
  output : ∀ p ∈ X, (P.run p).value = v p
  rounds : ∀ p ∈ X, (P.run p).rounds ≤ d
  work : ∀ p ∈ X, (P.run p).work ≤ d*(2*(2^m-1))
  leaves : P.leaves = (2^b)^2
  storage : P.tests+1 ≤ (2^b)^2
  exactCost : b = d*m → ∀ p ∈ X, (P.run p).work = d*(2*(2^m-1))
  exactSize : b = d*m → P.tests*(2^m+1)+2 = 2*(2^b)^2

theorem final_cell (v : Pt → ℝ) (X : Finset Pt) (x y d m : ℕ) (hm : 0 < m)
    (hx : cell X x y (2^0)) :
    Built (.leaf ⟨0,0,v (x+1,y+1)⟩) v X 0 d m := by
  refine ⟨trivial,?_,fun _ _ => Nat.zero_le _,fun _ _ => Nat.zero_le _,rfl,le_rfl,?_,?_⟩
  · intro p hp
    have h := hx p hp
    have e : p = (x+1,y+1) := Prod.ext (by dsimp;omega) (by dsimp;omega)
    simp [Program.run,Form.val,e]
  · intro e
    have : d = 0 := (Nat.mul_eq_zero.mp e.symm).resolve_right hm.ne'
    simp [this,Program.run]
  · simp [Program.tests]

open Program in
theorem intervals_built (v : Pt → ℝ) (d m b x y : ℕ) (hm : 0 < m) (hb : b ≤ d*m)
    (X : Finset Pt) (hx : cell X x y (2^b)) (ix : interior X x y (2^b)) :
    Built (intervals v m d b x y) v X b d m := by
  induction d generalizing b x y X with
  | zero =>
    have : b = 0 := by omega
    subst b
    exact final_cell v X x y _ m hm hx
  | succ d ih =>
    by_cases done : b = 0
    · subst b
      rw [intervals,ite_eq_left rfl]
      exact final_cell v X x y _ m hm hx
    let k := min m b
    let h := 2^(b-k)
    let r := 2^k-1
    let J := Fin (r+1) × Fin (r+1)
    let f := chooseCell r h x y
    let next : J → Program := fun j =>
      intervals v m d (b-k) (x+j.1.val*h) (y+j.2.val*h)
    have ph : 0 < h := by unfold h; positivity
    have pr : r+1 = 2^k := Nat.sub_add_cancel (Nat.one_le_pow _ _ (by decide))
    have split : 2^b = (r+1)*h := by
      rw [pr,← pow_add]; congr 1; unfold k;omega
    have kr : r ≤ 2^m-1 :=
      Nat.sub_le_sub_right (Nat.pow_le_pow_right (by decide) (min_le_left m b)) _
    have witness : X.Nonempty := by
      have : 2^1 ≤ 2^b := Nat.pow_le_pow_right (by decide) (by omega)
      exact ⟨(x+1,y+1),ix _ (by simp) (by dsimp;omega) (by simp) (by dsimp;omega)⟩
    rw [split] at hx ix
    rw [Nat.succ_mul] at hb
    have sub (j : J) : Built (next j) v (X.filter fun p => f p = j) (b-k) d m :=
      ih (b-k) _ _ (by unfold k;omega) _ (next_cell ph hx j) (interior_child ph hx ix j)
    have route_eq (p : Pt) (hp : p ∈ X) :
        route (cut r h x y) address p = f p := by
      have e : address (f p) = fun i => (cut r h x y i).bit p := funext (test_cell ph hx p hp)
      unfold route
      rw [← e]
      exact Function.leftInverse_invFun address_inj _
    have child_set (j : J) : (X.filter fun p => route (cut r h x y) address p = j) =
        (X.filter fun p => f p = j) := filter_congr fun p hp => by rw [route_eq p hp]
    have child_mem (p : Pt) (hp : p ∈ X) : p ∈ X.filter (fun u => f u = f p) :=
      mem_filter.mpr ⟨hp,rfl⟩
    have jc : Fintype.card J = (r+1)^2 := by simp [J,sq]
    have eq : intervals v m (d+1) b x y =
        Program.batch (cut r h x y) address address_inj next := by
      rw [intervals,ite_eq_right done]
    rw [eq]
    constructor
    · refine ⟨witness,?_,?_⟩
      · intro p hp i
        rw [route_eq p hp]
        exact test_cell ph hx p hp i
      · intro j
        rw [child_set]
        exact (sub j).legal
    · intro p hp
      rw [run,route_eq p hp]
      exact (sub (f p)).output p (child_mem p hp)
    · intro p hp
      rw [run,route_eq p hp]
      exact Nat.succ_le_succ ((sub (f p)).rounds p (child_mem p hp))
    · intro p hp
      simp only [run,route_eq p hp,Fintype.card_sum,Fintype.card_fin,Nat.succ_mul d]
      have := (sub (f p)).work p (child_mem p hp)
      omega
    · rw [leaves,split,mul_pow,← jc]
      simp only [fun j => (sub j).leaves,sum_const,card_univ,smul_eq_mul]
      rfl
    · have s := sum_le_sum (s := univ) fun j _ => (sub j).storage
      simp only [sum_add_distrib,sum_const,card_univ,smul_eq_mul,mul_one,jc] at s
      rw [tests,split,mul_pow,Fintype.card_sum,Fintype.card_fin]
      change (∑ j, (next j).tests) + (r+1)^2 ≤ (r+1)^2*h^2 at s
      nlinarith
    · intro full p hp
      rw [Nat.succ_mul] at full
      have km : k = m := by unfold k;omega
      have e := (sub (f p)).exactCost (by omega) p (child_mem p hp)
      simp only [run,route_eq p hp,Fintype.card_sum,Fintype.card_fin,e,Nat.succ_mul d]
      rw [km] at pr
      omega
    · intro full
      rw [Nat.succ_mul] at full
      have km : k = m := by unfold k;omega
      have es := sum_congr (s₁ := univ) (s₂ := univ)
        (f := fun j => (next j).tests*(2^m+1)+2)
        (g := fun _ => 2*h^2) rfl (fun i _ => (sub i).exactSize (by omega))
      simp only [sum_add_distrib,← sum_mul,sum_const,card_univ,smul_eq_mul,jc] at es
      rw [tests,split,Fintype.card_sum,Fintype.card_fin]
      rw [km] at pr
      rw [← pr] at es ⊢
      nlinarith only [es]

def prepared (a : Task) (b d m : ℕ) := intervals a.answer m d b 0 0

theorem prepared_built (a : Task) (hm : 0 < m) (h : b ≤ d*m) :
    Built (prepared a b d m) a.answer (inputs b) b d m := by
  apply intervals_built _ _ _ _ _ _ hm h
  · intro p hp
    have := box.mp hp
    omega
  · intro p a1 a2 a3 a4
    exact box.mpr (by omega)

theorem construction_bounds (a : Task) (hm : 0 < m) (h : b ≤ d*m) :
    let R := prepared a b d m
    Correct R a b ∧ R.depth (inputs b) ≤ d ∧
    R.worst (inputs b) ≤ d*(2*(2^m-1)) ∧ R.leaves = 4^b ∧ R.records < 2*4^b := by
  have g := prepared_built a hm h
  refine ⟨⟨g.legal,?_⟩,Finset.sup_le g.rounds,Finset.sup_le g.work,?_,?_⟩
  · intro p hp
    rw [g.output p hp]
    cases a with
    | finding => rfl
    | checking => exact verifies p
  · rw [g.leaves,← pow_mul,mul_comm, pow_mul]
    rfl
  · have eq : (2^b)^2 = 4^b := by rw [← pow_mul,mul_comm, pow_mul]; rfl
    unfold Program.records
    rw [g.leaves,← eq]
    have := g.storage
    omega

theorem exact_listing (a : Task) (hb : 1 ≤ b) (h : b = d*m) :
    let R := prepared a b d m
    let Q := R.worst (inputs b)
    let S := R.records
    Correct R a b ∧ R.depth (inputs b) ≤ d ∧ R.leaves = 4^b ∧
      (∀ p ∈ inputs b, (R.run p).work = Q) ∧
      Q = 2*d*(2^m-1) ∧ (S-4^b)*(Q+4*d) = 4*d*(4^b-1) := by
  have hm : 0 < m := Nat.pos_of_ne_zero (by intro e; rw [e,mul_zero] at h; omega)
  obtain ⟨ok,depth,_,leaves,_⟩ := construction_bounds a hm h.le
  have facts := prepared_built a hm h.le
  obtain ⟨p,hp,hp'⟩ := worst_input hb (prepared a b d m)
  have w := hp'.symm.trans (facts.exactCost h p hp)
  refine ⟨ok,depth,leaves,fun u hu => (facts.exactCost h u hu).trans w.symm,
    w.trans (by ring),?_⟩
  have t := facts.exactSize h
  rw [← facts.leaves,leaves] at t
  unfold Program.records
  rw [leaves,Nat.add_sub_cancel_left,w,Nat.mul_sub_left_distrib (4*d),mul_one]
  have e : 2*(2^m-1)+4 = 2*(2^m+1) := by have := Nat.one_le_pow m 2 (by decide);omega
  apply Nat.eq_sub_of_add_eq
  nlinarith only [congrArg (fun z => 2*d*z) t, congrArg (fun z => (prepared a b d m).tests*d*z) e]

/-! The minima below range over programs, with no correctness or cost
hypotheses about a supplied solver. The witnesses come from intervals. -/

def scores (A : Program → Prop) (cost : Program → ℕ) : Set ℕ :=
  {z | ∃ P, A P ∧ cost P = z}

private theorem sandwich {A : Program → Prop} {cost : Program → ℕ} {lo hi k : ℕ}
    (lower : ∀ P, A P → lo ≤ k * cost P) (upper : ∃ P, A P ∧ cost P ≤ hi) :
    ∃ q, IsLeast (scores A cost) q ∧ lo ≤ k*q ∧ q ≤ hi := by
  classical
  obtain ⟨t,ht,e⟩ := upper
  have h : ∃ z, z ∈ scores A cost := ⟨cost t,t,ht,rfl⟩
  obtain ⟨p,hp,eq⟩ := Nat.find_spec h
  refine ⟨Nat.find h, ⟨Nat.find_spec h,fun _ hx => Nat.find_min' h hx⟩, ?_,
    (Nat.find_min' h (m := cost t) ⟨t,ht,rfl⟩).trans e⟩
  rw [← eq]
  exact lower p hp

theorem theorem_one (a : Task) (hb : 4 ≤ b) :
    ∃ q, IsLeast (scores (fun P => Correct P a b) (fun P => P.worst (inputs b))) q ∧
      2*b-2 ≤ q ∧ q ≤ 2*b := by
  obtain ⟨ok,_,w,_,_⟩ := construction_bounds (b := b) (d := b) (m := 1) a
    (by decide) (by simp)
  have lower (P : Program) (h : Correct P a b) : 2*b-2 ≤ 1*P.worst (inputs b) := by
    have := (all_trees hb h).2.2.2
    omega
  simpa only [one_mul] using sandwich (cost := fun P => P.worst (inputs b)) (hi := 2*b)
    lower ⟨_,ok,by simpa [mul_comm] using w⟩

def eligible (a : Task) (b d : ℕ) (P : Program) :=
  Correct P a b ∧ P.depth (inputs b) ≤ d

def width (b d : ℕ) := (b+d-1)/d

theorem width_spec (hb : 4 ≤ b) (hd : 0 < d) :
    0 < width b d ∧ b ≤ d*width b d ∧ d*width b d < b+d := by
  unfold width
  have := Nat.div_add_mod (b+d-1) d
  have := Nat.mod_lt (b+d-1) hd
  refine ⟨?_,by omega,by omega⟩
  by_contra! h
  have zero : d*((b+d-1)/d) = 0 := by rw [Nat.eq_zero_of_le_zero h,mul_zero]
  omega

theorem theorem_two (a : Task) (hb : 4 ≤ b) (hd : 0 < d) (db : d ≤ b) :
    let m := width b d
    ∃ q, IsLeast (scores (eligible a b d) (fun P => P.worst (inputs b))) q ∧
      d*2^m ≤ 8*q ∧ q ≤ d*(2*(2^m-1)) := by
  have hm := width_spec hb hd
  obtain ⟨ok,r,w,_,_⟩ := construction_bounds a hm.1 hm.2.1
  refine sandwich (fun P hp => ?_) ⟨_,⟨ok,r⟩,w⟩
  obtain ⟨_,hv,tr⟩ := bounded hp.1 hp.2
  exact scale hb hd db hm.2.2 tr hv

theorem space_minimum (a : Task) (hb : 4 ≤ b) (hd : 0 < d) :
    ∃ s, IsLeast (scores (eligible a b d) Program.records) s ∧
      2^(2*b-3) < s ∧ s < 2*4^b := by
  have hm := width_spec hb hd
  obtain ⟨ok,r,_,_,t⟩ := construction_bounds a hm.1 hm.2.1
  have lower (P : Program) (h : eligible a b d P) : 2^(2*b-3)+1 ≤ 1*P.records := by
    obtain ⟨l,s,_⟩ := all_trees hb h.1
    omega
  obtain ⟨s,h,u,v⟩ := sandwich (cost := Program.records) (hi := 2*4^b-1)
    lower ⟨_,⟨ok,r⟩,by omega⟩
  exact ⟨s,h,by omega,by omega⟩

theorem joint_minimum (a : Task) (hb : 4 ≤ b) (hd : 0 < d) (db : d ≤ b) (K : ℕ) :
    let B := budget b d (width b d) K
    ∃ z, IsLeast (scores (eligible a b d) (fun P => P.records + K*P.worst (inputs b))) z ∧
      B ≤ 8*z ∧ z ≤ 2*B := by
  have hm := width_spec hb hd
  obtain ⟨ok,r,w,_,s⟩ := construction_bounds a hm.1 hm.2.1
  refine sandwich (fun P hp => ?_) ⟨_,⟨ok,r⟩,?_⟩
  · obtain ⟨_,hv,tr⟩ := bounded hp.1 hp.2
    exact joint_lower hb hd db hm.2.2 tr hv K
  · apply (Nat.add_le_add s.le (Nat.mul_le_mul_left K w)).trans
    unfold budget
    nlinarith only [Nat.mul_le_mul_left (K*d*2) (Nat.sub_le (2^width b d) 1)]

/-- Eliminate the bit width from the unrestricted comparison minimum
and the storage minimum at b rounds. -/
theorem log_space (a : Task) (hb : 4 ≤ b) :
    ∃ q s, IsLeast (scores (fun P => Correct P a b) (fun P => P.worst (inputs b))) q ∧
      IsLeast (scores (eligible a b b) Program.records) s ∧
      2^q < 8*s ∧ s < 8*2^q := by
  obtain ⟨q,hq,l,u⟩ := theorem_one a hb
  obtain ⟨s,hs,x,y⟩ := space_minimum a hb (show 0 < b by omega)
  have e : 4^b = 2^(2*b) := by rw [pow_mul]; rfl
  have f : 2^(2*b) = 8*2^(2*b-3) := by
    rw [show (8:ℕ) = 2^3 by decide,← pow_add,show 3+(2*b-3)=2*b by omega]
  have lo := Nat.pow_le_pow_right (by decide : 0 < 2) l
  have rel : 2^(2*b) = 4*2^(2*b-2) := by
    rw [show (4:ℕ) = 2^2 by decide,← pow_add,show 2+(2*b-2)=2*b by omega]
  have hi := Nat.pow_le_pow_right (by decide : 0 < 2) u
  exact ⟨q,s,hq,hs,by omega,by omega⟩

/-- Integer-power form of the comparison/space relation at D rounds.
Both minima are taken independently. -/
theorem round_space (a : Task) (hb : 4 ≤ b) (hd : 0 < d) (db : d ≤ b) :
    ∃ q s, IsLeast (scores (eligible a b d) (fun P => P.worst (inputs b))) q ∧
      IsLeast (scores (eligible a b d) Program.records) s ∧
      d^(2*d)*s ≤ 2*(8*q)^(2*d) ∧ q^(2*d) ≤ 8*(4*d)^(2*d)*s := by
  obtain ⟨q,hq,l,u⟩ := theorem_two a hb hd db
  obtain ⟨s,hs,x,y⟩ := space_minimum a hb hd
  have hm := width_spec hb hd
  have e : (2^width b d)^(2*d) = 4^(d*width b d) := by
    rw [← pow_mul,show width b d*(2*d)=2*(d*width b d) by ring,pow_mul]
    rfl
  have f : 4^b = 8*2^(2*b-3) := by
    rw [show (4:ℕ) = 2^2 by decide,← pow_mul,show (8:ℕ) = 2^3 by decide,
      ← pow_add,show 3+(2*b-3)=2*b by omega]
  refine ⟨q,s,hq,hs,?_,?_⟩
  · have h := Nat.pow_le_pow_left l (2*d)
    rw [mul_pow,e] at h
    have seen := Nat.pow_le_pow_right (by decide : 0 < 4) hm.2.1
    calc
      _ ≤ d^(2*d)*(2*4^(d*width b d)) := Nat.mul_le_mul_left _ (by omega)
      _ = 2*(d^(2*d)*4^(d*width b d)) := by ring
      _ ≤ _ := Nat.mul_le_mul_left _ h
  · have up : q ≤ 2*d*2^width b d := by
      rw [mul_comm 2 d,mul_assoc]
      exact u.trans (Nat.mul_le_mul_left _ (Nat.mul_le_mul_left _ (Nat.sub_le _ _)))
    have h := Nat.pow_le_pow_left up (2*d)
    rw [mul_pow,e] at h
    have seen := Nat.pow_le_pow_right (by decide : 0 < 4) hm.2.2.le
    rw [pow_add,show (4:ℕ)^d = 2^(2*d) by rw [pow_mul]; rfl] at seen
    calc
      _ ≤ _ := h
      _ ≤ (2*d)^(2*d)*(4^b*2^(2*d)) := Nat.mul_le_mul_left _ seen
      _ = (4*d)^(2*d)*4^b := by rw [show 4*d=(2*d)*2 by ring, mul_pow (2*d) 2]; ring
      _ ≤ (4*d)^(2*d)*(8*s) := Nat.mul_le_mul_left _ (by omega)
      _ = _ := by ring

/-- A property of GCD before choosing an algorithm or an input format.
The other operand can distinguish any two distinct candidates. -/
theorem operand_distinction {M x y : ℕ} (hx : x ∈ Icc 1 M) (hy : y ∈ Icc 1 M) :
    (∀ z ∈ Icc 1 M, Nat.gcd x z = Nat.gcd y z) ↔ x = y := by
  constructor
  · intro h
    have ex := h x hx
    have ey := h y hy
    rw [Nat.gcd_self] at ex ey
    exact Nat.le_antisymm
      (ex.le.trans (Nat.gcd_le_left _ (mem_Icc.mp hy).1))
      (ey.ge.trans (Nat.gcd_le_left _ (mem_Icc.mp hx).1))
  · rintro rfl z _
    rfl

/-- Any separate descriptions sufficient for exact GCD preserve both
operands individually, regardless of the function combining them. -/
theorem independent_inputs {M : ℕ} {A B : Type*} (left : ℕ → A) (right : ℕ → B)
    (combine : A → B → ℕ)
    (ok : ∀ x ∈ Icc 1 M, ∀ y ∈ Icc 1 M, combine (left x) (right y) = Nat.gcd x y) :
    Set.InjOn left ↑(Icc 1 M) ∧ Set.InjOn right ↑(Icc 1 M) := by
  constructor
  · intro x hx y hy e
    apply (operand_distinction hx hy).mp
    intro z hz
    rw [← ok x hx z hz, ← ok y hy z hz, e]
  · intro x hx y hy e
    apply (operand_distinction hx hy).mp
    intro z hz
    rw [Nat.gcd_comm x z,Nat.gcd_comm y z,← ok z hz x hx,← ok z hz y hy,e]

/-- The second operand arrives only after the first has been replaced by
an arbitrary state. Count everything that survives, including control. -/
theorem handoff_states {M : ℕ} {A : Type*} [DecidableEq A]
    (keep : ℕ → A) (finish : A → ℕ → ℕ)
    (ok : ∀ x ∈ Icc 1 M, ∀ y ∈ Icc 1 M, finish (keep x) y = Nat.gcd x y) :
    ((Icc 1 M).image keep).card = M := by
  have inj := (independent_inputs keep id finish ok).1
  rw [card_image_of_injOn inj, Nat.card_Icc]
  omega

/-- Exactly b bits of fixed-width state suffice and are necessary. The
state labels range over 0,...,2^k-1. Computation on either side is free. -/
theorem handoff_bits (hb : 2 ≤ b) (k : ℕ) :
    (∃ (keep : ℕ → ℕ) (finish : ℕ → ℕ → ℕ),
      (∀ x ∈ Icc 1 (2^b-1), keep x < 2^k) ∧
      ∀ x ∈ Icc 1 (2^b-1), ∀ y ∈ Icc 1 (2^b-1), finish (keep x) y = Nat.gcd x y)
      ↔ b ≤ k := by
  constructor
  · rintro ⟨keep,finish,small,ok⟩
    have sub : (Icc 1 (2^b-1)).image keep ⊆ range (2^k) := by
      intro z hz
      obtain ⟨x,hx,rfl⟩ := mem_image.mp hz
      exact mem_range.mpr (small x hx)
    have le := card_le_card sub
    rw [handoff_states keep finish ok,card_range] at le
    by_contra! h
    have lt := Nat.pow_le_pow_right (by decide : 0 < 2) (show k+1 ≤ b from h)
    have four := Nat.pow_le_pow_right (by decide : 0 < 2) hb
    rw [pow_succ] at lt
    omega
  · intro le
    refine ⟨id,Nat.gcd,?_,fun _ _ _ _ => rfl⟩
    intro x hx
    have := (mem_Icc.mp hx).2
    have := (mem_Icc.mp hx).1
    have := Nat.pow_le_pow_right (by decide : 0 < 2) le
    dsimp
    omega

end ReasonGCD.Tree
