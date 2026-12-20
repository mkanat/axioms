import ReasonSpace.Consequences.Geometry.Cross
import Mathlib.NumberTheory.Real.Irrational
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! The list comparison in squaring.md and the experiment in square_test.md.
The Lists section uses ReasonSpace to construct actual finite descriptions,
check Participation and apply the geometric result. The theorem three_four_five
starts with the clock and midpoint decisions in the paper. -/

set_option autoImplicit false
noncomputable section
namespace AtThePresent
open scoped RealInnerProductSpace

variable {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]

/-- Take T as origin. Unfilled slots have position zero. -/
def listPoint (u v : V) (q p K : ℝ) : V := K⁻¹ • (q • u + p • v)

lemma pythagoras {u v : V} (perp : ⟪u, v⟫ = 0) (q p K : ℝ) :
    ‖listPoint u v q p K‖^2 = (q^2 * ‖u‖^2 + p^2 * ‖v‖^2) / K^2 := by
  unfold listPoint
  rw [norm_smul, mul_pow, Real.norm_eq_abs, sq_abs, norm_add_sq_real,
    real_inner_smul_left, real_inner_smul_right, perp]
  simp only [norm_smul, mul_pow, Real.norm_eq_abs, sq_abs, inv_pow]
  ring

theorem swap {u v : V} (perp : ⟪u, v⟫ = 0) (q p K : ℝ) :
    ‖listPoint u v (q+1) (p-1) K‖^2 - ‖listPoint u v (q-1) (p+1) K‖^2 =
      (q * (2*‖u‖)^2 - p * (2*‖v‖)^2) / K^2 := by
  rw [pythagoras perp, pythagoras perp]
  ring

theorem comparison {u v : V} (perp : ⟪u, v⟫ = 0) {K : ℝ} (hK : 0 < K) (q p : ℝ) :
    ‖listPoint u v (q-1) (p+1) K‖ ≤ ‖listPoint u v (q+1) (p-1) K‖ ↔
    p * (2*‖v‖)^2 ≤ q * (2*‖u‖)^2 := by
  rw [← sq_le_sq₀ (norm_nonneg _) (norm_nonneg _), ← sub_nonneg, swap perp,
    le_div_iff₀ (by positivity), zero_mul, sub_nonneg]

theorem tie {u v : V} (perp : ⟪u, v⟫ = 0) {K : ℝ} (hK : 0 < K) (q p : ℝ) :
    ‖listPoint u v (q-1) (p+1) K‖ = ‖listPoint u v (q+1) (p-1) K‖ ↔
    q * (2*‖u‖)^2 = p * (2*‖v‖)^2 := by
  rw [eq_comm, ← pow_left_inj₀ (norm_nonneg _) (norm_nonneg _) two_ne_zero,
    ← sub_eq_zero, swap perp, div_eq_zero_iff, or_iff_left (by positivity), sub_eq_zero]

theorem share {q p h r : ℝ} (hq : 0 < q) (hp : 0 < p) (hh : 0 < h)
    (balance : q*h^2 = p*r^2) :
    p / q = h^2 / r^2 ∧ p / (p+q) = h^2 / (h^2+r^2) := by
  have hr : 0 < r^2 := pos_of_mul_pos_right (balance ▸ (show 0 < q*h^2 by positivity)) hp.le
  constructor
  · rw [div_eq_div_iff hq.ne' hr.ne']
    linarith
  · rw [div_eq_div_iff (by positivity) (by positivity)]
    linarith

/-- The same fraction uniquely minimizes squared distance from T on the
full segment. The point need not have a finite Collection description. -/
theorem nearest {u v : V} (perp : ⟪u, v⟫ = 0) (hu : u ≠ 0) (s : ℝ) :
    let t := ‖u‖^2 / (‖u‖^2 + ‖v‖^2)
    ‖listPoint u v (1-s) s 1‖^2 - ‖listPoint u v (1-t) t 1‖^2 =
      (‖u‖^2 + ‖v‖^2) * (s-t)^2 := by
  dsimp only
  have pos : 0 < ‖u‖^2 + ‖v‖^2 := by positivity
  rw [pythagoras perp, pythagoras perp]
  field_simp
  ring

