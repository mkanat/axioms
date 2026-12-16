import ReasonProblem.Formation.Regroup
import ReasonProblem.Logic.Spelling

/-! Two existing individuals suffice. The proof uses the space paper's
regrouping formulation of identity, even for the intermediate pairings. -/
namespace ReasonProblem.Formation
open ReasonSpace ReasonSpace.Paper Term Current Ratio CollectionRatioSyntax
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

variable {I : Type} {a b : I}

def lower := mean Ratio.none
def value := Attach.iterate one lower

theorem rates (a b : I) : ∀ n, Rate a b (useAt a b n) (value n) :=
  Attach.every _ (right a b) fun _ h => (left a b).pair h

theorem bounds : ∀ n, Ratio.none <ᵣ value n ∧ value n ≤ᵣ one :=
  Attach.every _ ⟨one_pos,Ratio.refl _⟩ fun _ h =>
    ⟨(middle h.1).1,(middle h.1).2.le.chain h.2⟩

theorem decreases (n : Count) : value (next n) <ᵣ one :=
  (middle (bounds n).1).2.then_le (bounds n).2

theorem separates : ∀ m n, value m ≃ᵣ value n → m = n := by
  apply Attach.every
  · apply Attach.every
    · exact fun _ => rfl
    exact fun n _ h => ((decreases n).not_le h.1).elim
  intro m ih
  apply Attach.every
  · exact fun h => ((decreases m).not_le h.2).elim
  exact fun n _ h => congrArg next (ih n (cancel h))

theorem usable (ab : a ≠ b) : ∀ n, Legal (useAt a b n) :=
  Attach.every _ (.single _) fun n h =>
    .group (.single _) h fun e =>
      (bounds n).1.not_le (test ab (left _ _) (rates a b n) e).2

theorem exact (ab : a ≠ b) (m n : Count) :
    Regroup (useAt a b m) (useAt a b n) ↔ m = n :=
  ⟨fun e => separates m n (test ab (rates _ _ m) (rates _ _ n) e),
    fun h => h ▸ Regroup.refl _⟩

theorem represented (ab : a ≠ b) {t : Term I} (u : Numerals.Numeral a b t) :
    Legal t ∧ ∃ n, ∀ m, Regroup t (useAt a b m) ↔ n = m := by
  have e := Spelling.recover u
  rw [← e]
  exact ⟨usable ab _,_,exact ab _⟩

/-- A rule on these descriptions preserves identity when each of its inputs
is replaced by another such description of the same participant. -/
theorem operation (ab : a ≠ b) (f : Count → Count → Count) {x y u v : Count}
    (l : Regroup (useAt a b x) (useAt a b u))
    (r : Regroup (useAt a b y) (useAt a b v)) :
    Legal (useAt a b (f x y)) ∧ Regroup (useAt a b (f x y)) (useAt a b (f u v)) :=
  ⟨usable ab _,(exact ab _ _).mpr (congrArg₂ f ((exact ab _ _).mp l) ((exact ab _ _).mp r))⟩

end ReasonProblem.Formation
