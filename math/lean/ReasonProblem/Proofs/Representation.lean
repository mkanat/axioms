import ReasonProblem.Proofs.Truth

/-! A statement may have many alternative names. Any translation
whose graph is expressible here preserves the obstruction. No program
for choosing one preferred name is required. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Truth
variable {s t : Kind} (g : Written.Binary s) (p : Unary t)

def through := Claim.witness (.both g (p.sub refer))

theorem through_iff (x : Count) :
    meaning (through g p) x ↔ ∃ y, holds g x y ∧ meaning p y :=
  exists_congr fun y => and_congr Iff.rfl (move p x y)

theorem no_other
    (names : ∀ {k : Kind} (q : Claim Closed Empty k), ∃ y, holds g (claim empty q) y)
    (yes : ∀ {k : Kind} (q : Claim Closed Empty k) (y : Count), holds g (claim empty q) y →
      Claim.trueAt noRoles absent q → meaning p y)
    (no : ∀ {k : Kind} (q : Claim Closed Empty k) (y : Count), holds g (claim empty q) y →
      ¬Claim.trueAt noRoles absent q → ¬meaning p y) : False := by
  apply no_truth (through g p)
  · intro k q h
    obtain ⟨y,e⟩ := names q
    exact (through_iff _ _ _).mpr ⟨y,e,yes q y e h⟩
  intro k q h e
  obtain ⟨y,w,r⟩ := (through_iff _ _ _).mp e
  exact no q y w h r

open Describe Simulate Thirds

def graphOf (d : Certificate) :
    States (fun ρ : Env (Option (Option Empty)) => d.Reports (here (outer ρ)) (here ρ)) :=
  described d Names.last.up Names.last

theorem readGraph (d : Certificate) (x y : Count) :
    holds (graphOf d).text x y ↔ d.Reports x y :=
  (graphOf d).exactAt (bind (bind absent x) y)

theorem no_checked_names (d : Certificate) (r : Search)
    (names : ∀ {k : Kind} (q : Claim Closed Empty k), ∃ y, d.Reports (claim empty q) y)
    (yes : ∀ {k : Kind} (q : Claim Closed Empty k) (y : Count), d.Reports (claim empty q) y →
      Claim.trueAt noRoles absent q → r.Appears y)
    (no : ∀ {k : Kind} (q : Claim Closed Empty k) (y : Count), d.Reports (claim empty q) y →
      ¬Claim.trueAt noRoles absent q → ¬r.Appears y) : False := by
  apply no_other (graphOf d).text (query r).text
  · intro _ q
    obtain ⟨y,e⟩ := names q
    exact ⟨y,(readGraph _ _ _).mpr e⟩
  · exact fun q y e h => (query_iff _ _).mpr (yes q y ((readGraph _ _ _).mp e) h)
  exact fun q y e h u => no q y ((readGraph _ _ _).mp e) h ((query_iff _ _).mp u)

end Truth
end ReasonProblem.Numbering
