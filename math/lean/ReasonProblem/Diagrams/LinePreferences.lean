import ReasonProblem.Diagrams.ComparingPatterns
import ReasonProblem.Approximation.Precision

/-! A strict preference on a line is determined by the order of the
alternatives and which side of their midpoint the subject lies on. The tests
use only ratios of finite writings. -/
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

variable {a b c d p q x y z : Ratio}

def Favors (p x y : Ratio) :=
  (x <ᵣ y ∧ p +ᵣ p <ᵣ x +ᵣ y) ∨ (y <ᵣ x ∧ x +ᵣ y <ᵣ p +ᵣ p)

def Prefers (p x y : Ratio) := ¬Favors p y x

theorem ltCases (a b : Ratio) : a <ᵣ b ∨ ¬a <ᵣ b :=
  (Ratio.trichotomy a b).imp id fun t => t.not_lt

theorem decided (p x y : Ratio) : Favors p x y ∨ ¬Favors p x y := by
  rcases ltCases x y with l|l
  · rcases ltCases (p +ᵣ p) (x +ᵣ y) with r|r
    · exact .inl (.inl ⟨l,r⟩)
    exact .inr fun z => z.elim (fun h => r h.2) (fun h => l.not_le h.1.le)
  rcases ltCases y x with r|r
  · rcases ltCases (x +ᵣ y) (p +ᵣ p) with k|k
    · exact .inl (.inr ⟨r,k⟩)
    exact .inr fun z => z.elim (fun h => l h.1) (fun h => k h.2)
  exact .inr fun z => z.elim (fun h => l h.1) (fun h => r h.1)

theorem Favors.weak (h : Favors p x y) : Prefers p x y := by
  rintro (⟨e,t⟩|⟨e,t⟩) <;> rcases h with ⟨l,r⟩|⟨l,r⟩
  · exact e.not_le l.le
  · exact t.not_le ((Ratio.flip_add y x).1.chain r.le)
  · exact r.not_le ((Ratio.flip_add x y).1.chain t.le)
  exact e.not_le l.le

theorem total (p x y : Ratio) : Prefers p x y ∨ Prefers p y x :=
  (decided p x y).imp Favors.weak id

theorem Favors.change (h : Favors p x y) (l : p ≃ᵣ q) (m : x ≃ᵣ a) (n : y ≃ᵣ b) :
    Favors q a b :=
  h.imp (fun g => ⟨m.2.then_lt (g.1.then_le n.1),
    (l.add l).2.then_lt (g.2.then_le (m.add n).1)⟩)
    fun g => ⟨n.2.then_lt (g.1.then_le m.1),
      (m.add n).2.then_lt (g.2.then_le (l.add l).1)⟩

theorem congruent (l : p ≃ᵣ q) (m : x ≃ᵣ a) (n : y ≃ᵣ b) :
    Prefers p x y ↔ Prefers q a b :=
  ⟨fun k g => k (g.change l.flip n.flip m.flip),fun k g => k (g.change l n m)⟩

theorem Prefers.low (h : Prefers p x y) (k : x <ᵣ y) : p +ᵣ p ≤ᵣ x +ᵣ y :=
  Ratio.Le.of_not_lt fun e => h (.inr ⟨k,(Ratio.flip_add y x).1.then_lt e⟩)

theorem Prefers.high (h : Prefers p x y) (k : y <ᵣ x) : x +ᵣ y ≤ᵣ p +ᵣ p :=
  Ratio.Le.of_not_lt fun e => h (.inl ⟨k,e.then_le (Ratio.flip_add x y).1⟩)

theorem prefer (l : x <ᵣ y → p +ᵣ p ≤ᵣ x +ᵣ y)
    (h : y <ᵣ x → x +ᵣ y ≤ᵣ p +ᵣ p) : Prefers p x y := by
  rintro (⟨e,t⟩|⟨e,t⟩)
  · exact t.not_le ((Ratio.flip_add y x).1.chain (h e))
  exact t.not_le ((l e).chain (Ratio.flip_add x y).1)

theorem Prefers.chain (h : Prefers p x y) (k : Prefers p y z) : Prefers p x z := by
  apply prefer
  · intro e
    rcases Ratio.trichotomy x y with u|u
    · rcases Ratio.trichotomy z y with v|v
      · exact (e.not_le ((k.high v).chain
          ((h.low u).chain (Ratio.flip_add _ _).1)).remove_left).elim
      exact (h.low u).chain ((Ratio.refl _).add v)
    exact (k.low (u.then_lt e)).chain (u.add (Ratio.refl _))
  intro e
  rcases Ratio.trichotomy y x with u|u
  · rcases Ratio.trichotomy y z with v|v
    · exact (e.not_le ((Ratio.flip_add _ _).1.chain
        ((h.high u).chain (k.low v))).remove_left).elim
    exact ((Ratio.refl _).add v).chain (h.high u)
  exact (u.add (Ratio.refl _)).chain (k.high (e.then_le u))

theorem Favors.distinct (h : Favors p x y) : ¬(x ≃ᵣ y) :=
  fun e => h.elim (fun k => k.1.not_le e.2) (fun k => k.1.not_le e.1)

theorem Favors.away (h : Favors p x y) : ¬(p ≃ᵣ y) := by
  intro k
  rcases h with ⟨l,r⟩|⟨l,r⟩
  · exact r.not_le ((l.le.add (Ratio.refl _)).chain (k.add k).2)
  exact r.not_le ((k.add k).1.chain (l.le.add (Ratio.refl _)))

theorem towards (h : ¬(x ≃ᵣ y)) : Favors x (mean x y) y := by
  rcases Ratio.trichotomy x y with l|l
  · exact .inl ⟨(middle l).2,(middle l).1.add l.le⟩
  have r := Ratio.Lt.of_not_le fun t => h ⟨t,l⟩
  have g := swap x y
  exact .inr ⟨(middle r).1.then_le g.2,(g.1.then_lt (middle r).2).add r.le⟩

end Line

end Interval

end ReasonProblem.Diagrams.Reflection
