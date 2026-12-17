import ReasonProblem.Diagrams.LinePreferences

/-! Agreement and the two Balance checks on finite ratios. Strictness at one
endpoint is enough for strictness at the mean. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval
open Sign Space

namespace Line
open CollectionRatioSyntax Formation

variable {x y p q a b : Ratio}

theorem belowMean (h : p +ᵣ p ≤ᵣ x +ᵣ y) : p ≤ᵣ mean x y :=
  Formation.smaller (h.chain (doubled _ _).2)

theorem aboveMean (h : x +ᵣ y ≤ᵣ p +ᵣ p) : mean x y ≤ᵣ p :=
  Formation.smaller ((doubled _ _).1.chain h)

theorem lowerMean (h : p +ᵣ p <ᵣ x +ᵣ y) : p <ᵣ mean x y :=
  no_smaller (h.then_le (doubled _ _).2)

theorem higherMean (h : x +ᵣ y <ᵣ p +ᵣ p) : mean x y <ᵣ p :=
  no_smaller ((doubled _ _).1.then_lt h)

theorem average (l : Prefers p x y) (r : Prefers q x y) : Prefers (mean p q) x y := by
  apply prefer
  · intro h
    exact (doubled p q).1.chain (((belowMean (l.low h)).add (belowMean (r.low h))).chain
      (doubled x y).1)
  intro h
  exact (doubled _ _).2.chain (((aboveMean (l.high h)).add (aboveMean (r.high h))).chain
    (doubled _ _).2)

theorem Favors.average (l : Favors p x y) (r : Prefers q x y) : Favors (mean p q) x y := by
  rcases l with ⟨u,v⟩|⟨u,v⟩
  · have m := (lowerMean v).add (belowMean (r.low u))
    exact .inl ⟨u,(doubled p q).1.then_lt (m.then_le (doubled _ _).1)⟩
  have m := (higherMean v).add (aboveMean (r.high u))
  exact .inr ⟨u,(doubled _ _).2.then_lt (m.then_le (doubled p q).2)⟩

theorem center (x y : Ratio) : Prefers (mean x y) x y :=
  prefer (fun _ => (doubled _ _).1) (fun _ => (doubled _ _).2)

theorem origin (h : ¬(x ≃ᵣ y)) : Favors x x y := by
  rcases Ratio.trichotomy x y with l|l
  · exact .inl ⟨l,(Ratio.refl _).add_lt l⟩
  have k := Ratio.Lt.of_not_le fun u => h ⟨u,l⟩
  exact .inr ⟨k,(Ratio.refl _).add_lt k⟩

theorem nearEnd (h : p <ᵣ x) (k : x <ᵣ y) : Favors p x y :=
  .inl ⟨k,h.add (h.le.chain k.le)⟩

theorem farEnd (h : x <ᵣ p) (k : y <ᵣ x) : Favors p x y :=
  .inr ⟨k,h.add (k.le.chain h.le)⟩

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
