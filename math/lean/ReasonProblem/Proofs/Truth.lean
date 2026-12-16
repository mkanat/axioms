import ReasonProblem.Proofs.Program

/-! Provability on numerical writings has an arithmetic description.
The truth of arbitrary sentences on the very same numerals cannot
have one. The diagonal operation itself has a direct program. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Truth
open ClassicalProof Describe Thirds

def provable : States (fun ρ : Env (Option Empty) =>
    Table.book.Derived (line .proved zero (here ρ))) :=
  derivable Table.book ((Names.value SortOf.proved.mark).couple
    (Names.base.couple Names.last))

theorem provability {s : Kind} (q : Claim Closed Empty s) :
    meaning provable.text (claim empty q) ↔ Nonempty (PA q) :=
  (provable.exactAt (bind absent _)).trans (proof_iff empty q)

def applySelf (i : Count) := replace i (Numbering.numeral i)
def writeSelf : Instructions.Makes .num applySelf :=
  Build.instanceCode (Instructions.use _) (Build.literal (Instructions.use _))

def graph : Names (fun ρ : Env (Option Empty) => applySelf (here ρ)) :=
  Names.compiled writeSelf Names.last

variable {s : Kind} (p : Unary s)

theorem substitution_code :
    applySelf (claim empty.more p) = claim empty (sentence p (claim empty.more p)) :=
  spelled_ok _ _

def refer (_ : Option Empty) : Expr (Option (Option Empty)) := .var none

def counter {F : Count → Count} (g : Names (fun ρ : Env (Option Empty) => F (here ρ))) :=
  Claim.witness (.both g.graph.text (.give (p.sub refer) .empty))

def opposite := counter p (F := applySelf) graph

theorem move (x y : Count) :
    Claim.trueAt noRoles (bind (bind absent x) y) (p.sub refer) ↔ meaning p y :=
  Claim.truth_sub noRoles p (by intro i; cases i with
    | none => rfl
    | some j => exact Empty.elim j)

theorem counter_iff {F : Count → Count}
    (g : Names (fun ρ : Env (Option Empty) => F (here ρ))) (x : Count) :
    meaning (counter p g) x ↔ ¬meaning p (F x) := by
  constructor
  · rintro ⟨y,u,v⟩
    have e : F x = y := (g.graph.exactAt (bind (bind absent x) y)).mp u
    exact fun h => v ((move p x y).mpr (e ▸ h))
  intro k
  exact ⟨F x,(g.graph.exactAt (bind (bind absent x) (F x))).mpr rfl,
    fun h => k ((move p x _).mp h)⟩

theorem meaning_at (i : Count) :
    Claim.trueAt noRoles absent (sentence p i) ↔ meaning p i := by
  apply (Claim.truth_put noRoles _ _ _).trans
  rw [Describe.numeral_at]
  exact Iff.rfl

def instanceOf := sentence (opposite p) (claim empty.more (opposite p))

theorem diagonal :
    Claim.trueAt noRoles absent (instanceOf p) ↔ ¬meaning p (claim empty (instanceOf p)) := by
  let i := claim empty.more (opposite p)
  exact (meaning_at (opposite p) i).trans
    ((counter_iff p (F := applySelf) graph i).trans
      (not_congr (congrArg (meaning p) (substitution_code (opposite p))).to_iff))

theorem contradicts {A B : Prop} (h : A ↔ ¬B) (yes : A → B) (no : ¬A → ¬B) : False :=
  let k : ¬A := fun a => h.mp a (yes a)
  k (h.mpr (no k))

theorem no_truth
    (yes : ∀ {t : Kind} (q : Claim Closed Empty t),
      Claim.trueAt noRoles absent q → meaning p (claim empty q))
    (no : ∀ {t : Kind} (q : Claim Closed Empty t),
      ¬Claim.trueAt noRoles absent q → ¬meaning p (claim empty q)) : False :=
  contradicts (diagonal p) (yes _) (no _)

theorem no_test (c : Search)
    (yes : ∀ {t : Kind} (q : Claim Closed Empty t),
      Claim.trueAt noRoles absent q → c.Appears (claim empty q))
    (no : ∀ {t : Kind} (q : Claim Closed Empty t),
      ¬Claim.trueAt noRoles absent q → ¬c.Appears (claim empty q)) : False :=
  no_truth (query c).text (fun q h => (query_iff _ _).mpr (yes q h))
    fun q h e => no q h ((query_iff _ _).mp e)

end Truth
end ReasonProblem.Numbering