/-- Take the top left corner for origin and let u, v be the two edges.
With q top midpoints, p right midpoints, and padding at the center, the
mean is the center plus (p v - q u)/(2K). Its vote on the opposite
corners has exactly the same sign as the comparison at T. -/
theorem corners {u v : V} (perp : ⟪u, v⟫ = 0) (q p K : ℝ) :
    let x := (1/2:ℝ) • (u+v) + (2*K)⁻¹ • (p • v - q • u)
    ‖x - (u+v)‖^2 - ‖x‖^2 = (q * ‖u‖^2 - p * ‖v‖^2) / K := by
  dsimp only
  rw [norm_sub_sq_real]
  have flip : ⟪v, u⟫ = 0 := by rw [real_inner_comm, perp]
  simp only [inner_add_left, real_inner_smul_left, inner_sub_left, inner_add_right,
    real_inner_self_eq_norm_sq, norm_add_sq_real, perp, flip, mul_inv_rev]
  ring

section Lists

open ReasonSpace ReasonSpace.Paper

variable {I : Type*}

/-- After expanding H into P,T and Z into A,W, the list contains
q copies of P, p copies each of A,W and only T elsewhere. -/
def leaves (t u a w : I) (q p k : ℕ) : List I :=
  List.replicate q u ++ List.replicate p a ++ List.replicate p w ++
    List.replicate (2^(k+1) - (q+p+p)) t

lemma size (t u a w : I) {q p k : ℕ} (fit : q+p ≤ 2^k) :
    (leaves t u a w q p k).length = 2^(k+1) := by
  simp only [leaves, List.length_append, List.length_replicate, pow_succ]
  omega

def entries (t u a w : I) {q p k : ℕ} (fit : q+p ≤ 2^k) : W I :=
  weights (balanced _ _ (size t u a w fit))

lemma counts (t u a w : I) {q p k : ℕ} (fit : q+p ≤ 2^k) :
    (2:ℝ)^(k+1) • entries t u a w fit =
      (q:ℝ) • atom u + (p:ℝ) • atom a + (p:ℝ) • atom w +
      ((2:ℝ)^(k+1) - (q+p+p : ℝ)) • atom t := by
  classical
  have bound : q+(p+p) ≤ 2^(k+1) := by rw [pow_succ]; omega
  funext i
  rw [Pi.smul_apply, smul_eq_mul, entries, ← balanced_count]
  simp [leaves, List.count_replicate, Nat.cast_sub bound, mul_ite, add_assoc]

variable [Fintype I] {t u a w b : I} {q p k : ℕ}

/-- The question really is a permissible Similarity question. Use the
unshifted natural numbers q,p for one less than the two trial counts. -/
theorem legal (tu : t ≠ u) (ta : t ≠ a) (ua : u ≠ a) (uw : u ≠ w) (aw : a ≠ w)
    (fit : q+p+2 ≤ 2^k) :
    Ask (atom t)
      (entries t u a w (show (q+2)+p ≤ 2^k by omega))
      (entries t u a w (show q+(p+2) ≤ 2^k by omega)) := by
  classical
  have first : (q+2)+p ≤ 2^k := by omega
  have second : q+(p+2) ≤ 2^k := by omega
  have x := congrFun (counts t u a w first) u
  have y := congrFun (counts t u a w second) a
  have z := congrFun (counts t u a w first) a
  simp [ua.symm, uw.symm, tu] at x
  simp [ua, aw.symm, ta] at y z
  have xp : 0 < entries t u a w first u :=
    pos_of_mul_pos_right (x.symm ▸ (show (0:ℝ) < q+2 by positivity)) (by positivity)
  have yp : 0 < entries t u a w second a :=
    pos_of_mul_pos_right (y.symm ▸ (show (0:ℝ) < p+2 by positivity)) (by positivity)
  refine ⟨atom_valid _, valid_weights _, valid_weights _, apart _ tu xp, apart _ ta yp,
    ?_, ⟨t,u,a,pos_atom t,xp,yp,tu,ta,ua⟩⟩
  intro eq
  rw [eq] at z
  linarith

variable {s : Laws I} {x : I → V}

