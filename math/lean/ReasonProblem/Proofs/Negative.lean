import ReasonProblem.Proofs.Truth

/-! The same obstruction for truth evaluated by the negative
translation. This is used when the logic to be interpreted is classical. -/
namespace ReasonProblem.Numbering
open Current Arithmetic Quantity CollectionOrderSyntax Written Script Selection
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Truth
open ClassicalProof Describe
abbrev Negative {V : Type} {s : Kind} (q : Claim Closed V s) (ρ : Env V) :=
  Claim.trueAt noRoles ρ (change .empty q)
def means {s : Kind} (p : Unary s) (i : Count) := Negative p (bind absent i)

variable {s : Kind} (p : Unary s)

theorem move_neg (x y : Count) :
    Negative (p.sub refer) (bind (bind absent x) y) ↔ means p y := by
  have e := sub_change refer .empty p
  rw [Claim.sub] at e
  unfold Negative
  rw [← e]
  exact move (change .empty p) x y

theorem negative_counter {F : Count → Count}
    (g : Names (fun ρ : Env (Option Empty) => F (here ρ))) (x : Count) :
    means (counter p g) x ↔ ¬means p (F x) := by
  change (¬¬∃ y, ¬¬(Negative g.graph.text (bind (bind absent x) y) ∧
    (Negative (p.sub refer) (bind (bind absent x) y) → ¬¬False))) ↔ _
  constructor
  · intro h v
    apply h
    rintro ⟨y,k⟩
    apply k
    rintro ⟨d,z⟩
    have e : ¬¬F x = y := (g.graph.negativeAt (bind (bind absent x) y)).mp d
    exact e fun f => z ((move_neg p x y).mpr (f ▸ v)) id
  intro missing
  apply Double.refute
  refine ⟨F x,Double.refute ⟨?_,?_⟩⟩
  · exact (g.graph.negativeAt _).mpr (Double.refute rfl)
  exact fun u => Double.refute (missing ((move_neg p x _).mp u))

theorem negative_at (i : Count) : Negative (sentence p i) absent ↔ means p i := by
  unfold Negative sentence
  rw [← instance_at .empty p (Describe.numeral i)]
  apply (Claim.truth_put noRoles _ _ _).trans
  rw [Describe.numeral_at]
  exact Iff.rfl

theorem negative_diagonal :
    Negative (instanceOf p) absent ↔ ¬means p (claim empty (instanceOf p)) := by
  let i := claim empty.more (opposite p)
  exact (negative_at (opposite p) i).trans
    ((negative_counter p (F := applySelf) graph i).trans
      (not_congr (congrArg (means p) (substitution_code (opposite p))).to_iff))

theorem no_negative_truth
    (h : ∀ {t : Kind} (q : Claim Closed Empty t),
      Negative q absent ↔ means p (claim empty q)) : False :=
  contradicts (negative_diagonal p) (h _).mp (fun k y => k ((h _).mpr y))

end Truth
end ReasonProblem.Numbering
