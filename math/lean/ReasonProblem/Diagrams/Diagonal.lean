import ReasonProblem.Diagrams.Formulas

/-! A second diagonal, independent of the diagram interpretation.
The code of a set is itself an element of the proposed bound p. Two
formulas can test incidence of codes and recognize a code for an element
of p. Only one instance of Separation is used. No enumeration of p is
assumed. -/
namespace ReasonProblem.Diagrams
open MembershipSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Coding
variable {D V : Type}

def Separates (E M : D → D → Prop) :=
  ∀ (W : Type) (φ : Formula (Option W)) (ρ : W → D) (p : D),
    ∃ b, ∀ x, M x b ↔ M x p ∧ Holds E M φ (place ρ x)

abbrev Test (V : Type) := Formula (Option (Option V))

def ask (E M : D → D → Prop) (ρ : V → D) (φ : Test V) (x y : D) :=
  Holds E M φ (place (place ρ y) x)

/-- The same slot is the object being named in the first test and
the proposed name in the second. The innermost slot is bound by ex. -/
def diagonal (real incidence : Test V) : Formula (Option V) :=
  .imp (.ex (.and real incidence)) .bot

theorem omission {E M : D → D → Prop}
    (p : D) (names : D → D → Prop) (ρ : V → D) (real incidence : Test V)
    (cover : ∀ y, ∃ c, M c p ∧ names c y)
    (recognize : ∀ s x, M x p → (ask E M ρ real s x ↔ names s x))
    (reads : ∀ s c x y, names s x → names c y → (ask E M ρ incidence s c ↔ M x y)) :
    ¬∃ b, ∀ x, M x b ↔ M x p ∧ Holds E M (diagonal real incidence) (place ρ x) := by
  rintro ⟨b,k⟩
  obtain ⟨c,h,t⟩ := cover b
  have no : ¬M c b := by
    intro m
    obtain ⟨s,_,g⟩ := cover c
    exact ((k c).mp m).2 ⟨s,(recognize s c h).mpr g,(reads s c c b g t).mpr m⟩
  apply no
  apply (k c).mpr
  refine ⟨h,?_⟩
  rintro ⟨s,g,r⟩
  exact no ((reads s c c b ((recognize s c h).mp g) t).mp r)

theorem obstruction {E M : D → D → Prop} (sep : Separates E M)
    (p : D) (names : D → D → Prop) (ρ : V → D) (real incidence : Test V)
    (cover : ∀ y, ∃ c, M c p ∧ names c y)
    (recognize : ∀ s x, M x p → (ask E M ρ real s x ↔ names s x))
    (reads : ∀ s c x y, names s x → names c y → (ask E M ρ incidence s c ↔ M x y)) :
    False := by
  exact omission p names ρ real incidence cover recognize reads (sep V _ ρ p)

/-- For the diagram interpretation the required scheme is already
verified, including parameters. -/
theorem separates : Separates Same Member :=
  fun _ => separation_scheme

end Coding
end ReasonProblem.Diagrams
