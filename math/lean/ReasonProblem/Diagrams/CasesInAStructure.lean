import ReasonProblem.Diagrams.WritingACaseSplit

/-! For any structure meeting the background requirements, the two-input
sentence, the equality split and case analysis on every membership formula at
every assignment are equivalent. This concerns the structure's own formulas. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace SetProof.Splits
open Check Completion Coding FiniteProof SetLanguage

open Henkin
variable {F : Statement → Prop} {B : Candidate} {V : Type}

def Arbitrary (B : Candidate) :=
  ∀ {V : Type} (p : Formula V) (a : V → B.D), Holds B.eq B.mem p a ∨ ¬Holds B.eq B.mem p a

def plusTwo (F : Statement → Prop) (q : Statement) := F q ∨ q = forTwo

theorem more (b : Background F) : Background (plusTwo F) := by
  have i : ∀ q, F q → proofFrom (plusTwo F) q := fun _ k => cited (.inl k)
  exact ⟨replacePremises i b.empty,replacePremises i b.ext,replacePremises i b.pair,
    fun _ h => replacePremises i (b.sep _ h)⟩

theorem decisions (b : Background F) (e : Deduction.Equality B) (h : ∀ q, F q → B.Tests q)
    (t : B.Tests forTwo) : Arbitrary B := by
  have j : ∀ q, plusTwo F q → B.Tests q := by
    rintro q (k|rfl)
    · exact h q k
    exact t
  obtain ⟨v,_⟩ := conditional e h b.empty
  intro V p a
  obtain ⟨W,s,q,f,u⟩ := shrink (older p) none
  obtain ⟨m,k,⟨d⟩⟩ := inSlots (more b) (cited (.inr rfl)) s q
  let ρ : W → B.D := fun i => place a v (f i)
  have g := d.sound B ρ e
    ((renamed B.eq B.mem m Empty.elim ρ Empty.elim (fun i => i.elim)).mpr (combined j k))
  have l := renamed B.eq B.mem q f (place a v) ρ (fun _ => rfl)
  rw [u] at l
  have w := l.symm.trans (Deduction.olderAt B a p v)
  exact Or.imp w.mp (not_congr w).mp g

theorem semantic (b : Background F) (e : Deduction.Equality B) (h : ∀ q, F q → B.Tests q) :
    B.Tests forTwo ↔ Arbitrary B := by
  refine ⟨decisions b e h,?_⟩
  intro d
  apply fromEquality.sound B Empty.elim e
  intro x y
  exact d (.equal (some none) none) (place (place Empty.elim x) y)

theorem internally (e : Deduction.Equality B) (h : Ordinary B) : Arbitrary B :=
  decisions basics e h (conditional e h (entails (twoProofs basics.pair (cited ZFC.choice)) smallChoice))

end SetProof.Splits

end ReasonProblem.Diagrams.Reflection
