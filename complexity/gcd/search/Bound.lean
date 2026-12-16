import GCDOptimum

/-! Counts used by the short-work obstruction in README.md. -/
namespace GCDSearchCheck
open Polynomial

abbrev Arms := ℕ × ℕ

def cover : ℕ → List Arms → Bool
  | 0, xs => xs.isEmpty
  | w+1, xs =>
    xs.isEmpty || (w+1 > 4) || (w+1 == 4 && xs.length ≤ 4) ||
      (w+1 == 3 && xs.length ≤ 1) ||
      ([0,1,2] : List (Fin 3)).any fun i =>
        let answer (x : Arms) := ReasonGCD.Compatibility.cut i x.1 x.2
        cover w (xs.filter fun x => answer x == .lt) &&
        cover w (xs.filter fun x => answer x == .gt)

def five : List Arms := [(1,3),(1,2),(1,1),(2,1),(3,1)]

theorem short_budget : cover 4 five = false ∧ cover 5 five = true ∧
    cover 1 [(1,1)] = true ∧ cover 1 [(1,2),(1,1),(2,1)] = false ∧
    cover 2 [(1,2),(1,1),(2,1)] = true := by decide

/-- A row of the lifted equations, in the order v, y, 1. -/
structure Row where
  a : ℝ
  b : Polynomial ℝ
  c : Polynomial ℝ
  db : b.natDegree ≤ 1
  dc : c.natDegree ≤ 2

noncomputable def minor (p q : Row) := C p.a * q.b - C q.a * p.b
noncomputable def determinant (p q r : Row) :=
  minor p q * r.c + minor q r * p.c + minor r p * q.c

theorem linear (p q : Row) : (minor p q).natDegree ≤ 1 := by
  refine natDegree_sub_le _ _ |>.trans (max_le ?_ ?_)
  · exact (natDegree_mul_le).trans (by simpa using q.db)
  · exact (natDegree_mul_le).trans (by simpa using p.db)

theorem cubic (p q r : Row) : (determinant p q r).natDegree ≤ 3 := by
  have summand (i j k : Row) : (minor i j * k.c).natDegree ≤ 3 :=
    natDegree_mul_le.trans (Nat.add_le_add (linear i j) k.dc)
  exact (natDegree_add_le _ _).trans (max_le
    ((natDegree_add_le _ _).trans (max_le (summand p q r) (summand q r p))) (summand r p q))

theorem vanishes (p q r : Row) (x v y : ℝ)
    (hp : p.a*v + p.b.eval x*y + p.c.eval x = 0)
    (hq : q.a*v + q.b.eval x*y + q.c.eval x = 0)
    (hr : r.a*v + r.b.eval x*y + r.c.eval x = 0) :
    (determinant p q r).eval x = 0 := by
  simp only [determinant,minor,eval_add,eval_mul,eval_sub,eval_C]
  rw [show p.c.eval x = -(p.a*v + p.b.eval x*y) by linarith,
      show q.c.eval x = -(q.a*v + q.b.eval x*y) by linarith,
      show r.c.eval x = -(r.a*v + r.b.eval x*y) by linarith]
  ring

theorem capacity (p q r : Row) (regular : minor p q ≠ 0)
    (nontrivial : determinant p q r ≠ 0) (s : Finset ℝ)
    (hit : ∀ x ∈ s, (minor p q).eval x = 0 ∨
      ∃ v y : ℝ, p.a*v + p.b.eval x*y + p.c.eval x = 0 ∧
        q.a*v + q.b.eval x*y + q.c.eval x = 0 ∧ r.a*v + r.b.eval x*y + r.c.eval x = 0) :
    s.card ≤ 4 := by
  have sub : s.val ⊆ (minor p q * determinant p q r).roots := by
    intro x hx
    apply (mem_roots (mul_ne_zero regular nontrivial)).mpr
    rw [IsRoot.def,eval_mul]
    rcases hit x hx with hz|⟨v,y,hp,hq,hr⟩
    · rw [hz,zero_mul]
    · rw [vanishes p q r x v y hp hq hr,mul_zero]
  exact (card_le_degree_of_subset_roots sub).trans
    (natDegree_mul_le.trans (Nat.add_le_add (linear p q) (cubic p q r)))

end GCDSearchCheck

namespace GCDSearchCheck

/-! The four-point obstruction for five units of work. Coordinates are
in proof units. The rows of a question are multiplied by the corresponding
powers of the denominator. This leaves all zero tests invariant. -/
abbrev Triple := ℤ × ℤ × ℤ
abbrev Column := List Triple

