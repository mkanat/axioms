module

public import PaperLib.Computability.Complexity.PvsNP
import all PaperLib.Computability.Complexity.PvsNP

/-!
# Reuse the total decoder in PaperLib's proof for binary languages

This file is the only use of private names in the pinned upstream module.
A total reading can repair a malformed tape. We will re-encode and compare
with the entire input before accepting either answer.
-/

open Computability PaperLib.Computability.Complexity

namespace Knowing.Tape

public def candidate (s : List Bool) : ThreeSATInstance := decodeBoolListToThreeSAT s

public theorem read_write (f : ThreeSATInstance) :
    candidate (encodeThreeSAT f) = f := decodeBoolListToThreeSAT_encodeThreeSAT f

@[expose] public section

def count (s : List Bool) := (falseBefore s s.length - 1) / 6

def token (s : List Bool) (j off : ℕ) := nthUnaryToken s (6 * j + off)

def cleanLit (s : List Bool) (j off : ℕ) : List Bool :=
  let v := token s j off
  encodeUnaryNat (if decide (v < nthUnaryToken s 0) then v else 0) ++
    encodeUnaryNat (cond (decide (token s j (off + 1) = 1)) 1 0)

def clean (s : List Bool) : List Bool :=
  if decide (nthUnaryToken s 0 = 0) then [false] else
    encodeUnaryNat (nthUnaryToken s 0) ++ (List.range (count s)).flatMap
      fun j => cleanLit s j 1 ++ cleanLit s j 3 ++ cleanLit s j 5

end

public theorem write_read (s : List Bool) : encodeThreeSAT (candidate s) = clean s := by
  unfold candidate clean
  by_cases h : nthUnaryToken s 0 = 0
  · rw [decodeBoolListToThreeSAT_of_zero h, ite_eq_left (decide_eq_true h)]
    rfl
  · rw [decodeBoolListToThreeSAT_of_ne_zero h, ite_eq_right (by simp [h])]
    simp only [encodeThreeSAT_def, decodeBoolListToThreeSATNonzero, List.flatMap_map,
      decodeVar_val, cleanLit, count, token, Nat.add_assoc, List.append_assoc]
    rfl

end Knowing.Tape
