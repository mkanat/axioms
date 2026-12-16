import ReasonProblem.Rewriting.Labels

/-! Test the difference made by requiring a legal step. The offending
participant is A itself. No fourth individual is needed. -/
namespace ReasonProblem.Rewriting
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false
open ReasonSpace ReasonSpace.Paper Term Current Arithmetic Quantity CollectionOrderSyntax

variable {I : Type} {a b c i : I} {t u v w x y : Term I} {n : Count}

def Adjoined (a b : I) (x : Term I) := Named a b x ∨ Regroup x (point a)

theorem omitting (ab : a ≠ b) :
    Adjoined a b (point b) ∧
    (∀ x, Adjoined a b x → Adjoined a b (joint (point a) x)) ∧
    (∀ x, Adjoined a b x → Regroup x (point b) ∨
      ∃ y, Adjoined a b y ∧ Regroup x (joint (point a) y)) ∧
    Legal (point a) ∧ Adjoined a b (point a) ∧ ¬ Named a b (point a) ∧
    ¬ Cases a b (Adjoined a b) := by
  refine ⟨.inl ⟨zero,.refl _⟩,?_,?_,.single _,.inr (.refl _),?_,
    fun h => outside ab h (Or.inr (Regroup.refl _)) (.refl _)⟩
  · rintro x (⟨n,h⟩|h)
    · exact .inl ⟨next n,.inside (.refl _) h⟩
    exact .inr ((Regroup.inside (.refl _) h).trans (.keep _))
  · rintro x (⟨n,h⟩|h)
    · rcases Arithmetic.split n with rfl|⟨m,rfl⟩
      · exact .inl h
      exact .inr ⟨_,.inl ⟨m,.refl _⟩,h⟩
    exact .inr ⟨_,.inr (.refl _),h.trans (.symm (.keep _))⟩
  rintro ⟨m,e⟩
  exact ab ((path e b).mpr (present a b m))

theorem one_test [DecidableEq I] (ab : a ≠ b) {D : Term I → Prop} (p : Laws a b D)
    (x : Term I) : D x ↔ ∃! n, accepts a b x = some n := by
  apply (exact_range ab p x).trans
  constructor
  · rintro ⟨g,n,e⟩
    exact ⟨n,(accepts_iff ab _ _).mpr ⟨g,e⟩,fun m h =>
      (Formation.exact ab _ _).mp (((accepts_iff ab x m).mp h).2.symm.trans e)⟩
  rintro ⟨n,u,_⟩
  have h := (accepts_iff ab _ _).mp u
  exact ⟨h.1,n,h.2⟩

end ReasonProblem.Rewriting