def edge (x : List ℤ) (i j : ℕ) : Triple :=
  let d := x[i]! - x[j]!
  if i == 3 then (1,-2*x[j]!,x[j]!^2)
  else if j == 3 then (1,-2*x[i]!,x[i]!^2)
  else (0,0,d^2)

def gap (p i j k : ℕ) (x : List ℤ) : Triple :=
  let (a,b,c) := edge x p i
  let (u,v,w) := edge x p j
  (k*a-u,k*b-v,k*c-w)

def columns : List Column := do
  let p ← List.range 4
  let i ← List.range 4
  let j ← List.range 4
  let k ← [1,4]
  guard (p != i && p != j && i != j && (i < j || k == 4))
  pure ([[0,1,5],[0,1,4],[0,1,3],[0,2,5]].map (gap p i j k))

def minorAt (u v : Triple) : ℤ := u.1*v.2.1 - v.1*u.2.1
def detAt (u v w : Triple) : ℤ :=
  minorAt u v * w.2.2 + minorAt v w * u.2.2 + minorAt w u * v.2.2

def misses (rows : List Column) (u v : Column) : Bool :=
  let idx := List.range 4
  let regular := idx.filter fun i => minorAt u[i]! v[i]! != 0
  regular.isEmpty || regular.any fun i =>
    rows.all fun w => detAt u[i]! v[i]! w[i]! != 0 ||
      idx.all fun j => detAt u[j]! v[j]! w[j]! == 0

set_option maxRecDepth 10000 in
set_option maxHeartbeats 2000000 in
theorem four_positions :
    let rows := columns
    rows.length = 36 ∧ rows.all (fun u => rows.all (misses rows u)) = true := by
  decide +kernel

end GCDSearchCheck

namespace GCDSearchCheck

/-! Necessary conditions only. Give every rank drop to the solver. A zero
at four distinct arguments makes the cubic identically zero. The extra
coordinate in slot 4 is a deliberately unhelpful free helper. -/

def sample : List (ℤ × ℤ) :=
  [(1,5),(1,4),(1,3),(2,5),(3,5),(1,2),(2,3),(3,4),(4,5)]

def table (free : Bool) (onlyTies : Bool) : List Column := do
  let names := List.range (if free then 5 else 4)
  let p ← names
  let i ← names
  let j ← names
  let k ← [1,4]
  guard (p != i && p != j && i != j && (i < j || k == 4))
  guard (!onlyTies || p == 3 || i == 3 || j == 3)
  pure (sample.map fun (a,b) => gap p i j k [0,a,b,0,10*b])

def proportional (u v : Triple) : Bool :=
  minorAt u v == 0 && u.1*v.2.2 == u.2.2*v.1 && u.2.1*v.2.2 == u.2.2*v.2.1

def singleHits (u : Column) (i : ℕ) : Bool :=
  (table false false).any fun w =>
    proportional u[i]! w[i]! &&
    !(List.range 4).all (fun j => proportional u[j]! w[j]!)

theorem single_ties :
    (table false true).all (fun u =>
      !(singleHits u 0 && singleHits u 1) && !singleHits u 3 && !singleHits u 4) = true := by
  decide +kernel

/-- Cramer's rule. At a regular point v*d and y*d are integers, where
d is the minor. Check the parabola and exclude the three occupied points. -/
def couldPlace (u v : Triple) (x : ℤ × ℤ) : Bool :=
  let d := minorAt u v
  let norm := u.2.1*v.2.2 - v.2.1*u.2.2
  let axial := u.2.2*v.1 - v.2.2*u.1
  d == 0 || norm*d > axial^2 ||
    (norm*d == axial^2 && axial != 0 && axial != x.1*d && axial != x.2*d)

def pairCheck (reads : List Column) (u v : Column) : Bool :=
  let idx := List.range 9
  let drops := idx.filter fun i => minorAt u[i]! v[i]! == 0
  if drops.length == 9 then true else
  let legal := fun i => couldPlace u[i]! v[i]! sample[i]!
  let possible := fun w i => detAt u[i]! v[i]! w[i]! == 0
  let informative := fun w => !(List.range 4).all (possible w)
  let exposed := fun i => drops.contains i || reads.any fun w => possible w i && informative w
  (!(idx.all legal) || !exposed 3 || !exposed 4) &&
    reads.all fun w =>
      if !informative w then true else
      let hits := idx.filter fun i => drops.contains i || possible w i
      hits.length ≤ 3 && !(hits.contains 3 && hits.contains 4) &&
        !(legal 0 && legal 1 && hits.contains 0 && hits.contains 1)

