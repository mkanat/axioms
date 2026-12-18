import ReasonProblem.Diagrams.NumberingTermsInTheModel

/-! A nonzero compound code recovers both input numbers. Its value is strictly
larger than either one. -/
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
open Size
namespace Index

variable [Cases] {x y z t i j a b c d : Word}

theorem valueEqual (h : Number a) (k : Number b) :
    Eqv a b ↔ Size.Same (value a) (value b) :=
  ⟨fun e => sameOf ((atName (valid h)).mpr e) (valid k),
   fun e => e.names (valid h) (valid k)⟩

theorem Combines.positive (h : Combines a b c) : ¬Eqv c blank :=
  fun k => nonzero _ (sameOf ((atName h.2.2).mpr k) namedZero)

theorem Combines.uniq (h : Combines a b c) (k : Combines i j d)
    (l : Eqv a i) (r : Eqv b j) : Eqv c d :=
  (pairChange ((valueEqual h.1 k.1).mp l)
    ((valueEqual h.2.1 k.2.1).mp r)).names h.2.2 k.2.2

theorem Combines.read (h : Combines a b c) (k : Combines i j d)
    (q : Eqv c d) : Eqv a i ∧ Eqv b j := by
  obtain ⟨l,r⟩ := pairUnique (sameOf ((atName h.2.2).mpr q) k.2.2)
  exact ⟨(valueEqual h.1 k.1).mpr l,(valueEqual h.2.1 k.2.1).mpr r⟩

theorem Combines.larger (h : Combines a b c) : value a < value c ∧ value b < value c :=
  let l := (sameOf h.2.2 (valid (counts h.2.2))).le
  let t := pairLarger (value a) (value b)
  ⟨Lt.thenLe t.1 l,Lt.thenLe t.2 l⟩

def Complete (x a : Word) :=
  Number a ∧ Code x a ∧ (∀ b, Code x b → Eqv a b) ∧ (∀ y, Code y a → Eqv x y)

theorem complete : Link Complete := by
  intro C x a l m
  unfold Complete
  apply (numberName m).and
  apply (records l m).and
  apply Definable.and
  · apply Definable.allN
    exact (records l.moreN (.latest _)).imp (m.moreN.eq (.latest _))
  apply Definable.allN
  exact (records (.latest _) m.moreN).imp (l.moreN.eq (.latest _))

end Index
end

/-! Prove both directions of uniqueness in one induction. The additional test
relates equality to a fixed term to equality to its code. -/
section
open Size
namespace Index

variable [Cases] {x y z t i j a b c d : Word}

def Matching (x a z b : Word) := Code z b ∧ (Eqv x z ↔ Eqv a b)

theorem matching (x a : Word) : Link (Matching x a) :=
  fun l m => (records l m).and (((Named.given x).eq l).iff ((Named.given a).eq m))

theorem certified (k : Number a) (g : Code x a) (v : Rules (Matching x a)) :
    Complete x a :=
  ⟨k,g,fun _ h => (least (matching _ _) v h).2.mp (.self _),
       fun _ h => (least (matching _ _) v h).2.mpr (.self _)⟩

theorem first : Complete blank blank :=
  certified start zero ⟨⟨zero,Iff.rfl⟩,fun _ _ _ _ _ l r k =>
    ⟨l.1.build r.1 k,fun h => (Eqv.separate _ _ h.symm).elim,fun h => (k.positive h.symm).elim⟩⟩

theorem Complete.matches (h : Complete x a) (k : Code y b) : Eqv x y ↔ Eqv a b :=
  ⟨fun l => h.2.2.1 _ ((records.shift l (.self _)).mpr k),
   fun l => h.2.2.2 _ ((records.shift (.self _) l).mpr k)⟩

theorem Complete.build (h : Complete x a) (k : Complete y b) (u : Combines a b c) :
    Complete (.pair x y) c := by
  refine certified (counts u.2.2) (h.2.1.build k.2.1 u)
    ⟨⟨zero,fun e => (Eqv.separate _ _ e).elim,fun e => (u.positive e).elim⟩,?_⟩
  intro z t i j d l r w
  refine ⟨l.1.build r.1 w,fun e => ?_,fun e => ?_⟩
  · exact u.uniq w ((h.matches l.1).mp e.parts.1) ((k.matches r.1).mp e.parts.2)
  exact ((h.matches l.1).mpr (u.read w e).1).pair ((k.matches r.1).mpr (u.read w e).2)

theorem encode (x : Word) : ∃ a, Complete x a := by
  have q : FormulaOn (fun z => ∃ a, Complete z a) := by
    unfold FormulaOn
    apply Definable.someN Cases.em
    exact complete (Named.latest _).moreN (.latest _)
  refine q.induction Cases.em ⟨_,first⟩ ?_ x
  rintro s t ⟨a,l⟩ ⟨b,r⟩
  obtain ⟨_,v⟩ := (pairSize (value a) (value b)).repr
  exact ⟨_,l.build r ⟨l.1,r.1,v⟩⟩

end Index
end

end Henkin.Drawing

end ReasonProblem.Diagrams.Reflection
