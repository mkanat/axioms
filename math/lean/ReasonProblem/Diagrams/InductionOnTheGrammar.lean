import ReasonProblem.Diagrams.AuxiliaryTestsAtOneTag

/-! Induction for expressible properties of stock entries and formed descriptions.
The induction steps retain the original marks. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Henkin.Drawing
open Sign
set_option linter.concreteInstances false

section
open Space
namespace Grammar

variable [Cases] {s i p : Word} {r : Word → Word → Prop}

theorem onList (g : Link r)
    (a : ∀ x t, r (.pair x t) x)
    (b : ∀ j t x, Listed t x → r t x → r (.pair j t) x) (h : Listed s i) : r s i := by
  obtain ⟨u,k⟩ := g.table
  apply (k _ _).mp
  have d : Ink.same ≠ Ink.name := differentTag.symm
  refine supplement (t := Ink.name)
    ⟨⟨?_,?_⟩,forms u differentTag.symm,contributors u differentTag.symm,
      identities u d,exchanges u d,moves u differentTag.symm⟩ h
  · exact fun x t => here (rules.1.1 x t) ((k _ _).mpr (a x t))
  exact fun j t x w => here (rules.1.2 j t x w.1)
    ((k _ _).mpr (b j t x w.1 ((k _ _).mp w.output)))

theorem onForm (g : Link r)
    (a : ∀ t i, Listed t i → r t (point i))
    (b : ∀ t x y, Form t x → Form t y → r t x → r t y → r t (bracket x y))
    (h : Form s p) : r s p := by
  obtain ⟨u,k⟩ := g.table
  apply (k _ _).mp
  have d : Ink.same ≠ Ink.literal := (laterTag differentTag).symm
  refine supplement (t := Ink.literal)
    ⟨stocks u differentTag,⟨?_,?_⟩,contributors u (laterTag differentTag).symm,
      identities u d,exchanges u d,moves u (laterTag differentTag).symm⟩ h
  · exact fun t i w => here (rules.2.1.1 t i w.1) ((k _ _).mpr (a t i w.1))
  exact fun t x y l m => here (rules.2.1.2 t x y l.1 m.1)
    ((k _ _).mpr (b t x y l.1 m.1 ((k _ _).mp l.output) ((k _ _).mp m.output)))

end Grammar
end

/-! Induction on a use of an individual. Only contributors to one of the two inputs
can contribute to the bracket. -/
section
open Space
namespace Grammar

variable [Cases] {x y i : Word} {r : Word → Word → Prop}

theorem onUse (g : Link r)
    (a : ∀ t, r (point t) t)
    (l : ∀ s t j, Uses s j → r s j → r (bracket s t) j)
    (m : ∀ s t j, Uses t j → r t j → r (bracket s t) j)
    (h : Uses x i) : r x i := by
  obtain ⟨u,k⟩ := g.table
  apply (k _ _).mp
  have d : Ink.same ≠ Ink.pair := (laterTag (laterTag differentTag)).symm
  refine supplement (t := Ink.pair)
    ⟨stocks u differentTag,forms u (laterTag differentTag),⟨?_,?_,?_⟩,
      identities u d,exchanges u d,moves u (laterTag (laterTag differentTag)).symm⟩ h
  · exact fun t => here (rules.2.2.1.1 t) ((k _ _).mpr (a t))
  · exact fun s t j v => here (rules.2.2.1.2.1 s t j v.1)
      ((k _ _).mpr (l s t j v.1 ((k _ _).mp v.output)))
  exact fun s t j v => here (rules.2.2.1.2.2 s t j v.1)
    ((k _ _).mpr (m s t j v.1 ((k _ _).mp v.output)))

theorem atPoint (h : Uses (point x) i) : Eqv x i := by
  apply onUse (r := fun z j => Eqv (point x) z → Eqv x j) ?_ ?_ ?_ ?_ h (.self _)
  · exact fun n m => ((Named.given _).eq n).imp ((Named.given _).eq m)
  · exact fun _ e => e.parts.2
  · exact fun _ _ _ _ _ e => (Eqv.separate _ _ e.parts.1.symm).elim
  exact fun _ _ _ _ _ e => (Eqv.separate _ _ e.parts.1.symm).elim

theorem atJoint : Uses (bracket x y) i ↔ Uses x i ∨ Uses y i := by
  refine ⟨fun h => ?_,fun k => k.elim (rules.2.2.1.2.1 x y i) (rules.2.2.1.2.2 x y i)⟩
  apply onUse (r := fun z j => Eqv (bracket x y) z → Uses x j ∨ Uses y j)
    ?_ ?_ ?_ ?_ h (.self _)
  · exact fun n m => ((Named.given _).eq n).imp
      ((usesName (.given x) m).or Cases.em (usesName (.given y) m))
  · exact fun _ e => (Eqv.separate _ _ e.parts.1).elim
  · exact fun _ _ _ v _ e => .inl ((usesName.shift e.parts.2.parts.1 (.self _)).mpr v)
  exact fun _ _ _ v _ e => .inr ((usesName.shift e.parts.2.parts.2 (.self _)).mpr v)

end Grammar
end

/-! Write an expressible relation on triples as one row of the term model. The
equivalence is uniform over all three inputs. -/
section
theorem Triple.table [Cases] {r : Word → Word → Word → Prop} (t : Triple r) :
    ∃ i, ∀ x y z, Entry i x (.pair y z) ↔ r x y z := by
  let u := fun x w => ∃ y z, Eqv w (.pair y z) ∧ r x y z
  have d : Link u := by
    intro C x w n m
    unfold u
    apply Definable.someN Cases.em
    apply Definable.someN Cases.em
    have a := (Named.latest C).moreN
    have b := Named.latest C.moreN
    exact (m.moreN.moreN.eq (a.pair b)).and (t n.moreN.moreN a b)
  obtain ⟨i,k⟩ := d.table
  refine ⟨i,fun x y z => (k _ _).trans ⟨?_,fun v => ⟨y,z,.self _,v⟩⟩⟩
  rintro ⟨a,b,e,v⟩
  exact (t.shift (.self _) e.parts.1 e.parts.2).mpr v
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
