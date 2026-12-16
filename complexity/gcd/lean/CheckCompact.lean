import GCDCompact

/-! Compare arithmetic counts with the geometric simulator, line by line. -/
open ReasonGCD.Compact

def main (args : List String) : IO Unit := do
  let [arg] := args | throw (IO.userError "expected a cutoff")
  let some n := arg.toNat? | throw (IO.userError "expected a natural number")
  for size in [2:n+1] do
    for p in [1:size] do
      let q := size-p
      if Nat.gcd p q = 1 then
        let a := run p q
        let b := hybrid (min p q) (max p q)
        if a.value != 1 || b.value != 1 then
          throw (IO.userError "incorrect measure")
        IO.println s!"{p} {q} {a.reads} {2*a.places} {b.reads} {2*b.places}"
