import ReasonProblem.Reading.Check

/-! A single two-mark inscription. One mark announces a join of the
last two entries. The other introduces a literal mark. -/
namespace ReasonProblem.Reading
open ReasonSpace Term Written Script
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

def post : Tree → List Bool → List Bool
  | .point i,tail => false :: i :: tail
  | .joint l r,tail => post l (post r (true :: tail))

def scan : List Bool → List Tree → Option (List Tree)
  | [],stack => some stack
  | false :: [],_ => none
  | false :: i :: rest,stack => scan rest (point i :: stack)
  | true :: _,[] | true :: _,[_] => none
  | true :: rest,r :: l :: stack => scan rest (joint l r :: stack)

theorem read_post (tree : Tree) (tail : List Bool) (stack : List Tree) :
    scan (post tree tail) stack = scan tail (tree :: stack) := by
  induction tree generalizing tail stack with
  | point => rfl
  | joint l r a b => rw [post,a,b]; rfl

def pack (t : Tree) := post t []
def unpack (xs : List Bool) : Option Tree :=
  match scan xs [] with
  | some [t] => some t
  | _ => none

theorem unpack_pack (t : Tree) : unpack (pack t) = some t := by
  unfold unpack pack
  rw [read_post]
  rfl

theorem injective {x y : Tree} (h : pack x = pack y) : x = y :=
  Option.some.inj ((unpack_pack _).symm.trans
    ((congrArg unpack h).trans (unpack_pack _)))

variable {s : Kind} {p : Claim Closed Empty s}

def test (goal : Tree) (xs : List Bool) : Bool :=
  match unpack xs with
  | none => false
  | some t => verify goal t

theorem accepts (d : TheoremOf p) :
    test (write closed p) (pack (record closed d.discharge)) = true := by
  unfold test
  rw [unpack_pack]
  change verify _ _ = _
  unfold verify
  rw [roundtrip]
  exact self _

theorem exact_proof (p : Claim Closed Empty s) :
    (∃ xs, test (write closed p) xs = true) ↔ Nonempty (TheoremOf p) := by
  constructor
  · rintro ⟨xs,h⟩
    unfold test at h
    cases e : unpack xs with
    | none => rw [e] at h; exact (Bool.false_ne_true h).elim
    | some t =>
      rw [e] at h
      exact (exact_range _).mp ⟨t,h⟩
  rintro ⟨d⟩
  exact ⟨_,accepts d⟩

theorem malformed :
    unpack [] = none ∧ unpack [true] = none ∧ unpack [false] = none ∧
    unpack [false,true,true] = none ∧ unpack [false,true,false,false] = none ∧
    unpack [false,true,false,true,true] = some (joint (point true) (point true)) :=
  ⟨rfl,rfl,rfl,rfl,rfl,rfl⟩

end ReasonProblem.Reading
