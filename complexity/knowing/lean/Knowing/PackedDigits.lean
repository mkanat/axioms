import Knowing.TwoTransforms

/-! # Recovering a convolution from the digits of an integer product -/

noncomputable section
namespace Knowing.Routing
open Finset
open scoped Classical

variable {I : Type} {S : Finset I} {d : I → ℕ} {B : ℕ}

def atPlace (B r z : ℕ) := z/B^r%B

theorem low_digits (k : I → ℕ) (r : ℕ) (room : (∑ x ∈ S, d x) < B) :
    (∑ x ∈ S, if k x < r then d x * B^(k x) else 0) < B^r := by
  have pos : 0 < B := Nat.zero_lt_of_lt room
  cases r with
  | zero => simp
  | succ i =>
    rw [pow_succ']
    refine lt_of_le_of_lt ?_ (Nat.mul_lt_mul_of_pos_right room (pow_pos pos i))
    rw [sum_mul]
    refine sum_le_sum fun x _ => ?_
    split
    · exact Nat.mul_le_mul_left _ (Nat.pow_le_pow_right pos (by omega))
    · exact Nat.zero_le _

theorem packed_digit (k : I → ℕ) (r : ℕ) (room : (∑ x ∈ S, d x) < B) :
    atPlace B r (∑ x ∈ S, d x * B^(k x)) =
      ∑ x ∈ S, if k x = r then d x else 0 := by
  have pos : 0 < B := Nat.zero_lt_of_lt room
  let low x := if k x < r then d x * B^(k x) else 0
  let mid x := if k x = r then d x else 0
  let high x := if r < k x then d x * B^(k x - (r+1)) else 0
  have split_sum : (∑ x ∈ S, d x * B^(k x)) = (∑ x ∈ S, low x) +
      B^r*((∑ x ∈ S, mid x) + B * (∑ x ∈ S, high x)) := by
    simp only [mul_sum,← sum_add_distrib]
    refine sum_congr rfl fun x _ => ?_
    rcases lt_trichotomy (k x) r with h | h | h
    · simp [low,mid,high,h,h.ne,not_lt_of_ge h.le]
    · simp [low,mid,high,h,mul_comm]
    · simp only [low,mid,high,h,h.ne',not_lt_of_ge h.le,ite_false,ite_true,zero_add]
      calc
        _ = d x * B^((r+1)+(k x-(r+1))) := by rw [Nat.add_sub_of_le h]
        _ = _ := by rw [pow_add,pow_succ]; ring
  have small : (∑ x ∈ S, mid x) < B := by
    refine lt_of_le_of_lt (sum_le_sum fun i _ => ?_) room
    simp only [mid]
    split <;> omega
  rw [atPlace,split_sum,Nat.add_mul_div_left _ _ (pow_pos pos r),
    Nat.div_eq_of_lt (low_digits k r room),zero_add,Nat.add_mul_mod_self_left,
    Nat.mod_eq_of_lt small]


def packedData (B s L : ℕ) (x : ℕ → ℕ → ℕ) :=
  ∑ a ∈ range s, ∑ j ∈ range L, x a j * B^(a+s*j)

def packedKernel (B s L : ℕ) (y : ℕ → ℕ) :=
  ∑ z ∈ range (2*L-1), y z * B^(s*z)

variable {s L a i p : ℕ}

theorem strided_position (ha : a < s) {b : ℕ} (hb : b < s) (j z r : ℕ) :
    b+s*j+s*z = a+s*r ↔ b = a ∧ j+z = r := by
  rw [add_assoc,← mul_add]
  constructor
  · intro h
    have e := congrArg (· % s) h
    rw [Nat.add_mul_mod_self_left,Nat.add_mul_mod_self_left,
      Nat.mod_eq_of_lt ha,Nat.mod_eq_of_lt hb] at e
    subst b
    exact ⟨rfl,Nat.eq_of_mul_eq_mul_left (Nat.zero_lt_of_lt ha) (Nat.add_left_cancel h)⟩
  · rintro ⟨rfl,rfl⟩
    rfl

theorem packed_convolution (x : ℕ → ℕ → ℕ) (y : ℕ → ℕ) (ha : a < s) (hi : i < L)
    (bound_x : ∀ a < s, ∀ j < L, x a j < p) (bound_y : ∀ z < 2*L-1, y z < p)
    (room : s*L*(2*L-1)*(p*p) < B) :
    atPlace B (a+s*(L-1+i)) (packedData B s L x * packedKernel B s L y) =
      ∑ j ∈ range L, x a j * y (L-1+i-j) := by
  let cells := (range s ×ˢ range L) ×ˢ range (2*L-1)
  let digits (u : (ℕ × ℕ) × ℕ) := x u.1.1 u.1.2 * y u.2
  let place (u : (ℕ × ℕ) × ℕ) := u.1.1+s*u.1.2+s*u.2
  have small : (∑ u ∈ cells, digits u) < B := by
    have h : (∑ u ∈ cells, digits u) ≤ ∑ _u ∈ cells, p*p := by
      refine sum_le_sum fun ⟨⟨b,j⟩,z⟩ hu => ?_
      simp only [cells,mem_product,mem_range] at hu
      exact Nat.mul_le_mul (bound_x b hu.1.1 j hu.1.2).le (bound_y z hu.2).le
    simp only [sum_const,cells,card_product,card_range,smul_eq_mul] at h
    exact h.trans_lt room
  have product : packedData B s L x * packedKernel B s L y =
      ∑ u ∈ cells, digits u * B^(place u) := by
    simp only [packedData,packedKernel,cells,sum_product,sum_mul,digits,place]
    simp only [mul_sum]
    refine sum_congr rfl fun b _ => sum_congr rfl fun j _ => sum_congr rfl fun z _ => ?_
    rw [pow_add B (b+s*j)]
    ring
  rw [product,packed_digit place _ small]
  simp only [cells,sum_product,place,digits]
  rw [sum_eq_single_of_mem a (mem_range.mpr ha)]
  · refine sum_congr rfl fun j hj => ?_
    have jl := mem_range.mp hj
    rw [sum_eq_single_of_mem (L-1+i-j) (mem_range.mpr (by omega))]
    · rw [ite_eq_left ((strided_position ha ha _ _ _).mpr ⟨rfl,by omega⟩)]
    · intro z _ hz
      rw [ite_eq_right (fun h => hz (by have := ((strided_position ha ha _ _ _).mp h).2; omega))]
  · intro b hb hba
    refine sum_eq_zero fun j _ => sum_eq_zero fun z _ => ?_
    rw [ite_eq_right (fun h => hba ((strided_position ha (mem_range.mp hb) _ _ _).mp h).1)]


theorem read_mod_product {R z r : ℕ} (enough : B^(r+1) ∣ R) :
    atPlace B r (z%R) = atPlace B r z := by
  rw [pow_succ] at enough
  rw [atPlace,← Nat.mod_mul_right_div_self,Nat.mod_mod_of_dvd _ enough,
    Nat.mod_mul_right_div_self,atPlace]

variable {K : Type} [Field K] {τ : K}

def packWave (B s L : ℕ) (repr : K → ℕ) (τ : K) (x : ℕ → ℕ → K) :=
  packedData B s L fun a j => repr (x a j * τ^(j*j))

def waveMultiplier (B s L : ℕ) (repr : K → ℕ) (τ : K) :=
  packedKernel B s L fun z => repr ((τ^((Nat.dist z (L-1))^2))⁻¹)

theorem packed_transform {R : ℕ} (repr : K → ℕ)
    (recover : ∀ x, (repr x : K) = x) (small : ∀ x, repr x < p)
    (x : ℕ → ℕ → K) (nonzero : τ ≠ 0) (ha : a < s) (hi : i < L)
    (room : s*L*(2*L-1)*(p*p) < B) (enough : B^(3*(s*L)) ∣ R) :
    τ^(i*i) * (atPlace B (a+s*(L-1+i))
      (packWave B s L repr τ x * waveMultiplier B s L repr τ % R) : K) =
        ∑ j ∈ range L, (τ^2)^(i*j)*x a j := by
  have index : a+s*(L-1+i)+1 ≤ 3*(s*L) := by
    have h := Nat.mul_le_mul_left s (show L-1+i+1 ≤ 3*L by omega)
    rw [mul_add,mul_one,mul_left_comm] at h
    omega
  rw [read_mod_product ((pow_dvd_pow B index).trans enough),packWave,waveMultiplier,
    packed_convolution _ _ ha hi (fun _ _ _ _ => small _) (fun _ _ => small _) room,
    ← chirp_row nonzero (x a),Nat.cast_sum]
  congr 1
  refine sum_congr rfl fun j hj => ?_
  have jl := mem_range.mp hj
  have eq : Nat.dist (L-1+i-j) (L-1) = Nat.dist i j := by
    unfold Nat.dist
    omega
  rw [eq,Nat.cast_mul,recover,recover]

end Knowing.Routing