theorem offset (h : RepresentsAll x s) (reflect : s.M (atom b) (atom t) (atom w))
    (fit : q+p ≤ 2^k) (u a : I) :
    mark x (entries t u a w fit) - x t =
    listPoint (x u - x t) (x a - x b) q p (2^(k+1)) := by
  have r := h.mid_of reflect
  rw [mark_atom, mark_atom, mark_atom, ReasonSpace.extend_iff] at r
  have c := congrArg (mark x) (counts t u a w fit)
  simp only [mark_eq_linearCombination, map_smul, map_add] at c
  simp only [← mark_eq_linearCombination, mark_atom] at c
  have nz : (2:ℝ)^(k+1) ≠ 0 := by positivity
  apply smul_right_injective V nz
  dsimp only
  rw [smul_sub, c, r, listPoint, smul_smul, mul_inv_cancel₀ nz, one_smul]
  module

/-- The tie theorem from actual finite descriptions, the two decisions
placing the reflection, and a perpendicular drawing of the clock and bodies. -/
theorem counts_at_tie (h : RepresentsAll x s) (reflect : s.M (atom b) (atom t) (atom w))
    (perp : ⟪x u - x t, x a - x b⟫ = 0)
    (tu : t ≠ u) (ta : t ≠ a) (ua : u ≠ a) (uw : u ≠ w) (aw : a ≠ w)
    (fit : q+p+2 ≤ 2^k) :
    s.tie (atom t)
      (entries t u a w (show (q+2)+p ≤ 2^k by omega))
      (entries t u a w (show q+(p+2) ≤ 2^k by omega)) ↔
    ((q:ℝ)+1) * dist (x u) (x t)^2 = ((p:ℝ)+1) * dist (x a) (x b)^2 := by
  rw [h.tie (legal tu ta ua uw aw fit), mark_atom, dist_comm, dist_comm (x t),
    dist_eq_norm, dist_eq_norm, offset h reflect, offset h reflect,
    dist_eq_norm, dist_eq_norm, eq_comm]
  have j := tie perp (show (0:ℝ) < 2^(k+1) by positivity) (q+1) (p+1)
  rw [add_sub_cancel_right, add_sub_cancel_right, add_assoc, add_assoc] at j
  norm_num at j ⊢
  rw [j]
  constructor <;> intro e <;> linarith

/-- The clock relation M(P,(T,D),(D,E)) puts the last step along DE,
half as long. The two bodies each tie D and E, as in §9 of the paper. -/
theorem clock_perp {d e : I} (h : RepresentsAll x s)
    (gap : s.M (atom u) (two t d) (two d e))
    (ha : s.tie (atom a) (atom d) (atom e))
    (hb : s.tie (atom b) (atom d) (atom e)) :
    ⟪x u - x t, x a - x b⟫ = 0 := by
  have c := h.mid_of gap
  simp only [two, mark_pair, mark_atom, midpoint_eq_smul_add, invOf_eq_inv] at c
  have axis : x u - x t = (1/2:ℝ) • (x d - x e) := by
    calc
      _ = (1/2:ℝ) • (x d - x e) + (2:ℝ) •
          ((2:ℝ)⁻¹ • (x u + (2:ℝ)⁻¹ • (x d + x e)) - (2:ℝ)⁻¹ • (x t + x d)) := by module
      _ = _ := by rw [c, sub_self, smul_zero, add_zero]
  have ea := congrArg (fun y : ℝ => y^2) (h.tie_of ha)
  have eb := congrArg (fun y : ℝ => y^2) (h.tie_of hb)
  simp only [mark_atom, dist_eq_norm, norm_sub_sq_real] at ea eb
  rw [axis, real_inner_smul_left, real_inner_comm, inner_sub_left,
    inner_sub_right, inner_sub_right]
  linarith

