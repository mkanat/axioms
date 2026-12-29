import Inference.Four

/-! Finite minimax checks. One bit per sheet, one partition per question.
For a lower bound, the adversary can restrict attention to strict orders. -/

namespace Inference.Four

/-- Bit i records whether sheet i gives the queried answer. -/
def mask (xs : List Nat) (q a : Nat) : Nat :=
  xs.foldr (fun x s => 2*s + if x / 3^q % 3 == a then 1 else 0) 0

def full (xs : List Nat) := 2^xs.length - 1

/-- Count the one bits of a number below 2^2^levels by adding counts in
adjacent blocks of width 1,2,4,... bits. -/
def popcount (levels s : Nat) :=
  (List.range levels).foldl (fun t i =>
    let k := 2^i
    let m := (2^2^levels-1)/(2^k+1)
    (t &&& m) + ((t >>> k) &&& m)) s

def binary (columns : List Nat) : Nat → Nat → Bool
  | 0, s => popcount 9 s ≤ 1
  | k+1, s =>
    if popcount 9 s > 2^(k+1) then false else
    if popcount 9 s ≤ 1 then true else
    columns.any fun col =>
      let l := s &&& col
      let r := s - l
      if l == 0 || r == 0 then false else
      if popcount 9 l ≥ popcount 9 r then binary columns k l && binary columns k r
      else binary columns k r && binary columns k l

set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

/-- For the upper bounds keep every weak order. Split on a question
minimizing the largest remaining branch. Once the budget covers all
nonconstant columns, asking them in any order suffices. -/
abbrev Column := Nat × Nat

def partition (s : Nat) (c : Column) :=
  let l := s &&& c.1
  let e := s &&& c.2
  (l,e,s-l-e)

def worst (s : Nat) (c : Column) :=
  let (l,e,r) := partition s c
  max (popcount 13 l) (max (popcount 13 e) (popcount 13 r))

def greedy (cols : List Column) : Nat → Nat → Bool
  | k, s =>
    let active := cols.filter fun c =>
      let (l,e,r) := partition s c
      l != s && e != s && r != s
    if active.length ≤ k then true else
    match k with
    | 0 => false
    | k+1 =>
      let best := active.foldl (fun b c => if worst s c ≤ worst s b then c else b)
        (active.headD (0,0))
      let (l,e,r) := partition s best
      greedy cols k l && greedy cols k e && greedy cols k r

def columns := (List.range 12).map fun q => (mask weakSheets q 0, mask weakSheets q 1)

def budgets : List (Prior × Nat) :=
  [([],10), ([(abc,1)],7), ([(abc,0)],9), ([(abc,1),(adc,1)],5),
   ([(abc,1),(adc,1),(bad,1)],2),
   ([(abc,0),(bac,0)],8), ([(abc,0),(bac,1)],6), ([(abc,0),(bac,2)],7),
   ([(abc,0),(bad,0)],9), ([(abc,0),(bad,1)],6), ([(abc,0),(bad,2)],7)]

def remaining (known : Prior) : Nat :=
  known.foldl (fun s (q,a) =>
    let (l,e,r) := partition s (columns.getD q (0,0))
    if a == 0 then l else if a == 1 then e else r) (full weakSheets)

theorem guarantees :
    budgets.all (fun (known,k) => greedy columns k (remaining known)) = true := by
  decide +kernel

/-- Use as many distinct ranks as the supplied ties permit. Verify that
each column is constant on ties or has only the two strict outcomes before
applying the binary information bound. -/
def hard (known : Prior) : List Nat :=
  let blocks := 6 - (known.filter fun p => p.2 == 1).length
  collect 12 ((((orders 6).filter fun p => p.1 == blocks).map project).filter
    (accepts known))

def insufficient (known : Prior) (k : Nat) : Bool :=
  let xs := hard known
  let qs := List.range 12
  xs.length ≤ 512 &&
    (qs.all fun q => mask xs q 1 == 0 || mask xs q 1 == full xs) &&
    !(binary (qs.map fun q => mask xs q 0) k (full xs))

theorem strict_count : (hard []).length = 426 := by decide +kernel

theorem optimal :
    budgets.all (fun (known,k) => insufficient known (k-1)) = true := by
  decide +kernel

end Inference.Four
