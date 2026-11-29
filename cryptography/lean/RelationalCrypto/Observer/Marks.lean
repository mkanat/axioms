import Init.Data.List.Sublist

/-! Operations on finite records of an already chosen mark. Repetition traverses a list
and comparison tests a prefix. Interpreting these records as lengths of segments requires
a construction connecting marks to endpoint creations. -/

universe u

namespace RelationalCrypto.Eudoxus

/-- Append the block once for each entry of the supplied record. -/
def copies {P : Type u} (times block : List P) := times.flatMap fun _ => block

/-- Eudoxean equimultiple comparison by prefix on strings of a common mark. -/
def SameMarkRatio {P : Type u} (a b c d : List P) : Prop :=
  ∀ m n : List P, m ≠ [] → n ≠ [] →
    ((copies m a).IsPrefix (copies n b) ↔ (copies m c).IsPrefix (copies n d)) ∧
    ((copies n b).IsPrefix (copies m a) ↔ (copies n d).IsPrefix (copies m c))

/-- Compare the two products of counts by making copies of the strings. A strict
prefix is recognized by testing the forward and reverse prefix relations. -/
def belowRootMarks {P : Type u} [DecidableEq P] (a b p q : List P) : Bool :=
  let left := copies b (copies p p)
  let right := copies a (copies q q)
  left.isPrefixOf right && !right.isPrefixOf left

end RelationalCrypto.Eudoxus
