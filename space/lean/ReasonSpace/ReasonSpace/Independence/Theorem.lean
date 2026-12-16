import ReasonSpace.Consequences.Constructions.Creation
import ReasonSpace.Independence.Boundary
import ReasonSpace.Independence.Costs
import ReasonSpace.Independence.Orders
import ReasonSpace.Independence.Skew

/-! §44. Independence of the comparison rules on the fixed language. -/
namespace ReasonSpace.Paper.Independence

/-- For each omission, one relation satisfies exactly the other seven
clauses on all finite expressions. No injective drawing can realize it. -/
theorem independent (j : Rule) :
    ∃ r : Relation, OmitsOnly r j ∧
      ∀ {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V] (p : Label → V),
        Function.Injective p → r ≠ read p := by
  suffices ∃ r : Relation, OmitsOnly r j by
    obtain ⟨r,h⟩ := this
    exact ⟨r,h,fun p i => h.no_drawing p i⟩
  cases j with
  | domain =>
    let s := ofDrawing (fun i : Label => (i.val : ℝ))
      (fun _ _ h => Fin.ext (Nat.cast_injective (R := ℝ) h))
    exact ⟨_,domain_independent s⟩
  | total => exact ⟨_,totality_independent⟩
  | trans => exact ⟨_,transitivity_independent⟩
  | agreement => exact ⟨_,agreement_independent⟩
  | separation => exact ⟨_,separation_independent⟩
  | balance => exact ⟨_,midpoint_balance_independent⟩
  | closer => exact ⟨_,strict_balance_independent⟩
  | stable => exact ⟨_,stability_independent⟩

/-- With the domain clause retained, even agreement on permissible
questions alone would imply exact equality. -/
theorem OmitsOnly.no_permitted_drawing {r : Relation} {j : Rule} (h : OmitsOnly r j)
    (keep : j ≠ .domain) {V : Type*} [NormedAddCommGroup V] [InnerProductSpace ℝ V]
    (p : Label → V) (inj : Function.Injective p) :
    ¬ ∀ t x y, Ask t x y → (r t x y ↔ read p t x y) := by
  intro g
  apply h.no_drawing p inj
  funext t x y
  apply propext
  by_cases a : Ask t x y
  · exact g t x y a
  have dom : Holds r .domain := (h .domain).mpr keep.symm
  exact iff_of_false (fun k => a (dom k)) (fun k => a k.1)

/-- Below three labels the domain clause forces the empty relation,
which already satisfies every other clause. -/
theorem fewer_than_three {I : Type*} [Fintype I] (n : Fintype.card I < 3)
    (r : Weak I) (d : ∀ {p x y}, r p x y → Ask p x y) : ∃ s : Laws I, s.r = r := by
  refine ⟨blank I n,?_⟩
  funext p x y
  exact propext (iff_of_false (fun h => h) (fun h => n.not_ge (d h).three))

end ReasonSpace.Paper.Independence
