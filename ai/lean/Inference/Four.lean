import Std

/-! Four Entities. Enumerate weak orders by adjoining a length in an
existing tie block or in one of the gaps. Project to twelve ternary digits.
The last two digits are AB vs BC and AD vs CD in that order. -/

namespace Inference.Four

def orders : Nat → List (Nat × List Nat)
  | 0 => [(0, [])]
  | n+1 => (orders n).flatMap fun (k,xs) =>
    ((List.range k).map fun i => (k, i :: xs)) ++
    ((List.range (k+1)).map fun i => (k+1, i :: xs.map fun a => if i ≤ a then a+1 else a))

def digit (x y : Nat) := if x < y then 0 else if y < x then 2 else 1

def code (ab ac ad bc bd cd : Nat) : Nat :=
  [digit ab ac, digit ab ad, digit ac ad, digit ab bd, digit bc bd,
   digit ac bc, digit ac cd, digit bc cd, digit ad bd, digit bd cd,
   digit ab bc, digit ad cd].foldl (fun n d => n * 3 + d) 0

def project : Nat × List Nat → Nat
  | (_, [ab,ac,ad,bc,bd,cd]) => code ab ac ad bc bd cd
  | _ => 0

theorem ambiguity :
    code 2 0 2 2 1 2 = code 2 0 2 2 0 2 ∧
    code 2 0 2 2 0 2 = code 2 1 2 2 0 2 ∧
    [digit 0 1, digit 0 0, digit 1 0] = [0,1,2] := by decide

/-- Partition by successive base-three digits, counting each nonempty
leaf once irrespective of how many total orderings reach it. -/
def distinct : Nat → List Nat → Nat
  | _, [] => 0
  | 0, _ => 1
  | n+1, xs =>
    let branch := fun i => distinct n ((xs.filter fun x => x % 3 == i).map (· / 3))
    branch 0 + branch 1 + branch 2

def count (p : Nat → Bool) : Nat :=
  distinct 12 (((orders 6).map project).filter p)

set_option maxRecDepth 100000
set_option maxHeartbeats 4000000

theorem order_count : (orders 6).length = 4683 := by decide +kernel

theorem valid : count (fun _ => true) = 3147 := by decide +kernel

theorem tie : count (fun n => n / 3 % 3 == 1) = 453 := by decide +kernel

theorem strict : count (fun n => n / 3 % 3 == 0) = 1347 := by decide +kernel

theorem two_ties : count (fun n => n % 9 == 4) = 59 := by decide +kernel

end Inference.Four
