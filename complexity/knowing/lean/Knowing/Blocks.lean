import FormalConjecturesForMathlib.Computability.BitstringEncoding

/-!
# Formal Conjectures input blocks

Read a raw word, or a pair of raw words, inside the canonical binary encoding.
The left component of a pair is delimited twice. Its first bit in each
six-bit block is true, and the separator is false.
-/

open BitstringEncoding
namespace Knowing.Blocks

abbrev Word := List Bool

def single (b : Bool) : Word := [true, b, false]
def double (b : Bool) : Word := [true, true, true, b, true, false]

theorem pack (x : Word) : bitEncode x = x.flatMap single := by
  induction x with
  | nil => rfl
  | cons b x ih =>
    change true :: b :: false :: bitEncode x = _
    rw [ih, List.flatMap_cons]
    rfl

theorem pack_left (x : Word) : delimit (bitEncode x) = x.flatMap double ++ [false] := by
  induction x with
  | nil => rfl
  | cons b x ih =>
    change true :: true :: true :: b :: true :: false :: delimit (bitEncode x) = _
    rw [ih, List.flatMap_cons]
    rfl

theorem pack_pair (x y : Word) :
    bitEncode (x, y) = x.flatMap double ++ [false] ++ y.flatMap single := by
  change delimit (bitEncode x) ++ bitEncode y = _
  rw [pack_left, pack y]

theorem by_index (x : Word) : (List.range x.length).map (fun i => x.getD i false) = x := by
  induction x with
  | nil => rfl
  | cons b x ih =>
    rw [List.length_cons, List.range_succ_eq_map, List.map_cons, List.map_map]
    exact congrArg (List.cons b) ih

theorem single_payload (x : Word) (i : ℕ) :
    (bitEncode x).getD (3 * i + 1) false = x.getD i false := by
  induction x generalizing i with
  | nil => simp [pack]
  | cons b x ih =>
    change (true :: b :: false :: bitEncode x).getD _ _ = _
    cases i with
    | zero => rfl
    | succ i =>
      rw [show 3 * (i + 1) + 1 = 3 * i + 1 + 3 by omega]
      exact ih i

theorem double_payload (x y : Word) {i : ℕ} (hi : i < x.length) :
    (bitEncode (x, y)).getD (6 * i) false = true ∧
    (bitEncode (x, y)).getD (6 * i + 3) false = x.getD i false := by
  induction x generalizing i with
  | nil => simp at hi
  | cons b x ih =>
    change (true :: true :: true :: b :: true :: false :: bitEncode (x, y)).getD _ _ = _ ∧
      (true :: true :: true :: b :: true :: false :: bitEncode (x, y)).getD _ _ = _
    cases i with
    | zero => exact ⟨rfl, rfl⟩
    | succ i =>
      rw [show 6 * (i + 1) = 6 * i + 6 by omega, show 6 * i + 6 + 3 = 6 * i + 3 + 6 by omega]
      exact ih (Nat.lt_of_succ_lt_succ hi)

theorem separator (x y : Word) :
    (bitEncode (x, y)).getD (6 * x.length) false = false := by
  induction x with
  | nil => rfl
  | cons b x ih =>
    rw [List.length_cons, Nat.mul_succ]
    exact ih

theorem right_payload (x y : Word) (i : ℕ) :
    (bitEncode (x, y)).getD (6 * x.length + 2 + 3 * i) false = y.getD i false := by
  induction x with
  | nil =>
    rw [show 6 * ([] : Word).length + 2 + 3 * i = 3 * i + 1 + 1 by simp; omega]
    exact single_payload y i
  | cons b x ih =>
    rw [List.length_cons, show 6 * (x.length + 1) + 2 + 3 * i =
      6 * x.length + 2 + 3 * i + 6 by omega]
    exact ih

def unpack (s : Word) : Word :=
  (List.range (s.length / 3)).map fun i => s.getD (3 * i + 1) false

theorem unpack_pack (x : Word) : unpack (bitEncode x) = x := by
  unfold unpack
  rw [length_bitEncode_bitstring, Nat.mul_div_cancel_left _ (by decide : 0 < 3)]
  simp_rw [single_payload]
  exact by_index x

end Knowing.Blocks
