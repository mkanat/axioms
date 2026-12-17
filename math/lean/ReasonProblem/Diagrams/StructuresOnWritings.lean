import ReasonProblem.Diagrams.AnyRemainingPattern

/-! When two readings of equality and membership agree on every pair
of writings, the structures agree on every formula and on the rules for
equality. Truth here is the truth of the explicitly parsed formula. -/
namespace ReasonProblem.Diagrams.Reflection
open MembershipSyntax Current
set_option genInjectivity false
set_option genSizeOf false
set_option genCtorIdx false
set_option backward.match.sparseCases false

namespace Interval.Possibility
open Sign Space Line Formation CollectionRatioSyntax

open Henkin SetProof SetProof.Completion

structure OnSigns where
  eq : Sign → Sign → Prop
  mem : Sign → Sign → Prop

namespace OnSigns

def view (A : OnSigns) : Candidate := ⟨Sign,A.eq,A.mem⟩

def Model (A : OnSigns) := Deduction.Equality A.view ∧ Ordinary A.view

def Agrees (A B : OnSigns) :=
  (∀ i j, A.eq i j ↔ B.eq i j) ∧ ∀ i j, A.mem i j ↔ B.mem i j

variable {A B : OnSigns} {V : Type}

theorem Agrees.atFormula (h : A.Agrees B) (p : Formula V) (f : V → Sign) :
    Holds A.eq A.mem p f ↔ Holds B.eq B.mem p f := by
  induction p with
  | equal => exact h.1 _ _
  | member => exact h.2 _ _
  | bot => exact Iff.rfl
  | and _ _ l r => exact and_congr (l f) (r f)
  | or _ _ l r => exact or_congr (l f) (r f)
  | imp _ _ l r => exact imp_congr (l f) (r f)
  | all _ l => exact forall_congr' fun _ => l _
  | ex _ l => exact exists_congr fun _ => l _

theorem Agrees.equality (h : A.Agrees B) (e : Deduction.Equality B.view) :
    Deduction.Equality A.view := by
  constructor
  · exact fun x => (h.1 _ _).mpr (e.refl x)
  · exact fun k => (h.1 _ _).mpr (e.symm ((h.1 _ _).mp k))
  · exact fun k t => (h.1 _ _).mpr (e.trans ((h.1 _ _).mp k) ((h.1 _ _).mp t))
  intro a b k c
  obtain ⟨l,r⟩ := e.subst a b ((h.1 _ _).mp k) c
  exact ⟨(h.2 _ _).trans (l.trans (h.2 _ _).symm),(h.2 _ _).trans (r.trans (h.2 _ _).symm)⟩

theorem Agrees.model (h : A.Agrees B) (e : B.Model) : A.Model :=
  ⟨h.equality e.1,fun p k => (h.atFormula p Empty.elim).mpr (e.2 p k)⟩

def bits (A : OnSigns) (u : Sign) := Holds A.eq A.mem (uncode id u) id

theorem atCode (A : OnSigns) (p : Formula Sign) : A.bits (Approximation.code p id) ↔
    Holds A.eq A.mem p id := by
  unfold bits
  rw [recovers _ id id (fun _ => rfl)]

theorem Model.cases (e : A.Model) : Splits A.bits :=
  fun _ => SetProof.Splits.internally e.1 e.2 _ _

end OnSigns

end Interval.Possibility

end ReasonProblem.Diagrams.Reflection
