import RelationalCrypto.Observer.IntersectionScan

/-! The first two circles on the known equilateral seed. The observer can give
the fresh tip its entire ranking from the identities of the four creations. -/

namespace RelationalCrypto.SeedIntersection
open RelationalSpace EvaluationCost

abbrev Seed := Ruler.Point [(), ()]
def origin : Seed := some (some ())
def base : Seed := some none
def tip : Seed := none

inductive Rank | self | side | across deriving DecidableEq

/-- The two tips differ more from one another than any side of either triangle. -/
def rank (p : Option Seed × Option Seed) : Rank :=
  if p.1 = p.2 then .self
  else if p = (none, some tip) ∨ p = (some tip, none) then .across
  else .side

def Rank.below : Rank → Rank → Bool
  | .self, .side | .self, .across | .side, .across => true
  | _, _ => false

/-- All choices for the Axiom 5 extension are given by the three tie classes.
Both Axiom 4 questions on the extended creation domain remain decidable. -/
def extended : ObserverAxioms.Comparison (Option Seed) where
  lt p q := (rank p).below (rank q) = true
  decidableLt _ _ := inferInstance
  decidableCongruent p q := decidable_of_iff (rank p = rank q) (by
    change _ ↔ ¬ (rank p).below (rank q) = true ∧ ¬ (rank q).below (rank p) = true
    cases rank p <;> cases rank q <;> decide)
  order := {
    irrefl := by intro p; cases rank p <;> decide
    trans := by intro p q r; cases rank p <;> cases rank q <;> cases rank r <;> decide
    incomp_trans := by intro p q r; cases rank p <;> cases rank q <;> cases rank r <;> decide }
  reverse a b := by
    have same : rank (a,b) = rank (b,a) := by
      rcases a with _ | (_ | (_ | ⟨⟩)) <;> rcases b with _ | (_ | (_ | ⟨⟩)) <;> simp [rank, tip]
    change ¬ (rank (a,b)).below (rank (b,a)) = true ∧ ¬ (rank (b,a)).below (rank (a,b)) = true
    rw [same]
    cases rank (b,a) <;> decide
  diagonal a b := by simp [ObserverAxioms.Tied, rank, Rank.below]
  positive := by
    intro a b ne
    rcases a with _ | (_ | (_ | ⟨⟩)) <;> rcases b with _ | (_ | (_ | ⟨⟩)) <;>
      simp_all [rank, tip, Rank.below]

/-- Both procedures add one creation with the ranking above. The direct
procedure reuses the tip it placed when constructing the seed. -/
def direct : List (Option Seed) × List (Question Seed) := ([some tip, none], [])

/-- The scanning procedure identifies the old tip by the two circle tests
before returning it together with the newly created tip. -/
def withScan (C : ObserverAxioms.Comparison Seed) : List (Option Seed) × List (Question Seed) :=
  let (hits, questions) := scan C (.circle origin (origin, base)) (.circle base (origin, base))
    (heldPoints [(), ()])
  (hits.map some ++ [none], questions)

end RelationalCrypto.SeedIntersection