set_option maxRecDepth 20000 in
set_option maxHeartbeats 6000000 in
theorem pair_checks :
    let rows := table false true
    let reads := table false false
    rows.length = 27 ∧ reads.length = 36 ∧
      rows.all (fun u => rows.all (pairCheck reads u)) = true := by
  decide +kernel

set_option maxRecDepth 20000 in
set_option maxHeartbeats 8000000 in
theorem free_helper :
    let rows := table true true
    let reads := table true false
    rows.length = 54 ∧ reads.length = 90 ∧
      rows.all (fun u => rows.all (misses reads u)) = true := by
  decide +kernel

end GCDSearchCheck

namespace GCDSearchCheck

/-! In the outer third, a sixth, fifth and quarter must all be
addressed by the same first placement if no prior helper exists.
An extra unscored position checks a necessary legality condition. -/
def outer : List (ℤ × ℤ) := [(1,6),(1,5),(1,4),(1,100)]

def outerRows (onlyTies : Bool) : List Column := do
  let p ← List.range 4
  let i ← List.range 4
  let j ← List.range 4
  let k ← [1,4]
  guard (p != i && p != j && i != j && (i < j || k == 4))
  guard (!onlyTies || p == 3 || i == 3 || j == 3)
  pure (outer.map fun (a,b) => gap p i j k [0,a,b,0])

def missesOuter (rows : List Column) (u v : Column) : Bool :=
  !(List.range 4).all (fun i => couldPlace u[i]! v[i]! outer[i]!) ||
  let regular := (List.range 3).filter fun i => minorAt u[i]! v[i]! != 0
  regular.isEmpty || regular.any fun i =>
    rows.all fun w => detAt u[i]! v[i]! w[i]! != 0 ||
      (List.range 4).all fun j => detAt u[j]! v[j]! w[j]! == 0

set_option maxRecDepth 10000 in
set_option maxHeartbeats 2000000 in
theorem outer_third :
    let rows := outerRows true
    let reads := outerRows false
    rows.all (fun u => rows.all (missesOuter reads u)) = true := by
  decide +kernel

end GCDSearchCheck

namespace GCDSearchCheck

/-- O is the origin, U has coordinate -d and V has coordinate 2d.
The second coordinate below is the squared norm. -/
def forced (d y v : ℝ) : Prop :=
  4 * (v - 4*d*y + 4*d^2) = v + 2*d*y + d^2 ∧ 4 * (2*d)^2 = v

theorem paired_placement (d : ℝ) (hd : 0 < d) :
    forced d (7*d/2) (16*d^2) ∧ (7*d/2)^2 < 16*d^2 := by
  refine ⟨⟨by ring, by ring⟩, ?_⟩
  nlinarith [sq_pos_of_pos hd]

theorem paired_read (d y v b : ℝ) (hd : 0 < d) (h : forced d y v) :
    (4 * (v - 2*b*y + b^2) = v ↔ b = 3*d ∨ b = 4*d) := by
  obtain ⟨h₁,h₂⟩ := h
  have hy : y = 7*d/2 := by
    apply mul_left_cancel₀ hd.ne'
    nlinarith
  have hv : v = 16*d^2 := by linarith
  have factor : 4 * (v - 2*b*y + b^2) - v = 4 * ((b - 3*d) * (b - 4*d)) := by
    rw [hy,hv]
    ring
  rw [← sub_eq_zero, factor, mul_eq_zero, mul_eq_zero, sub_eq_zero, sub_eq_zero]
  norm_num

end GCDSearchCheck

namespace GCDSearchCheck

/-! One seventh. The last four inputs are interpolation points only.
An inconsistent rank drop is not an available placement. -/
def seventhRows (onlyTies : Bool) : List Column := do
  let p ← List.range 4
  let i ← List.range 4
  let j ← List.range 4
  let k ← [1,4]
  guard (p != i && p != j && i != j && (i < j || k == 4))
  guard (!onlyTies || p == 3 || i == 3 || j == 3)
  pure ([[0,1,7,0],[0,2,7,0],[0,3,7,0],[0,4,7,0],[0,5,7,0]].map (gap p i j k))

