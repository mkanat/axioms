import ReasonProblem.Numerals

/-! Arithmetic with two formal roles. The roles have to be filled by
distinct individuals in the current universe before any expression is used. -/
namespace ReasonProblem.Current
open ReasonSpace ReasonSpace.Paper Numerals

abbrev Count := {t : Term Bool // Numeral false true t}

def zero : Count := ⟨.point true, .base⟩
def next (x : Count) : Count := ⟨wrap false x.val, .more x.property⟩
def plus (x y : Count) : Count := ⟨_,addition x.property y.property⟩
def times (x y : Count) : Count := ⟨_,multiplication x.property y.property⟩

def encode : ℕ → Count
  | 0 => zero
  | n+1 => next (encode n)

theorem decode (n : ℕ) : number (encode n).val = n := by
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg Nat.succ ih

def standard : Count ≃ ℕ where
  toFun := fun x => number x.val
  invFun := encode
  left_inv := fun x => Subtype.ext ((same_number (encode _).property x.property).mp (decode _))
  right_inv := decode

theorem standard_next (x : Count) : standard (next x) = Nat.succ (standard x) := rfl
theorem standard_plus (x y : Count) : standard (plus x y) = standard x + standard y :=
  number_add x.property y.val
theorem standard_times (x y : Count) : standard (times x y) = standard x * standard y :=
  number_mul x.property y.property

variable {I : Type} (a b : I)

def useAt (x : Count) : Term I :=
  x.val.eval Term.joint (fun i => Term.point (if i then b else a))

theorem placed (x : Count) :
    Numeral a b (useAt a b x) ∧ number (useAt a b x) = standard x := by
  obtain ⟨x,h⟩ := x
  change Numeral a b (x.eval Term.joint _) ∧ number (x.eval Term.joint _) = number x
  induction h with
  | base => exact ⟨.base,rfl⟩
  | more _ ih => exact ⟨.more ih.1,congrArg Nat.succ ih.2⟩

theorem present (ab : a ≠ b) (x : Count) : Formed (weights (useAt a b x)) :=
  legal ab (placed a b x).1

theorem exact_names (ab : a ≠ b) (x y : Count) :
    weights (useAt a b x) = weights (useAt a b y) ↔ x = y := by
  obtain ⟨hx,ex⟩ := placed a b x
  obtain ⟨hy,ey⟩ := placed a b y
  rw [unique ab hx hy,← same_number hx hy,ex,ey,standard.injective.eq_iff]

end ReasonProblem.Current
