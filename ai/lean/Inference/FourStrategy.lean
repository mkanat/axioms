import Inference.Four

/-! Finite minimax checks. One bit per sheet, one partition per question.
For a lower bound, the adversary can restrict attention to strict orders. -/

namespace Inference.Four

/-- Keep a single representative code per answer sheet. -/
def collect : Nat → List Nat → List Nat
  | _, [] => []
  | 0, x :: _ => [x]
  | n+1, xs =>
    let group := fun i => collect n (xs.filter fun x => x / 3^n % 3 == i)
    group 0 ++ group 1 ++ group 2

def strictSheets := collect 12 (((orders 6).filter fun p => p.1 == 6).map project)

/-- Bit i records whether sheet i gives the queried answer. -/
def mask (xs : List Nat) (q a : Nat) : Nat :=
  xs.foldr (fun x s => 2*s + if x / 3^q % 3 == a then 1 else 0) 0

def full (xs : List Nat) := 2^xs.length - 1

/-- Add counts in adjacent blocks of width 1,2,4,...,256 bits. -/
def population (s : Nat) :=
  [1,2,4,8,16,32,64,128,256].foldl (fun t k =>
    let m := (2^512-1)/(2^k+1)
    (t &&& m) + ((t >>> k) &&& m)) s

def binary (columns : List Nat) : Nat → Nat → Bool
  | 0, s => population s ≤ 1
  | k+1, s =>
    if population s > 2^(k+1) then false else
    if population s ≤ 1 then true else
    columns.any fun col =>
      let l := s &&& col
      let r := s - l
      if l == 0 || r == 0 then false else
      if population l ≥ population r then binary columns k l && binary columns k r
      else binary columns k r && binary columns k l

set_option maxRecDepth 100000
set_option maxHeartbeats 8000000

theorem nine_insufficient :
    strictSheets.length = 426 ∧
    binary ((List.range 12).map fun q => mask strictSheets q 0) 9 (full strictSheets) = false := by
  decide +kernel

/-- For the upper bounds keep every weak order. Split on a question
minimizing the largest remaining branch. Once the budget covers all
nonconstant columns, asking them in any order suffices. -/
abbrev Column := Nat × Nat

def partition (s : Nat) (c : Column) :=
  let l := s &&& c.1
  let e := s &&& c.2
  (l,e,s-l-e)

def weight (s : Nat) :=
  [1,2,4,8,16,32,64,128,256,512,1024,2048,4096].foldl (fun t k =>
    let m := (2^8192-1)/(2^k+1)
    (t &&& m) + ((t >>> k) &&& m)) s

def worst (s : Nat) (c : Column) :=
  let (l,e,r) := partition s c
  max (weight l) (max (weight e) (weight r))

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

def weakSheets := (orders 6).map project

def columns := (List.range 12).map fun q => (mask weakSheets q 0, mask weakSheets q 1)

/-- Question indices count from the low digit in `code`. -/
def abc := 1
def adc := 0
def bac := 11
def bad := 10

abbrev Prior := List (Nat × Nat)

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
    fun x => known.all fun (q,a) => x / 3^q % 3 == a)

def insufficient (known : Prior) (k : Nat) : Bool :=
  let xs := hard known
  let qs := List.range 12
  xs.length ≤ 512 &&
    (qs.all fun q => mask xs q 1 == 0 || mask xs q 1 == full xs) &&
    !(binary (qs.map fun q => mask xs q 0) k (full xs))

theorem optimal :
    budgets.tail.all (fun (known,k) => insufficient known (k-1)) = true := by
  decide +kernel

end Inference.Four