/-- The numerical example as a statement solely about the paper's
decisions and its lengths. The labels u,t are P,T in the note. -/
theorem three_four_five {d e : I} (s : Laws I)
    (gap : s.M (atom u) (two t d) (two d e))
    (ha : s.tie (atom a) (atom d) (atom e))
    (hb : s.tie (atom b) (atom d) (atom e))
    (reflect : s.M (atom b) (atom t) (atom w))
    (tu : t ≠ u) (ta : t ≠ a) (ua : u ≠ a) (uw : u ≠ w) (aw : a ≠ w) :
    s.tie (atom t)
      (entries t u a w (show 5+0 ≤ 2^3 by decide))
      (entries t u a w (show 3+2 ≤ 2^3 by decide)) ↔
    s.length a b = 2 * s.length u t := by
  have ht := s.model.represents
  have test := counts_at_tie (q := 3) (p := 0) (k := 3) ht reflect
    (clock_perp ht gap ha hb) tu ta ua uw aw (by decide)
  rw [test]
  unfold Laws.length Laws.point
  norm_num
  rw [← pow_left_inj₀ dist_nonneg (mul_nonneg (by norm_num) dist_nonneg) two_ne_zero,
    mul_pow]
  constructor <;> intro h <;> linarith

end Lists

/-- Four signed readings give two ratios. The first two are opposite
placements. The third is on the diagonal and the fourth at twice the
initial distance. -/
def ratios (a b c d : ℝ) : ℝ × ℝ :=
  let z := (a+b)/2
  ((a-z)/(d-z), (c-z)/(a-z))

theorem background {g u w : ℝ} (hg : g ≠ 0) (hu : u ≠ 0) (hw : w ≠ 0)
    (b v : ℝ) :
    ratios (b+g*u) (b-g*u) (b+g*v) (b+g*w) = (u/w, v/u) := by
  unfold ratios
  rw [show (b+g*u+(b-g*u))/2 = b by ring]
  dsimp
  simp only [add_sub_cancel_left, Prod.mk.injEq]
  constructor <;> field_simp

/-- x is the square of the side, y the square of the clock gap.
Setting y = 0 covers the exact inverse-square law. -/
theorem smooth {x y : ℝ} (hx : 0 < x) (hy : 0 ≤ y) :
    let P := (4*x+y) / (x+y)
    let Q := (x+y) / (Real.sqrt 2 * (2*x+y))
    Real.sqrt 2 * Q * (P+2) = 3 := by
  dsimp only
  field_simp
  ring

/-- For the equal-share Rule a,b,c are the positive integer denominators
at the side, diagonal and double side, respectively. -/
theorem finite {a b c : ℕ} (ha : 0 < a) (hb : 0 < b) (hc : 0 < c) :
    let P := (c : ℝ) / (2*a)
    let Q := (a : ℝ) / b
    Real.sqrt 2 * Q * (P+2) ≠ 3 := by
  dsimp only
  intro h
  have sum : (0:ℝ) < c+4*a := by positivity
  apply irrational_sqrt_two.ne_rational (6*b) (c+4*a)
  push_cast
  rw [eq_div_iff sum.ne']
  field_simp at h
  linarith

def d (n : ℕ) : ℕ := n * (1+n^2)

/-- A finite-width test. When R exceeds one gap, the double-side count
k is at least 2n-1, with diagonal count m between n and k. If 1 < P < 2,
the only possibilities for Q are 1 and 1/3. -/
theorem middle_band {n m k : ℕ} (hn : 2 ≤ n) (hm : n ≤ m) (hk : m ≤ k)
    (hd : 2*n ≤ k+1) (hi : d k < 4*d n) :
    n = 2 ∧ k = 3 ∧ (m = 2 ∨ m = 3) := by
  have small : n < 3 := by
    by_contra! h
    obtain ⟨l, hl⟩ := Nat.exists_eq_add_of_le h
    obtain ⟨j, hj⟩ := Nat.exists_eq_add_of_le (show 5+2*l ≤ k by omega)
    rw [hl, hj] at hi
    unfold d at hi
    have diff : (5 + 2*l + j) * (1 + (5 + 2*l + j)^2) =
        4 * ((3+l) * (1 + (3+l)^2)) +
        (10 + 40*l + 24*l^2 + 4*l^3 + j*(76 + 60*l + 12*l^2 + 15*j + 6*l*j + j^2)) := by
      ring
    rw [diff] at hi
    omega
  have en : n = 2 := by omega
  rw [en] at hi
  norm_num [d] at hi
  have ek : k < 4 := by
    by_contra! h
    have hsq : 16 ≤ k^2 := by nlinarith
    nlinarith
  omega

end AtThePresent