def steadyOne (reads : List Column) (u : Column) : Bool :=
  reads.all fun w => !proportional u[0]! w[0]! ||
    (List.range 4).all (fun j => proportional u[j]! w[j]!)

def residual (u v : Triple) : ℤ :=
  let d := minorAt u v
  let norm := u.2.1*v.2.2 - v.2.1*u.2.2
  let axial := u.2.2*v.1 - v.2.2*u.1
  norm*d - axial^2

def tangency (u v : Column) : Bool :=
  let r := fun i : ℕ => residual u[i]! v[i]!
  r 0 > 0 || (List.range 5).all (fun i => r i == 0) ||
    0 < 48*r 1 - 36*r 2 + 16*r 3 - 3*r 4

def steadyPair (reads : List Column) (u v : Column) : Bool :=
  if minorAt u[0]! v[0]! == 0 then
    !proportional u[0]! v[0]! ||
      (List.range 4).all (fun j => minorAt u[j]! v[j]! == 0)
  else
    !couldPlace u[0]! v[0]! (1,7) ||
      tangency u v && (reads.all fun w => detAt u[0]! v[0]! w[0]! != 0 ||
        (List.range 4).all fun j => detAt u[j]! v[j]! w[j]! == 0)

set_option maxRecDepth 10000 in
set_option maxHeartbeats 2000000 in
theorem one_seventh :
    let ties := seventhRows true
    let reads := seventhRows false
    ties.length = 27 ∧ reads.length = 36 ∧
      ties.all (steadyOne reads) = true ∧
      ties.all (fun u => ties.all (steadyPair reads u)) = true := by
  decide +kernel

open Filter Topology

def quartic (a b c d h : ℝ) : ℝ := h * (a + h * (b + h * (c + h * d)))

theorem tangency_to_right (a b c d : ℝ)
    (test : let r := quartic a b c d
            (r 1 = 0 ∧ r 2 = 0 ∧ r 3 = 0 ∧ r 4 = 0) ∨
             0 < 48*r 1 - 36*r 2 + 16*r 3 - 3*r 4) :
    ∀ᶠ h in 𝓝[>] (0:ℝ), 0 ≤ quartic a b c d h := by
  simp only [quartic] at test
  rcases test with ⟨h₁,h₂,h₃,h₄⟩ | pos
  · have ha : a = 0 := by linarith
    have hb : b = 0 := by linarith
    have hc : c = 0 := by linarith
    have hd : d = 0 := by linarith
    simp [quartic,ha,hb,hc,hd]
  · have ha : 0 < a := by linarith
    let f := fun h : ℝ => a + h * (b + h * (c + h * d))
    have hf : Continuous f := by unfold f; fun_prop
    have hp : ∀ᶠ h in 𝓝 (0:ℝ), 0 < f h :=
      hf.continuousAt.eventually (lt_mem_nhds (by simpa [f] using ha : (0:ℝ) < f 0))
    filter_upwards [hp.filter_mono nhdsWithin_le_nhds, self_mem_nhdsWithin] with h posh hpos
    exact mul_nonneg (le_of_lt hpos) posh.le

end GCDSearchCheck

namespace GCDSearchCheck

theorem nearby_sevenths (ε : ℝ) (hε : 0 < ε) :
    ∃ p n : ℕ, p < n ∧ p.Coprime n ∧ 1/7 < (p:ℝ)/n ∧
      (p:ℝ)/n < 1/7 + ε ∧ 1/(n:ℝ) < ε := by
  obtain ⟨k,hk⟩ := exists_nat_gt (1/ε)
  refine ⟨k+1, 7*k+6, by omega, ?_, ?_⟩
  · let g := Nat.gcd (k+1) (7*k+6)
    have h₁ : g ∣ 7*(k+1) := dvd_mul_of_dvd_right (Nat.gcd_dvd_left _ _) _
    have h₂ : g ∣ 7*k+6 := Nat.gcd_dvd_right _ _
    have : g ∣ 1 := by simpa [Nat.mul_add] using Nat.dvd_sub h₁ h₂
    exact Nat.eq_one_of_dvd_one this
  · push_cast
    have pos : 0 < 7*(k:ℝ)+6 := by positivity
    have big : 1 < ε*(7*(k:ℝ)+6) := by
      have := (div_lt_iff₀ hε).mp hk
      nlinarith
    exact ⟨by rw [lt_div_iff₀ pos]; linarith,
      by rw [div_lt_iff₀ pos]; nlinarith, (div_lt_iff₀ pos).mpr big⟩

end GCDSearchCheck
